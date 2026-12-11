"""
ULTRAGENTE de Plan de Carrera: ¿que hago, en que orden, y cuanto mercado me
abre cada paso?

Es el unico agente que no mide nada propio: ORQUESTA a los otros cuatro.

  1. El de Roles elige el puesto objetivo (o se respeta el de perfil.py).
  2. El de Mercado dice que familias pide ese puesto y con que probabilidad.
  3. El de Brechas define la medida de exito: cobertura de TUS vacantes.
  4. El de Certificaciones y el catalogo de cursos ponen los candidatos.

Y con eso arma el plan con un algoritmo voraz y auditable: en cada paso elige
lo que MAS cobertura de mercado anade POR HORA de estudio, sin pasarse del
presupuesto ni saltarse requisitos, hasta llenar las horas que tienes. Cada
paso del plan lleva su "antes → despues", para que se vea que hace cada cosa.

Por que voraz y no "optimo". Un plan de carrera se rehace cada mes con datos
nuevos; lo que importa es que el primer paso sea bueno y que se entienda por
que. El voraz da exactamente eso, y cualquiera puede comprobarlo a mano.
"""
from __future__ import annotations

import re

from nucleo import normalizar, tiene_termino

from . import practicas as pr
from .base import (Ultragente, aporte, aviso_tarjetas, como_dominio, corpus_por_defecto,
                   familias_con_base, familias_en, pct, sumar_dominio)
from .brechas import metricas
from .conocimiento import CERTIFICACIONES, FAMILIAS, PRACTICAS_10, ROLES
from .mercado import demanda
from .perfil_ultra import (certificaciones_obtenidas, certs_que_ya_tienes,
                           familias_del_perfil, plan_carrera, pruebas_declaradas)
from .roles import medir_roles, roles_de

SEMANAS_POR_MES = 4.33
MAX_PASOS = 8
MINIMO_VACANTES_ROL = 15     # menos que esto y el plan mezcla segmento y nucleo del rol
# Con pocas vacantes del rol, el objetivo es mitad mercado del segmento y mitad
# nucleo del rol. Sin esto el titular decia "Rol objetivo: SOC" y el plan
# ponia SIEM en el paso 7 con +1%: optimizaba el segmento entero y el rol solo
# era una etiqueta (medido el 9-dic-2026, con 5 vacantes SOC de 48).
PESO_ROL_SIN_VACANTES = 0.5
GANANCIA_MINIMA = 0.002      # por debajo, el paso no mueve nada medible
HORAS_PROYECTO = 30
BONO_CREDENCIAL = 1.15       # a igual ganancia, mejor algo que se pone en el CV
AREA_A_FAMILIA = {"nube": "nube", "ia": "ia_ml", "redes": "redes"}


_CANTIDAD = r"(\d+)\s*(horas?|hrs?|h|minutos?|mins?)"


def _horas_de(duracion: str | None) -> float:
    """Las horas que dice el catalogo; si no las dice, 20 (supuesto dicho).

    '10-15 horas' -> 12.5 · '120 horas' -> 120 · '30+ horas' -> 30 ·
    '1h39m' -> 1.65 · '97 minutos' -> 1.62 · '20 minutos + 4 horas + 10 horas'
    -> 14.33 (las partes se suman) · 'a tu ritmo' -> 20.

    Medido el 9-dic-2026, antes de leer minutos, '+' y 'NhMm': la ruta de
    SC-900 (97 minutos) contaba como 20 h, 'Hola IA' (14 h) como 4 y Google
    Cloud Skills Boost (30+ h) como 20. El plan elegia con horas falsas.
    """
    t = normalizar(duracion or "")
    m = re.search(r"(\d+)\s*(?:-|a)\s*(\d+)\s*h", t)
    if m:
        return (int(m.group(1)) + int(m.group(2))) / 2
    m = re.search(r"(\d+)\s*h\s*(\d+)\s*m\b", t)
    if m:
        return round(int(m.group(1)) + int(m.group(2)) / 60, 2)
    partes = [p.strip() for p in t.split("+")]
    if len(partes) > 1:
        cantidades = [re.fullmatch(_CANTIDAD, p) for p in partes]
        if all(cantidades):
            return round(sum(int(c.group(1)) / (60 if c.group(2).startswith("m") else 1)
                             for c in cantidades), 2)
    m = re.search(r"(\d+)\s*\+?\s*h", t)
    if m:
        return float(m.group(1))
    m = re.search(r"(\d+)\s*min", t)
    if m:
        return round(int(m.group(1)) / 60, 2)
    return 20.0


def _cursos_disponibles() -> list[dict]:
    """Los cursos del catalogo, de la base si esta cargada o del archivo si no."""
    try:
        import cursos
        lista = cursos.consultar()
    except Exception:
        lista = []
    if not lista:
        try:
            import cursos
            from datos_cursos import CATALOGO
            lista = [cursos.puntuar(c) for c in CATALOGO]
        except Exception:
            lista = []
    return lista


def _solo_certifica(cu: dict) -> bool:
    """¿Es un examen que no ensena? La marca vive en el catalogo escrito a mano;
    las filas de la base no la guardan, asi que se busca por nombre."""
    if cu.get("solo_certifica"):
        return True
    from datos_cursos import CATALOGO
    return any(c.get("solo_certifica") and c["nombre"] == cu.get("nombre") for c in CATALOGO)


def _requisitos_de(cu: dict) -> list[str]:
    """Los cursos que el catalogo pide ANTES de este, por nombre (`requiere_cursos`).
    Como `solo_certifica`, la marca vive en el catalogo escrito a mano."""
    if cu.get("requiere_cursos"):
        return list(cu["requiere_cursos"])
    from datos_cursos import CATALOGO
    return next((list(c.get("requiere_cursos") or []) for c in CATALOGO
                 if c["nombre"] == cu.get("nombre")), [])


def candidatos(tienes_certs: set[str], presupuesto: float) -> tuple[list[dict], list[str]]:
    """Lo que el plan puede elegir, y lo que se quedo fuera por precio sin confirmar."""
    salida, sin_precio = [], []
    for clave, c in CERTIFICACIONES.items():
        if clave in tienes_certs:
            continue
        costo = c.get("costo_usd")
        if costo is None:
            sin_precio.append(c["nombre"])
            continue
        if costo > presupuesto:
            continue
        salida.append({"id": f"cert:{clave}", "nombre": c["nombre"],
                       "tipo": "certificacion", "cubre": set(c["cubre"]),
                       "horas": float(c.get("horas") or 20), "costo": float(costo),
                       "url": c.get("ruta_gratis"), "requiere":
                       [f"cert:{r}" for r in c.get("requiere", [])],
                       "credencial": True, "menciones": c["menciones"],
                       "nivel": c.get("nivel") or "entry"})
        salida[-1]["aporte"] = aporte(salida[-1]["cubre"], salida[-1]["horas"])

    # Las certificaciones que el plan YA cubre: las que puede elegir (caben en
    # el presupuesto) y las que ya tienes. Solo de esas se omite el curso que es
    # su ruta, para no contar dos veces lo mismo.
    cubiertas = {c["id"] for c in salida} | {f"cert:{k}" for k in tienes_certs}
    todas_menciones = [(m, f"cert:{k}") for k, c in CERTIFICACIONES.items()
                       for m in c["menciones"] if len(m) > 4]
    por_nombre: dict[str, str] = {}
    for cu in _cursos_disponibles():
        if (cu.get("gratis") or "") not in ("total", "examen-pago"):
            continue
        if (cu.get("convocatoria") or "") == "cerrada" or cu.get("elegible") == 0:
            continue
        # Un examen que certifica lo que ya sabes (EF SET) no ensena: contarlo
        # como curso de ingles de una hora haria que el plan "te ensenara" un
        # idioma en sesenta minutos. Va como recurso del habito, no aqui.
        if _solo_certifica(cu):
            continue
        texto = normalizar(" ".join(str(cu.get(k) or "") for k in
                                    ("nombre", "descripcion", "credencial")))
        # Un curso que ES la ruta de una certificacion ya cubierta no se repite.
        # Si la certificacion quedo FUERA por precio, su temario gratis si
        # entra: aprender sin pagar el examen sigue sumando, y era justo lo que
        # se perdia. Medido el 9-dic-2026: con presupuesto 0 se caian la ruta
        # en espanol de SC-900 (gratis del todo) y el material de AZ-900 y de
        # AWS Cloud Practitioner, porque sus examenes cuestan.
        if any(tiene_termino(texto, m) for m, cert in todas_menciones if cert in cubiertas):
            continue
        # Lo que ENSENA sale del nombre y la descripcion, nunca de la
        # credencial: "Insignia de la Linux Foundation" nombra a un emisor, no
        # ensena Linux. Medido el 9-dic-2026: con la credencial dentro, LFD121
        # (software seguro) salia en el plan de SOC como curso de sistemas.
        ensena = normalizar(f"{cu.get('nombre') or ''} {cu.get('descripcion') or ''}")
        fams = familias_en(ensena, FAMILIAS)
        if not fams and cu.get("area") in AREA_A_FAMILIA:
            fams = {AREA_A_FAMILIA[cu["area"]]}
        if not fams:
            continue
        credencial = bool((cu.get("credencial") or "").strip()) and cu.get("gratis") == "total"
        salida.append({"id": f"curso:{cu.get('id') or cu['nombre']}",
                       "nombre": f"{cu['nombre']} ({cu.get('institucion') or ''})".strip(),
                       "tipo": "curso", "cubre": fams,
                       "horas": _horas_de(cu.get("duracion")), "costo": 0.0,
                       "url": cu.get("url"), "requiere": [],
                       "credencial": credencial, "menciones": [],
                       "nivel": cu.get("nivel") or "entry"})
        salida[-1]["aporte"] = aporte(salida[-1]["cubre"], salida[-1]["horas"])
        salida[-1]["_previos"] = _requisitos_de(cu)
        por_nombre[cu["nombre"]] = salida[-1]["id"]
    # Lo que el catalogo pide antes de un curso (la ruta SC-200 de Microsoft
    # pide la de SC-900) se vuelve requisito del plan, como entre
    # certificaciones. Si el previo no esta entre los candidatos (lo
    # descartaste o cerro), no se bloquea: la descripcion lo sigue diciendo.
    for c in salida:
        previos = c.pop("_previos", None)
        if previos:
            c["requiere"] = [por_nombre[n] for n in previos if n in por_nombre]
    return salida, sin_precio


class Objetivo:
    """La medida de exito del plan.

    Tres casos, y el informe dice cual se uso:
      - el rol tiene vacantes de sobra (>= MINIMO_VACANTES_ROL): cobertura
        media de ESAS vacantes;
      - hay vacantes del segmento pero pocas del rol: mitad cobertura del
        segmento, mitad nucleo del rol (`peso_rol`);
      - no hay vacantes medibles: solo el nucleo del rol, pesado a priori
        (nucleo 1, complemento 0,5).

    Todo se mide sobre un DOMINIO {familia: 0-1}, no sobre un conjunto: un
    curso de una hora no vale lo mismo que uno de cuarenta. Ver
    `base.aporte`.
    """

    def __init__(self, por_vacante: list[set[str]], rol: dict, peso_rol: float = 0.0):
        self.por_vacante = por_vacante
        medibles = sum(1 for p in por_vacante if p)
        self.medido = medibles >= 10
        self.peso_rol = peso_rol if self.medido else 1.0
        self.pesos = {f: 1.0 for f in rol["nucleo"]}
        self.pesos.update({f: 0.5 for f in rol["complemento"] if f not in self.pesos})

    def del_rol(self, dominio) -> float:
        """Cuanto del nucleo (y complemento) del rol cubres, de 0 a 1."""
        d = como_dominio(dominio)
        total = sum(self.pesos.values()) or 1
        return sum(w * d.get(f, 0.0) for f, w in self.pesos.items()) / total

    def mercado(self, dominio) -> float | None:
        if not self.medido:
            return None
        return metricas(self.por_vacante, como_dominio(dominio))["media"]

    def valor(self, dominio) -> float:
        rol = self.del_rol(dominio)
        if not self.medido:
            return rol
        return (1 - self.peso_rol) * self.mercado(dominio) + self.peso_rol * rol

    def alcanzables(self, dominio) -> float | None:
        if not self.medido:
            return None
        return metricas(self.por_vacante, como_dominio(dominio))["p_alcanzables"]


def nivel_alcanzable(c: dict, tienes) -> bool:
    """¿Tienes base para este paso? La regla de los niveles entry/medium.

      entry     siempre.
      medium    si ya tienes base (dominio >= 50%) en ALGUNA de las familias
                que ensena: un curso intermedio de AppSec sin nada de AppSec
                ni de web es tiempo perdido aunque "suba la cobertura" sobre
                el papel.
      advanced  si ya tienes base en al menos la MITAD de lo que ensena.

    `tienes` puede ser el conjunto declarado o un dominio a medio construir.
    """
    nivel = c.get("nivel") or "entry"
    if nivel == "entry":
        return True
    comunes = len(c["cubre"] & familias_con_base(tienes))
    if nivel == "medium":
        return comunes > 0
    return 2 * comunes >= len(c["cubre"])


def planificar(objetivo: Objetivo, tienes, cands: list[dict],
               presupuesto: float, horas_totales: float,
               proba: dict[str, float]) -> list[dict]:
    """El voraz: en cada paso, lo que mas sube el objetivo por hora."""
    elegidos: list[dict] = []
    actual = como_dominio(tienes)
    gastado, horas = 0.0, 0.0
    hechos: set[str] = set()
    restantes = list(cands)
    por_id = {c["id"]: c for c in cands}

    def cumplido(req: str) -> bool:
        if req in hechos:
            return True
        # Un CURSO previo cuenta como hecho si ya dominas lo que ensena: no se
        # te pide repetirlo. Sin esto, el previo no sumaria nada, el voraz no
        # lo elegiria nunca y dejaria bloqueado al siguiente. (Una
        # certificacion previa, en cambio, se exige: es un papel, no un saber.)
        previo = por_id.get(req)
        return (req.startswith("curso:") and previo is not None
                and all(actual.get(f, 0.0) >= 0.5 for f in previo["cubre"]))

    while len(elegidos) < MAX_PASOS:
        v0 = objetivo.valor(actual)
        mejor, mejor_ratio = None, 0.0
        for c in restantes:
            if not all(cumplido(r) for r in c["requiere"]):
                continue
            if not nivel_alcanzable(c, actual):
                continue
            if gastado + c["costo"] > presupuesto:
                continue
            if horas + c["horas"] > horas_totales and elegidos:
                continue
            ap = c.get("aporte") or aporte(c["cubre"], c["horas"])
            ganancia = objetivo.valor(sumar_dominio(actual, ap)) - v0
            if ganancia < GANANCIA_MINIMA:
                continue
            ratio = ganancia / max(c["horas"], 1)
            if c["credencial"]:
                ratio *= BONO_CREDENCIAL
            if ratio > mejor_ratio:
                mejor, mejor_ratio = c, ratio
        if not mejor:
            break
        ap = mejor.get("aporte") or aporte(mejor["cubre"], mejor["horas"])
        nuevo = sumar_dominio(actual, ap)
        # Que cambia de verdad en cada familia: antes -> despues del paso.
        cambios = {f: (actual.get(f, 0.0), nuevo[f]) for f in ap
                   if nuevo[f] > actual.get(f, 0.0) + 1e-9}
        paso = {**mejor,
                "nuevas": sorted(cambios, key=lambda f: -proba.get(f, 0)),
                "cambios": cambios,
                "antes": v0, "despues": objetivo.valor(nuevo),
                "mercado_antes": objetivo.mercado(actual),
                "mercado_despues": objetivo.mercado(nuevo),
                "rol_antes": objetivo.del_rol(actual), "rol_despues": objetivo.del_rol(nuevo),
                "alc_antes": objetivo.alcanzables(actual),
                "alc_despues": objetivo.alcanzables(nuevo)}
        actual = nuevo
        horas += mejor["horas"]
        gastado += mejor["costo"]
        hechos.add(mejor["id"])
        restantes.remove(mejor)
        paso.update(horas_acum=horas, gasto_acum=gastado, dominio=dict(actual))
        elegidos.append(paso)
    return elegidos


def lo_que_sigue(faltan: list[str], pasos: list[dict], cands: list[dict],
                 dominio: dict[str, float]) -> tuple[list[dict], list[str]]:
    """Para lo que el plan deja sin cubrir: el candidato que mas cierra cada hueco.

    Antes el informe decia "el catalogo gratuito no lo cubre" siempre que algo
    del nucleo quedaba fuera, aunque el catalogo SI lo tuviera y solo hubiera
    faltado sitio en el plan. Devuelve (siguientes, familias sin nada).
    """
    en_plan = {p["id"] for p in pasos}
    siguientes: list[dict] = []
    sin_catalogo: list[str] = []
    for f in faltan:
        hueco = 1.0 - dominio.get(f, 0.0)
        opciones = [c for c in cands if f in c["cubre"] and c["id"] not in en_plan]
        if not opciones:
            sin_catalogo.append(f)
            continue
        mejor = max(opciones, key=lambda c: (min(hueco, (c.get("aporte") or
                                                         aporte(c["cubre"], c["horas"]))[f]),
                                             -c["horas"]))
        if mejor not in siguientes:
            siguientes.append(mejor)
    return siguientes, sin_catalogo


def fase(mes: float) -> str:
    if mes <= 3:
        return "1 · meses 0-3"
    if mes <= 6:
        return "2 · meses 3-6"
    return "3 · meses 6-12+"


class UltragenteCarrera(Ultragente):
    clave = "carrera"
    nombre = "ULTRAGENTE de Plan de Carrera"
    pregunta = ("¿Que estudio y certifico, en que orden y en cuanto tiempo, para "
                "abrirme el maximo de mercado con mi presupuesto?")
    especialidad = ("orquesta Roles, Mercado, Brechas y Certificaciones en un plan "
                    "por fases con el antes y despues de cada paso")

    def ejecutar(self, vacantes: list[dict] | None = None, pruebas: list | None = None,
                 **_opciones):
        inf = self.informe()
        plan, propio = plan_carrera()
        presupuesto = float(plan.get("presupuesto_usd") or 0)
        horas_semana = float(plan.get("horas_semana") or 8)
        meses = float(plan.get("meses") or 12)
        meta = plan.get("meta")
        meta_valida = meta in pr.RESERVA_HABITOS
        if not meta_valida:
            meta = pr.META_POR_DEFECTO

        from .base import cargar_vacantes
        todas = cargar_vacantes() if vacantes is None else vacantes
        corpus = corpus_por_defecto(todas)                 # habilidades: con descripcion
        titulos = corpus_por_defecto(todas, solo_descritas=False)   # roles: todas
        tienes = familias_del_perfil()
        dom0 = como_dominio(tienes)
        nombre_fam = {k: f["nombre"] for k, f in FAMILIAS.items()}

        def con_nivel(f: str) -> str:
            return nombre_fam[f] + (" (a medias)" if 0 < dom0.get(f, 0.0) < 1 - 1e-9 else "")

        # 1. El rol objetivo (por titulo: valen tambien las tarjetas)
        roles = medir_roles(titulos.vacantes, tienes)
        elegido_por_perfil = plan.get("rol_objetivo") in ROLES
        rol_clave = plan["rol_objetivo"] if elegido_por_perfil else roles[0]["clave"]
        rol = ROLES[rol_clave]

        # 1b. Lo que hace el 10% de ese rol y tu aun no (la misma regla que el
        # ULTRAGENTE del 10%): una parte de tus horas va a esos habitos y el
        # plan de cursos se arma con el resto. Sin esto, el plan llenaba todas
        # las horas con cursos: consumir, que es lo que hace el 90%.
        lista_pruebas = (pr.leer_pruebas(pruebas_declaradas() if pruebas is None else pruebas)
                         + pr.pruebas_de_certificaciones(certificaciones_obtenidas()))
        ev = pr.evaluar(lista_pruebas, rol_clave, tienes)
        habitos, horas_habitos = pr.habitos(ev, rol_clave, meta, horas_semana)
        pico = pr.elegir_pico(ev, rol_clave)
        horas_estudio = max(horas_semana - horas_habitos, 0.0)
        horas_totales = horas_estudio * SEMANAS_POR_MES * meses

        # 2. Las vacantes contra las que se optimiza
        d = demanda(corpus)
        por_vacante_todo = d["por_vacante"]
        del_rol = [p for v, p in zip(corpus.vacantes, por_vacante_todo)
                   if rol_clave in roles_de(v.get("titulo") or "")]
        if len(del_rol) >= MINIMO_VACANTES_ROL:
            por_vacante, peso_rol = del_rol, 0.0
            sobre = f"las {len(del_rol)} vacantes de {rol['nombre']}"
        else:
            por_vacante, peso_rol = por_vacante_todo, PESO_ROL_SIN_VACANTES
            sobre = (f"las {corpus.n} vacantes de tu segmento (solo {len(del_rol)} son "
                     f"de {rol['nombre']}: el plan pesa {pct(PESO_ROL_SIN_VACANTES)} "
                     "el nucleo del rol)" if corpus.n else
                     "ninguna vacante: la base aun no tiene recoleccion")
        proba = {f["clave"]: f["p"] for f in d["familias"]}
        objetivo = Objetivo(por_vacante, rol, peso_rol)

        # 3. Candidatos y plan
        cands, sin_precio = candidatos(certs_que_ya_tienes(), presupuesto)
        pasos = planificar(objetivo, tienes, cands, presupuesto, horas_totales, proba)

        inicio = objetivo.valor(tienes)
        final = pasos[-1]["despues"] if pasos else inicio
        alc0 = objetivo.alcanzables(tienes)
        alc1 = pasos[-1]["alc_despues"] if pasos else alc0
        rol0 = objetivo.del_rol(tienes)
        rol1 = pasos[-1]["rol_despues"] if pasos else rol0
        dominio_final = pasos[-1]["dominio"] if pasos else como_dominio(tienes)
        horas_plan = pasos[-1]["horas_acum"] if pasos else 0
        n_pasos = f"{len(pasos)} paso" + ("" if len(pasos) == 1 else "s")
        meses_plan = horas_plan / (horas_estudio * SEMANAS_POR_MES) if horas_estudio else 0

        inf.datos = {
            "rol": rol_clave, "rol_nombre": rol["nombre"],
            "rol_desde_perfil": elegido_por_perfil,
            "presupuesto_usd": presupuesto, "horas_semana": horas_semana,
            "medido": objetivo.medido, "sobre": sobre,
            "peso_rol": objetivo.peso_rol,
            "cobertura_inicio": inicio, "cobertura_final": final,
            "alcanzables_inicio": alc0, "alcanzables_final": alc1,
            "rol_inicio": rol0, "rol_final": rol1,
            "dominio_final": {f: round(v, 2) for f, v in sorted(dominio_final.items())},
            "pasos": [{k: (sorted(v) if isinstance(v, set) else v)
                       for k, v in p.items() if k not in ("menciones", "dominio")}
                      for p in pasos],
            "horas_plan": horas_plan, "meses_plan": meses_plan,
            # Lo que habla con el ULTRAGENTE del 10%: la misma regla, en los
            # dos sentidos (el lee el plan; el plan reserva sus habitos).
            "meta": meta, "horas_estudio": horas_estudio, "horas_habitos": horas_habitos,
            "habitos": habitos, "pico": pico,
            "escalones": {k: v["escalon"] for k, v in ev.items()},
        }

        if pasos:
            if objetivo.medido and alc0 is not None:
                inf.titular = (
                    f"Rol objetivo: {rol['nombre']}. En {n_pasos} (~{horas_plan:.0f} h, "
                    f"{meses_plan:.1f} meses a {horas_estudio:g} h/semana de estudio, "
                    f"{pasos[-1]['gasto_acum']:.0f} USD) tus vacantes alcanzables pasan de "
                    f"{pct(alc0)} a {pct(alc1)} y cubres {pct(rol1)} del nucleo del rol "
                    f"(hoy {pct(rol0)}).")
            else:
                inf.titular = (
                    f"Rol objetivo: {rol['nombre']}. En {n_pasos} (~{horas_plan:.0f} h) "
                    f"cubres {pct(rol1)} de lo que pide el rol (hoy {pct(rol0)}).")
        else:
            inf.titular = (f"Rol objetivo: {rol['nombre']}. No hay nada en el catalogo, "
                           "dentro de tu presupuesto, que mejore tu cobertura.")

        inf.seccion(
            "Punto de partida",
            f"**Rol:** {rol['nombre']} "
            + ("(lo fijaste en perfil.py)" if elegido_por_perfil else
               "(elegido por el ULTRAGENTE de Roles: demanda x encaje)")
            + f".\n\n**Ya cubres:** "
            + (", ".join(con_nivel(f) for f in sorted(tienes)) or "nada declarado")
            + f".\n\n**Medido sobre:** {sobre}"
            + ("." if objetivo.medido else
               " — insuficientes; el plan usa el nucleo del rol como referencia."))

        def flecha(a, b):
            return f"{pct(a)} → {pct(b)}" if a is not None else "—"

        if pasos:
            filas = []
            for i, p in enumerate(pasos, 1):
                mes = p["horas_acum"] / (horas_estudio * SEMANAS_POR_MES)
                ensena = ", ".join(
                    f"{nombre_fam[f]}"
                    + (f" [pedida {pct(proba[f])}]" if proba.get(f) else "")
                    + f" {pct(p['cambios'][f][0])}→{pct(p['cambios'][f][1])}"
                    for f in p["nuevas"])
                filas.append([i, fase(mes), p["nombre"], p.get("nivel", "entry"), p["tipo"],
                              "gratis" if p["costo"] == 0 else f"{p['costo']:.0f} USD",
                              f"{p['horas']:.0f}", ensena,
                              flecha(p["mercado_antes"], p["mercado_despues"]),
                              flecha(p["rol_antes"], p["rol_despues"]),
                              flecha(p["alc_antes"], p["alc_despues"]),
                              f"mes {mes:.1f}"])
            inf.seccion(
                "El plan, paso a paso",
                "'Te ensena': cada familia con [la probabilidad de que una vacante "
                "de tu segmento la pida] y tu dominio antes→despues del paso. Las "
                "horas de un curso se reparten entre lo que ensena, y una familia "
                "se llena con ~20 h si es amplia (IA, datos, nube, programar...) o "
                "~10 h si es acotada: un curso de una hora no te da una familia "
                "entera. 'Cobertura', lo que cubres de media de cada vacante; "
                "'Nucleo del rol', lo que cubres de lo que define el puesto; "
                "'Alcanzables', las vacantes donde cubres al menos la mitad.",
                ["#", "Fase", "Que", "Nivel", "Tipo", "Costo", "Horas",
                 "Te ensena (dominio)", "Cobertura", "Nucleo del rol", "Alcanzables",
                 "Terminas"], filas)

            ya_base = familias_con_base(tienes)
            declarables = sorted(familias_con_base(dominio_final) - ya_base,
                                 key=lambda f: -proba.get(f, 0))
            a_medias = sorted((f for f, v in dominio_final.items()
                               if 0 < v < 0.5 and f not in ya_base),
                              key=lambda f: -proba.get(f, 0))
            faltan_nucleo = [f for f in rol["nucleo"] if dominio_final.get(f, 0) < 0.5]
            # Lo que declaras en "basico" (a medias) y el plan lleva a entero, y
            # lo del nucleo que, aun asi, se queda a medias.
            subes = sorted((f for f in ya_base if dom0.get(f, 0.0) < 1 - 1e-9
                            and dominio_final.get(f, 0.0) >= 1 - 1e-9),
                           key=lambda f: -proba.get(f, 0))
            medias_nucleo = [f for f in rol["nucleo"]
                             if 0.5 <= dominio_final.get(f, 0.0) < 1 - 1e-9]
            texto = ("**Podras declarar en perfil.py:** "
                     + (", ".join(f"{nombre_fam[f]} ({pct(dominio_final[f])})"
                                  for f in declarables) or "nada nuevo") + ".")
            if a_medias:
                texto += ("\n\n**Quedan a medias (menos de 50%):** "
                          + ", ".join(f"{nombre_fam[f]} ({pct(dominio_final[f])})"
                                      for f in a_medias)
                          + ". Tocadas, no dominadas: no las declares todavia.")
            if subes:
                texto += ("\n\n**Podras subir de 'basico' a 'medio':** "
                          + ", ".join(nombre_fam[f] for f in subes) + ".")
            if medias_nucleo:
                texto += ("\n\n**Del nucleo del rol seguira a medias:** "
                          + ", ".join(f"{nombre_fam[f]} ({pct(dominio_final[f])})"
                                      for f in medias_nucleo) + ".")
            if faltan_nucleo:
                texto += ("\n\n**Del nucleo del rol aun te faltara:** "
                          + ", ".join(nombre_fam[f] for f in faltan_nucleo) + ".")
                siguientes, sin_catalogo = lo_que_sigue(faltan_nucleo, pasos, cands,
                                                         dominio_final)
                if siguientes:
                    texto += (f" El catalogo gratuito SI lo tiene, pero no cupo en los "
                              f"{len(pasos)} pasos del plan. Lo siguiente: "
                              + "; ".join(f"{c['nombre']} ({c['horas']:g} h, {c['nivel']}"
                                          + (", despues de su requisito"
                                             if c["requiere"] else "") + ")"
                                          for c in siguientes) + ".")
                if sin_catalogo:
                    texto += (" " + ", ".join(nombre_fam[f] for f in sin_catalogo)
                              + ": el catalogo gratuito no lo cubre; es lo que tiene que "
                              "cubrir el proyecto de portafolio.")
            inf.seccion("Al terminar el plan", texto)

        nombre_meta = {"promedio": "el promedio", "10%": "el 10% de arriba",
                       "1%": "el 1%"}[meta]
        if habitos:
            texto_meta = (
                f"Tu meta es **{nombre_meta}** (PLAN_CARRERA['meta'] = '{meta}'). De tus "
                f"{horas_semana:g} h/semana, {horas_habitos:g} van a producir pruebas, "
                f"que es lo que separa al 10% del resto, y {horas_estudio:g} al plan de "
                "estudio de arriba. Lo que hace el 10% de tu rol y tu aun no, "
                "medido con tus pruebas de perfil.py (detalle: `python app/ultra.py "
                "elite`):")
            inf.seccion(
                f"Hacia {nombre_meta}: habitos que el plan reserva", texto_meta,
                ["Habito", "h/semana", "Hoy", "Hacia", "El 10% (o el 1%)", "Primer paso",
                 "Donde, sin pagar"],
                [[h["nombre"] + (" (tu pico)" if h["es_pico"] and meta == "1%" else ""),
                  f"{h['horas_semana']:g}", h["hoy"], h["hacia"], h["meta_texto"],
                  h["primer_paso"], pr.donde_texto(h["recursos"])] for h in habitos])
        elif meta != "promedio":
            inf.seccion(
                f"Hacia {nombre_meta}",
                "No hay habito que reservar: o ya tienes nivel 10% en las practicas de "
                "tu rol, o tus horas no dan para ninguno (sube `horas_semana`). Detalle: "
                "`python app/ultra.py elite`.")
        if meta == "1%":
            c = PRACTICAS_10[pico]
            inf.seccion(
                "Tu pico para el 1%",
                f"El 1% no es 1% en todo: es nivel 10% en lo que define tu rol y un "
                f"PICO en una practica. Para {rol['nombre']} tu pico es "
                f"**{c['nombre']}** (hoy: {ev[pico]['escalon']}). El 1% {c['hace_el_1']}.")

        inf.seccion("Proyecto de portafolio (fase 2)",
                    rol["proyecto"] + f" Calcula unas {HORAS_PROYECTO} horas. Es lo que "
                    "convierte una certificacion en una conversacion de entrevista.")

        convocatorias = []
        try:
            import formacion
            convocatorias = [c for c in formacion.cola_de_hoy(5)
                             if c.get("dias_para_cerrar") is not None]
        except Exception:
            pass
        if convocatorias:
            inf.seccion(
                "Convocatorias con plazo que encajan contigo",
                "No entran en el plan porque dependen de que te admitan, pero "
                "cierran y no vuelven hasta el ano que viene.",
                ["Convocatoria", "Cierra en", "URL"],
                [[c["nombre"], f"{c['dias_para_cerrar']} dias", c.get("url") or ""]
                 for c in convocatorias])

        if pasos:
            p1 = pasos[0]
            inf.recomendaciones.append(
                f"Esta semana: empieza {p1['nombre']}"
                + (f" en {p1['url']}" if p1.get("url") else "")
                + f". Es el paso que mas mercado te abre por hora ({p1['horas']:.0f} h).")
        if habitos:
            h1 = habitos[0]
            donde = h1["recursos"][0] if h1["recursos"] else None
            inf.recomendaciones.append(
                f"Desde esta semana, {h1['horas_semana']:g} h/semana para "
                f"{h1['nombre'].lower()}: {h1['primer_paso']}."
                + (f" Donde, sin pagar: {donde['nombre'].split(' — ')[0]} ({donde['url']})."
                   if donde else "")
                + " Cada prueba (con su URL) va a PRACTICAS en app/perfil.py.")
        inf.recomendaciones.append(
            "Al terminar cada paso, anadelo a COMPETENCIAS o CERTIFICACIONES en "
            "app/perfil.py y vuelve a llamar a este agente: el plan se recalcula "
            "con tu perfil nuevo y con las vacantes de esa semana.")
        inf.recomendaciones.append(
            "Publica el proyecto de portafolio antes de terminar la fase 2: un "
            "enlace a GitHub en el correo vale mas que otra insignia.")

        if not propio:
            inf.advertencias.append(
                "Sin PLAN_CARRERA en perfil.py: se asumio 0 USD, 8 h/semana, 12 meses "
                "y meta '10%'.")
        if not meta_valida:
            inf.advertencias.append(
                f"PLAN_CARRERA['meta'] = {plan.get('meta')!r} no es valida (valen: "
                + ", ".join(repr(m) for m in pr.RESERVA_HABITOS)
                + f"): se uso '{pr.META_POR_DEFECTO}'.")
        if sin_precio:
            inf.advertencias.append(
                "Fuera del plan por precio sin confirmar: " + "; ".join(sin_precio)
                + ". Si conoces el precio y cabe en tu presupuesto, anadelo en "
                "`ultragentes/conocimiento.py`.")
        if corpus.ampliado:
            inf.advertencias.append(f"Segmento ampliado por falta de datos: {corpus.segmento}.")
        inf.advertencias.append(
            "La cobertura mide lo que DECLARAS frente a lo que piden los anuncios; "
            "no es una probabilidad de contratacion. Las horas son estimaciones "
            "para alguien que empieza.")
        inf.metodo = (
            "Voraz: en cada paso se elige, entre certificaciones dentro de "
            "presupuesto y cursos gratuitos del catalogo, el que mas sube el "
            "objetivo por hora de estudio (x1,15 si deja credencial). Objetivo = "
            "cobertura media de las vacantes del rol si hay "
            f"{MINIMO_VACANTES_ROL}+; si no, {pct(1 - PESO_ROL_SIN_VACANTES)} "
            f"cobertura del segmento + {pct(PESO_ROL_SIN_VACANTES)} nucleo del rol. "
            "La cobertura usa el DOMINIO de cada familia (0-1): lo que declaras "
            "en 'basico' entra con 0,5 y en 'medio' o mas con 1; las horas de un "
            "curso se reparten entre lo que ensena y una familia se llena con "
            "~20 h (amplia) o ~10 h (acotada). Se respetan requisitos, el nivel "
            "(un 'medium' solo si ya tienes base, dominio >= 50%, en alguna de "
            "sus familias) y las horas de estudio, h/semana de estudio x "
            f"{SEMANAS_POR_MES} x meses. Las h/semana de estudio son las tuyas menos "
            "las que la meta reserva para los habitos del 10%: nada con 'promedio', "
            "hasta un cuarto con '10%' y hasta dos quintos con '1%' (CRITERIO, ver "
            "`practicas.RESERVA_HABITOS`). Se detiene cuando ningun "
            f"candidato sube la cobertura al menos {pct(GANANCIA_MINIMA, 1)} o tras "
            f"{MAX_PASOS} pasos.")
        if aviso_tarjetas(corpus):
            inf.advertencias.append(aviso_tarjetas(corpus))
        return inf
