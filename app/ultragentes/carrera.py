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

from .base import Ultragente, corpus_por_defecto, familias_en, pct
from .brechas import metricas
from .conocimiento import CERTIFICACIONES, FAMILIAS, ROLES
from .mercado import demanda
from .perfil_ultra import certs_que_ya_tienes, familias_del_perfil, plan_carrera
from .roles import medir_roles, roles_de

SEMANAS_POR_MES = 4.33
MAX_PASOS = 8
MINIMO_VACANTES_ROL = 15     # menos que esto y el plan se optimiza para el segmento
GANANCIA_MINIMA = 0.002      # por debajo, el paso no mueve nada medible
HORAS_PROYECTO = 30
BONO_CREDENCIAL = 1.15       # a igual ganancia, mejor algo que se pone en el CV
AREA_A_FAMILIA = {"nube": "nube", "ia": "ia_ml", "redes": "redes"}


def _horas_de(duracion: str | None) -> float:
    """'10-15 horas' -> 12.5; '120 horas' -> 120; lo demas -> 20 (supuesto dicho)."""
    t = normalizar(duracion or "")
    m = re.search(r"(\d+)\s*(?:-|a)\s*(\d+)\s*h", t)
    if m:
        return (int(m.group(1)) + int(m.group(2))) / 2
    m = re.search(r"(\d+)\s*h", t)
    if m:
        return float(m.group(1))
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

    todas_menciones = [(m, f"cert:{k}") for k, c in CERTIFICACIONES.items()
                       for m in c["menciones"] if len(m) > 4]
    for cu in _cursos_disponibles():
        if (cu.get("gratis") or "") not in ("total", "examen-pago"):
            continue
        if (cu.get("convocatoria") or "") == "cerrada" or cu.get("elegible") == 0:
            continue
        texto = normalizar(" ".join(str(cu.get(k) or "") for k in
                                    ("nombre", "descripcion", "credencial")))
        # Un curso que ES la ruta de una certificacion ya listada no se repite.
        if any(tiene_termino(texto, m) for m, _ in todas_menciones):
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
    return salida, sin_precio


class Objetivo:
    """La medida de exito del plan: cobertura de las vacantes de tu rol.

    Sin vacantes suficientes cae a una medida a priori: las familias del rol
    pesadas (nucleo 1, complemento 0,5). El informe dice cual se uso.
    """

    def __init__(self, por_vacante: list[set[str]], rol: dict):
        self.por_vacante = por_vacante
        medibles = sum(1 for p in por_vacante if p)
        self.medido = medibles >= 10
        self.pesos = {f: 1.0 for f in rol["nucleo"]}
        self.pesos.update({f: 0.5 for f in rol["complemento"] if f not in self.pesos})

    def valor(self, tienes: set[str]) -> float:
        if self.medido:
            return metricas(self.por_vacante, tienes)["media"]
        total = sum(self.pesos.values()) or 1
        return sum(w for f, w in self.pesos.items() if f in tienes) / total

    def alcanzables(self, tienes: set[str]) -> float | None:
        return metricas(self.por_vacante, tienes)["p_alcanzables"] if self.medido else None


def nivel_alcanzable(c: dict, tienes: set[str]) -> bool:
    """¿Tienes base para este paso? La regla de los niveles entry/medium.

      entry     siempre.
      medium    si ya cubres ALGUNA de las familias que ensena: un curso
                intermedio de AppSec sin nada de AppSec ni de web es tiempo
                perdido aunque "suba la cobertura" sobre el papel.
      advanced  si ya cubres al menos la MITAD de lo que ensena.
    """
    nivel = c.get("nivel") or "entry"
    if nivel == "entry":
        return True
    comunes = len(c["cubre"] & tienes)
    if nivel == "medium":
        return comunes > 0
    return 2 * comunes >= len(c["cubre"])


def planificar(objetivo: Objetivo, tienes: set[str], cands: list[dict],
               presupuesto: float, horas_totales: float,
               proba: dict[str, float]) -> list[dict]:
    """El voraz: en cada paso, lo que mas cobertura anade por hora."""
    elegidos: list[dict] = []
    actual = set(tienes)
    gastado, horas = 0.0, 0.0
    hechos: set[str] = set()
    restantes = list(cands)
    while len(elegidos) < MAX_PASOS:
        v0 = objetivo.valor(actual)
        mejor, mejor_ratio = None, 0.0
        for c in restantes:
            if any(r not in hechos for r in c["requiere"]):
                continue
            if not nivel_alcanzable(c, actual):
                continue
            if gastado + c["costo"] > presupuesto:
                continue
            if horas + c["horas"] > horas_totales and elegidos:
                continue
            ganancia = objetivo.valor(actual | c["cubre"]) - v0
            if ganancia < GANANCIA_MINIMA:
                continue
            ratio = ganancia / max(c["horas"], 1)
            if c["credencial"]:
                ratio *= BONO_CREDENCIAL
            if ratio > mejor_ratio:
                mejor, mejor_ratio = c, ratio
        if not mejor:
            break
        nuevas = mejor["cubre"] - actual
        antes_alc = objetivo.alcanzables(actual)
        actual |= mejor["cubre"]
        horas += mejor["horas"]
        gastado += mejor["costo"]
        hechos.add(mejor["id"])
        restantes.remove(mejor)
        elegidos.append({**mejor, "nuevas": sorted(nuevas, key=lambda f: -proba.get(f, 0)),
                         "antes": v0, "despues": objetivo.valor(actual),
                         "alc_antes": antes_alc, "alc_despues": objetivo.alcanzables(actual),
                         "horas_acum": horas, "gasto_acum": gastado})
    return elegidos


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

    def ejecutar(self, vacantes: list[dict] | None = None, **_opciones):
        inf = self.informe()
        plan, propio = plan_carrera()
        presupuesto = float(plan.get("presupuesto_usd") or 0)
        horas_semana = float(plan.get("horas_semana") or 8)
        meses = float(plan.get("meses") or 12)
        horas_totales = horas_semana * SEMANAS_POR_MES * meses

        corpus = corpus_por_defecto(vacantes)
        tienes = familias_del_perfil()
        nombre_fam = {k: f["nombre"] for k, f in FAMILIAS.items()}

        # 1. El rol objetivo
        roles = medir_roles(corpus.vacantes, tienes)
        elegido_por_perfil = plan.get("rol_objetivo") in ROLES
        rol_clave = plan["rol_objetivo"] if elegido_por_perfil else roles[0]["clave"]
        rol = ROLES[rol_clave]

        # 2. Las vacantes contra las que se optimiza
        d = demanda(corpus)
        por_vacante_todo = d["por_vacante"]
        del_rol = [p for v, p in zip(corpus.vacantes, por_vacante_todo)
                   if rol_clave in roles_de(v.get("titulo") or "")]
        if len(del_rol) >= MINIMO_VACANTES_ROL:
            por_vacante, sobre = del_rol, f"las {len(del_rol)} vacantes de {rol['nombre']}"
        else:
            por_vacante = por_vacante_todo
            sobre = (f"las {corpus.n} vacantes de tu segmento" if corpus.n else
                     "ninguna vacante: la base aun no tiene recoleccion")
        proba = {f["clave"]: f["p"] for f in d["familias"]}
        objetivo = Objetivo(por_vacante, rol)

        # 3. Candidatos y plan
        cands, sin_precio = candidatos(certs_que_ya_tienes(), presupuesto)
        pasos = planificar(objetivo, tienes, cands, presupuesto, horas_totales, proba)

        inicio = objetivo.valor(tienes)
        final = pasos[-1]["despues"] if pasos else inicio
        alc0 = objetivo.alcanzables(tienes)
        alc1 = pasos[-1]["alc_despues"] if pasos else alc0
        horas_plan = pasos[-1]["horas_acum"] if pasos else 0
        n_pasos = f"{len(pasos)} paso" + ("" if len(pasos) == 1 else "s")
        meses_plan = horas_plan / (horas_semana * SEMANAS_POR_MES) if horas_semana else 0

        inf.datos = {
            "rol": rol_clave, "rol_nombre": rol["nombre"],
            "rol_desde_perfil": elegido_por_perfil,
            "presupuesto_usd": presupuesto, "horas_semana": horas_semana,
            "medido": objetivo.medido, "sobre": sobre,
            "cobertura_inicio": inicio, "cobertura_final": final,
            "alcanzables_inicio": alc0, "alcanzables_final": alc1,
            "pasos": [{k: (sorted(v) if isinstance(v, set) else v)
                       for k, v in p.items() if k != "menciones"} for p in pasos],
        }

        if pasos:
            if objetivo.medido and alc0 is not None:
                inf.titular = (
                    f"Rol objetivo: {rol['nombre']}. En {n_pasos} (~{horas_plan:.0f} h, "
                    f"{meses_plan:.1f} meses a {horas_semana:.0f} h/semana, "
                    f"{pasos[-1]['gasto_acum']:.0f} USD) tus vacantes alcanzables pasan de "
                    f"{pct(alc0)} a {pct(alc1)}.")
            else:
                inf.titular = (
                    f"Rol objetivo: {rol['nombre']}. En {n_pasos} (~{horas_plan:.0f} h) "
                    f"cubres {pct(final)} de lo que pide el rol (hoy {pct(inicio)}).")
        else:
            inf.titular = (f"Rol objetivo: {rol['nombre']}. No hay nada en el catalogo, "
                           "dentro de tu presupuesto, que mejore tu cobertura.")

        inf.seccion(
            "Punto de partida",
            f"**Rol:** {rol['nombre']} "
            + ("(lo fijaste en perfil.py)" if elegido_por_perfil else
               "(elegido por el ULTRAGENTE de Roles: demanda x encaje)")
            + f".\n\n**Ya cubres:** "
            + (", ".join(nombre_fam[f] for f in sorted(tienes)) or "nada declarado")
            + f".\n\n**Medido sobre:** {sobre}"
            + ("." if objetivo.medido else
               " — insuficientes; el plan usa el nucleo del rol como referencia."))

        if pasos:
            filas = []
            for i, p in enumerate(pasos, 1):
                mes = p["horas_acum"] / (horas_semana * SEMANAS_POR_MES)
                ensena = ", ".join(
                    f"{nombre_fam[f]}" + (f" ({pct(proba[f])})" if proba.get(f) else "")
                    for f in p["nuevas"])
                alc = (f"{pct(p['alc_antes'])} → {pct(p['alc_despues'])}"
                       if p["alc_antes"] is not None else "—")
                filas.append([i, fase(mes), p["nombre"], p.get("nivel", "entry"), p["tipo"],
                              "gratis" if p["costo"] == 0 else f"{p['costo']:.0f} USD",
                              f"{p['horas']:.0f}", ensena,
                              f"{pct(p['antes'])} → {pct(p['despues'])}", alc,
                              f"mes {mes:.1f}"])
            inf.seccion(
                "El plan, paso a paso",
                "Entre parentesis, la probabilidad de que una vacante de tu segmento "
                "pida esa familia. 'Cobertura' es lo que cubres, de media, de lo que "
                "pide cada vacante; 'Alcanzables', las vacantes donde cubres al menos "
                "la mitad.",
                ["#", "Fase", "Que", "Nivel", "Tipo", "Costo", "Horas", "Te ensena",
                 "Cobertura", "Alcanzables", "Terminas"], filas)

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
        inf.recomendaciones.append(
            "Al terminar cada paso, anadelo a COMPETENCIAS o CERTIFICACIONES en "
            "app/perfil.py y vuelve a llamar a este agente: el plan se recalcula "
            "con tu perfil nuevo y con las vacantes de esa semana.")
        inf.recomendaciones.append(
            "Publica el proyecto de portafolio antes de terminar la fase 2: un "
            "enlace a GitHub en el correo vale mas que otra insignia.")

        if not propio:
            inf.advertencias.append(
                "Sin PLAN_CARRERA en perfil.py: se asumio 0 USD, 8 h/semana y 12 meses.")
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
            "presupuesto y cursos gratuitos del catalogo, el que mas sube la "
            "cobertura media de las vacantes objetivo por hora de estudio (x1,15 si "
            "deja credencial), respetando requisitos, el nivel (un 'medium' solo "
            "si ya tienes base en alguna de sus familias) y las horas disponibles "
            f"(h/semana x {SEMANAS_POR_MES} x meses). Se detiene cuando ningun "
            f"candidato sube la cobertura al menos {pct(GANANCIA_MINIMA, 1)} o tras "
            f"{MAX_PASOS} pasos.")
        return inf
