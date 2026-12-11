"""
ULTRAGENTE del 10%: ¿que hace el 10% de arriba en ciberseguridad, y como vas
tu frente a ellos?

La peticion que lo creo, el 9-dic-2026: "soy bueno, pero me estoy comparando
con gente normal; comparame con el 10% bueno" (la ley de Sturgeon: el 90% de
todo es mediocre) "y dime que hace ese 10% de los genios de cyber".
Contesta tres cosas:

  1. QUE HACE el 10% (y el 1%) de tu rol, practica por practica, con la
     fuente de cada afirmacion, o la palabra CRITERIO cuando no la hay
     (`conocimiento.PRACTICAS_10`).
  2. DONDE ESTAS TU en cada una, por tus PRUEBAS (perfil.py, PRACTICAS: una
     URL y una fecha), no por lo que crees saber. Y que piden los anuncios de
     tu base como prueba: eso si se MIDE.
  3. COMO VAS: tu foto de hoy contra la primera que registraste y contra el
     ritmo que prometia el plan de Carrera (tabla `trayectoria`).

Habla con el ULTRAGENTE de Carrera en los dos sentidos: lee su plan (rol,
nucleo del rol, a donde llegas y en cuantos meses), y Carrera usa la misma
regla (`practicas.py`) para reservar horas a los habitos del 10% que te
faltan y para elegir tu pico hacia el 1%.

Lo que NO hace: medir a "los mejores" de ciberseguridad. Ese registro no
existe; el 10% y el 1% de aqui son una rubrica escrita, y el informe lo dice.
"""
from __future__ import annotations

import json
from datetime import date

from nucleo import tiene_termino

from . import practicas as pr
from .base import (Ultragente, aviso_tarjetas, cargar_vacantes, comparar_proporciones,
                   corpus_por_defecto, pct, texto_de_vacante, tiene_descripcion, wilson)
from .carrera import UltragenteCarrera
from .conocimiento import FAMILIAS, FOCO_10, FUENTES_10, PICO_POR_ROL, PRACTICAS_10, ROLES
from .perfil_ultra import (certificaciones_obtenidas, familias_del_perfil,
                           ingles_declarado, pruebas_declaradas)

NIVELES_ENTRADA = ("practicas", "junior")
# 'excluido' es senior: queda fuera de TU segmento, no del mercado. Es justo
# lo que te van a pedir despues.
NIVELES_ARRIBA = ("medio", "excluido")
MINIMO_COMPARAR = 20       # anuncios por lado para decir "sube con el nivel"
DIAS_MINIMOS_RITMO = 14    # antes de dos semanas, un ritmo es ruido
DIAS_POR_MES = 30.44

FUENTE_CORTA = {"isc2_2025": "ISC2 2025", "fortinet_2025": "Fortinet 2025",
                "macnamara_2014": "Macnamara 2014", "thm_puntos": "TryHackMe",
                "ef_epi_2025": "EF EPI 2025", "imco_2015": "IMCO 2015"}
COLUMNAS_FOTO = ["fecha", "rol", "meta", "en_10_rol", "total_rol", "en_1", "nucleo_rol",
                 "alcanzables", "plan_nucleo", "plan_meses", "detalle"]


# ---------------------------------------------------------------------------
# LO QUE PIDEN LOS ANUNCIOS COMO PRUEBA (medido)
# ---------------------------------------------------------------------------
def _pide(v: dict, terminos: list[str]) -> bool:
    t = texto_de_vacante(v)
    return any(tiene_termino(t, x) for x in terminos)


def lo_que_piden(segmento: list[dict], todas: list[dict]) -> dict[str, dict]:
    """Por practica: cuantos anuncios la piden en tu segmento, en la entrada
    de toda la base y en los puestos de arriba (medio y senior).

    Solo anuncios con descripcion: una tarjeta de listado no dice que pide.
    """
    descritas = [v for v in todas if tiene_descripcion(v)]
    entrada = [v for v in descritas if v.get("nivel") in NIVELES_ENTRADA]
    arriba = [v for v in descritas if v.get("nivel") in NIVELES_ARRIBA]
    salida = {}
    for clave, conf in PRACTICAS_10.items():
        if not conf["senales"]:
            continue
        en_seg = [v for v in segmento if _pide(v, conf["senales"])]
        xe = sum(1 for v in entrada if _pide(v, conf["senales"]))
        xa = sum(1 for v in arriba if _pide(v, conf["senales"]))
        p, lo, hi = wilson(len(en_seg), len(segmento))
        z = (comparar_proporciones(xa, len(arriba), xe, len(entrada))
             if min(len(entrada), len(arriba)) >= MINIMO_COMPARAR else None)
        salida[clave] = {"x": len(en_seg), "n": len(segmento), "p": p, "lo": lo, "hi": hi,
                         "xe": xe, "ne": len(entrada), "xa": xa, "na": len(arriba),
                         "z": z, "ejemplos": [
                             f"{(v.get('titulo') or '')[:60]} ({(v.get('empresa') or '')[:30]})"
                             for v in en_seg[:2]]}
    return salida


def con_el_nivel(z: float | None) -> str:
    if z is None:
        return "—"
    if z >= 1.96:
        return "sube"
    if z <= -1.96:
        return "baja"
    return "igual"


# ---------------------------------------------------------------------------
# LA TRAYECTORIA: "¿voy bien?"
# ---------------------------------------------------------------------------
def fotos() -> list[dict]:
    """Las fotos registradas, de la primera a la ultima."""
    from almacen import conexion
    with conexion() as con:
        return [dict(r) for r in con.execute("SELECT * FROM trayectoria ORDER BY fecha")]


def guardar_foto(foto: dict) -> None:
    """Una foto por dia: registrar dos veces el mismo dia la reemplaza."""
    from almacen import conexion
    marcas = ",".join("?" * len(COLUMNAS_FOTO))
    with conexion() as con:
        con.execute(f"INSERT OR REPLACE INTO trayectoria ({','.join(COLUMNAS_FOTO)}) "
                    f"VALUES ({marcas})", [foto.get(c) for c in COLUMNAS_FOTO])


def como_vas(historia: list[dict], foto: dict, hoy: date) -> dict:
    """La foto de hoy contra la primera y contra el ritmo del plan de ese dia.

    El ritmo del plan: lo que tu nucleo del rol debia subir por dia segun el
    plan de la primera foto (llegar a `plan_nucleo` en `plan_meses`). Si has
    subido la mitad de eso, vas al 50% del ritmo. Solo con dos semanas de
    historia y el mismo rol: antes es ruido, y con otro rol no se compara.
    """
    previas = [f for f in historia if f["fecha"] < foto["fecha"]]
    if not previas:
        return {"hay_historia": False}
    base = previas[0]
    dias = (hoy - date.fromisoformat(base["fecha"])).days
    mismo_rol = base.get("rol") == foto["rol"]
    d_nucleo = (foto["nucleo_rol"] or 0) - (base.get("nucleo_rol") or 0)
    salida = {"hay_historia": True, "desde": base["fecha"], "dias": dias,
              "ultima": previas[-1]["fecha"], "rol_base": base.get("rol"),
              "mismo_rol": mismo_rol,
              "en_10_base": base.get("en_10_rol") or 0,
              "d_en_10": foto["en_10_rol"] - (base.get("en_10_rol") or 0),
              "d_en_1": foto["en_1"] - (base.get("en_1") or 0),
              "nucleo_base": base.get("nucleo_rol"), "d_nucleo": d_nucleo,
              "plan_nucleo": base.get("plan_nucleo"), "plan_meses": base.get("plan_meses"),
              "ritmo_plan": None, "meses_al_10": None}
    if dias >= DIAS_MINIMOS_RITMO and mismo_rol:
        if (base.get("plan_meses") and base.get("plan_nucleo") is not None
                and base.get("nucleo_rol") is not None):
            esperado = ((base["plan_nucleo"] - base["nucleo_rol"])
                        / (base["plan_meses"] * DIAS_POR_MES))
            if esperado > 0:
                salida["ritmo_plan"] = (d_nucleo / dias) / esperado
        faltan = foto["total_rol"] - foto["en_10_rol"]
        if salida["d_en_10"] > 0 and faltan > 0:
            salida["meses_al_10"] = faltan / (salida["d_en_10"] / dias) / DIAS_POR_MES
    return salida


def _primer_paso(clave: str, rol: str) -> str:
    paso = PRACTICAS_10[clave]["primer_paso"]
    if clave == "construir":
        return f"publica en GitHub el proyecto de portafolio de tu rol. {ROLES[rol]['proyecto']}"
    return paso


class UltragenteElite(Ultragente):
    clave = "elite"
    nombre = "ULTRAGENTE del 10%"
    pregunta = ("¿Que hace el 10% de arriba en ciberseguridad, y como vas tu frente "
                "a ellos?")
    especialidad = ("lo que HACES, con prueba, frente a lo que hace el 10% y el 1% de tu "
                    "rol; lo que los anuncios piden como prueba; tu avance en el tiempo")

    def ejecutar(self, vacantes: list[dict] | None = None, pruebas: list | None = None,
                 registrar: bool = False, hoy: date | None = None, **_opciones):
        inf = self.informe()
        hoy = hoy or date.today()
        todas = cargar_vacantes() if vacantes is None else vacantes
        crudas = pruebas_declaradas() if pruebas is None else pruebas

        # 1. El plan de Carrera: rol, nucleo del rol y a donde llega el plan.
        car = UltragenteCarrera().ejecutar(vacantes=todas, pruebas=crudas).datos
        rol = car["rol"]
        nombre_rol = ROLES[rol]["nombre"]
        meta = car["meta"]

        # 2. Tus pruebas y tu escalon en cada practica (la regla de practicas.py).
        lista = (pr.leer_pruebas(crudas, hoy)
                 + pr.pruebas_de_certificaciones(certificaciones_obtenidas()))
        ev = pr.evaluar(lista, rol, familias_del_perfil(), hoy)
        res = pr.resumen(ev, rol)
        pico = pr.elegir_pico(ev, rol)
        habitos, horas_habitos = pr.habitos(ev, rol, meta, car["horas_semana"])
        validas = [p for p in lista if not p.problema]
        nombres = {k: c["nombre"] for k, c in PRACTICAS_10.items()}

        # 3. Lo que piden los anuncios como prueba (medido).
        corpus = corpus_por_defecto(todas)
        piden = lo_que_piden(corpus.vacantes, todas)

        # 4. La foto de hoy, y la historia.
        foto = {"fecha": hoy.isoformat(), "rol": rol, "meta": meta,
                "en_10_rol": len(res["en_10"]), "total_rol": res["total_rol"],
                "en_1": len(res["en_1"]), "nucleo_rol": car["rol_inicio"],
                "alcanzables": car.get("alcanzables_inicio"),
                "plan_nucleo": car["rol_final"], "plan_meses": car.get("meses_plan"),
                "detalle": json.dumps({k: v["escalon"] for k, v in ev.items()})}
        if registrar:
            guardar_foto(foto)
        try:
            historia = fotos()
        except Exception:       # una base de solo lectura no tumba el informe
            historia = []
        avance = como_vas(historia, foto, hoy)

        inf.datos = {
            "rol": rol, "rol_nombre": nombre_rol, "meta": meta,
            "escalones": {k: v["escalon"] for k, v in ev.items()},
            "resumen": res, "pico": pico, "piden": piden,
            "habitos": habitos, "horas_habitos": horas_habitos,
            "foto": foto, "registrada": bool(registrar), "como_vas": avance,
            "pruebas": [{"practica": p.practica, "tipo": p.tipo,
                         "fecha": p.fecha.isoformat() if p.fecha else None,
                         "escalon": p.escalon, "problema": p.problema, "origen": p.origen}
                        for p in lista],
        }

        # --- TITULAR -------------------------------------------------------
        k, n = len(res["en_10"]), res["total_rol"]
        if res["estas_en"] == "1%":
            inf.titular = (f"Para {nombre_rol} estas en el 1% de la rubrica: nivel 10% en "
                           f"las {n} practicas que definen el rol y un pico de 1% en "
                           f"{nombres[pico].lower()}.")
        elif res["estas_en"] == "10%":
            inf.titular = (f"Para {nombre_rol} estas en el 10% de la rubrica: nivel 10% en "
                           f"las {n} practicas que definen el rol. Para el 1% te falta un "
                           f"pico: {nombres[pico].lower()} (el 1% "
                           f"{PRACTICAS_10[pico]['hace_el_1']}).")
        else:
            g = res["faltan"][0]
            inf.titular = (
                ("Sin pruebas registradas todavia: " if not validas else "")
                + f"para {nombre_rol} tienes nivel 10% en {k} de las {n} practicas que "
                "lo definen"
                + (f" ({', '.join(nombres[p].lower() for p in res['en_10'])})"
                   if res["en_10"] else "")
                + f". Lo primero que te separa del 10%: {nombres[g].lower()}; el 10% "
                f"{PRACTICAS_10[g]['hace_el_10']}.")

        # --- 1. QUE HACE EL 10% Y DONDE ESTAS TU -----------------------------
        del_rol = res["practicas_rol"]
        orden = del_rol + [c for c in PRACTICAS_10 if c not in del_rol]
        filas = []
        for c in orden:
            conf, e = PRACTICAS_10[c], ev[c]
            if c == "foco":
                prueba = f"{pct(e['nucleo'])} del nucleo (el 10%: {pct(FOCO_10)})"
                if e.get("a_medias"):
                    prueba += ("; a medias: "
                               + ", ".join(FAMILIAS[f]["nombre"] for f in e["a_medias"]))
            else:
                prueba = f"{e['n10']} de {e['minimo_10']} en {e['ventana_10']} dias"
                if e["n1"]:
                    prueba += f"; {e['n1']} de 1%"
            fuentes = ", ".join(FUENTE_CORTA.get(f, f) for f in conf["fuentes"]) or "criterio"
            filas.append([conf["nombre"], "si" if c in del_rol else "no",
                          conf["hace_el_10"], conf["hace_el_1"], e["escalon"], prueba,
                          fuentes])
        inf.seccion(
            f"Que hace el 10% de {nombre_rol}, y donde estas tu",
            "La escalera, igual en todas: **90%** no lo hace o solo consume (ve "
            "cursos, lee); **10%** produce pruebas publicas con regularidad; **1%** lo "
            "suyo lo usan, citan o premian otros. El 10% de tu rol tiene nivel 10% en "
            "TODAS las que dicen 'si'. 'Tus pruebas' cuenta las vigentes frente al "
            "minimo de la rubrica; 'criterio' en la fuente significa que nadie lo ha "
            "medido: es la regla del oficio, escrita para poder contarla.",
            ["Practica", "De tu rol", "El 10%", "El 1%", "Tu", "Tus pruebas", "Fuente"],
            filas)

        # --- 2. EL PICO ------------------------------------------------------
        cp = PRACTICAS_10[pico]
        texto_pico = (
            "El 1% no es 1% en todo: es nivel 10% en lo que define su rol y un PICO de "
            "1% en una practica que su rol valora. Para "
            f"{nombre_rol} los picos posibles son "
            + ", ".join(nombres[p].lower() for p in PICO_POR_ROL.get(rol, []))
            + (f". El tuyo, por lo que ya llevas, es **{cp['nombre'].lower()}** "
               if ev[pico]["escalon"] != "90%" or ev[pico]["n10"] else
               f". Sin pruebas en ninguna todavia, empieza por la primera de tu rol: "
               f"**{cp['nombre'].lower()}** ")
            + f"(hoy: {ev[pico]['escalon']}). El 1% {cp['hace_el_1']}.")
        if ev[pico]["escalon"] == "90%":
            texto_pico += f" Antes del pico, el escalon del 10%: {cp['hace_el_10']}."
        inf.seccion("Tu pico para el 1%", texto_pico)

        # --- 3. LO QUE PIDEN LOS ANUNCIOS ------------------------------------
        if piden:
            filas = []
            for c, m in sorted(piden.items(), key=lambda kv: -kv[1]["p"]):
                filas.append([
                    nombres[c], f"{m['x']}/{m['n']} ({pct(m['p'])})" if m["n"] else "—",
                    f"{pct(m['lo'])}–{pct(m['hi'])}" if m["n"] else "—",
                    f"{m['xe']}/{m['ne']} ({pct(m['xe'] / m['ne'])})" if m["ne"] else "—",
                    f"{m['xa']}/{m['na']} ({pct(m['xa'] / m['na'])})" if m["na"] else "—",
                    con_el_nivel(m["z"])])
            inf.seccion(
                "Lo que piden los anuncios como prueba (medido)",
                "Anuncios con descripcion que mencionan la practica o su prueba "
                "(laboratorios, GitHub, CTF, una certificacion por su nombre, "
                "documentar...). 'Tu segmento': " + corpus.segmento + ". 'Puestos de "
                "arriba': nivel medio y senior de tu base, lo que te pediran despues. "
                "'Con el nivel': prueba z entre la entrada y arriba de toda la base; "
                "'sube' o 'baja' solo con |z| >= 1,96.",
                ["Practica", "Tu segmento", "IC 95%", "Entrada (toda la base)",
                 "Puestos de arriba", "Con el nivel"], filas)

        # --- 4. COMO VAS -----------------------------------------------------
        hoy_txt = (f"Hoy: nivel 10% en {k} de {n} practicas de tu rol, {len(res['en_1'])} en "
                   f"1%; cubres {pct(car['rol_inicio'])} del rol segun Carrera (nucleo y, "
                   "a medio peso, complemento)"
                   + (f" y alcanzas {pct(car['alcanzables_inicio'])} de tus vacantes"
                      if car.get("alcanzables_inicio") is not None else "") + ".")
        if not avance["hay_historia"]:
            texto = hoy_txt + (
                " Es tu primera foto: tu punto de partida. Vuelve a registrar en unas "
                "semanas y el agente te dira si vas al ritmo del plan."
                if registrar else
                " Sin historia todavia: registra hoy tu punto de partida con `python "
                "app/ultra.py elite --registrar` (o di \"ver como voy\" en Claude Code). "
                "Desde la segunda foto, el agente te dice si vas al ritmo del plan.")
            inf.seccion("Como vas", texto)
        else:
            a = avance
            partes = [hoy_txt,
                      f"Desde tu primera foto ({a['desde']}, hace {a['dias']} dias): "
                      f"practicas del rol en 10% {a['en_10_base']} → {k} "
                      f"({a['d_en_10']:+d}); rol cubierto "
                      f"{pct(a['nucleo_base'] or 0)} → {pct(car['rol_inicio'])}."]
            if not a["mismo_rol"]:
                partes.append(f"Cambiaste de rol ({a['rol_base']} → {rol}): las practicas "
                              "del rol y el ritmo del plan no se comparan directo.")
            elif a["ritmo_plan"] is not None:
                partes.append(
                    f"Vas al {pct(a['ritmo_plan'])} del ritmo que prometia el plan ese dia "
                    f"(llegar a {pct(a['plan_nucleo'])} del rol en "
                    f"{a['plan_meses']:.1f} meses).")
            elif a["dias"] < DIAS_MINIMOS_RITMO:
                partes.append(f"Con menos de {DIAS_MINIMOS_RITMO} dias de historia, el "
                              "ritmo aun es ruido.")
            if a["meses_al_10"] is not None:
                partes.append(f"A este ritmo, nivel 10% en todas las practicas de tu rol "
                              f"en unos {a['meses_al_10']:.0f} meses.")
            filas = [[f["fecha"], f["rol"], f"{f['en_10_rol']}/{f['total_rol']}", f["en_1"],
                      pct(f["nucleo_rol"] or 0),
                      pct(f["alcanzables"]) if f.get("alcanzables") is not None else "—"]
                     for f in historia[-6:] if f["fecha"] < foto["fecha"]]
            filas.append([f"{foto['fecha']} (hoy)", rol, f"{k}/{n}", foto["en_1"],
                          pct(car["rol_inicio"]),
                          pct(car["alcanzables_inicio"])
                          if car.get("alcanzables_inicio") is not None else "—"])
            inf.seccion("Como vas", " ".join(partes),
                        ["Fecha", "Rol", "Practicas del rol en 10%", "En 1%",
                         "Rol cubierto (Carrera)", "Alcanzables"], filas)

        # --- 5. LOS HABITOS QUE EL PLAN RESERVA ------------------------------
        if habitos:
            inf.seccion(
                "Lo que el plan de Carrera te reserva para llegar",
                f"Tu meta es '{meta}' (PLAN_CARRERA['meta']): de tus "
                f"{car['horas_semana']:g} h/semana, {horas_habitos:g} van a estos "
                "habitos y el resto al plan de estudio (`python app/ultra.py carrera`).",
                ["Habito", "h/semana", "Hoy", "Hacia", "Primer paso", "Donde, sin pagar"],
                [[h["nombre"], f"{h['horas_semana']:g}", h["hoy"], h["hacia"],
                  _primer_paso(h["practica"], rol), pr.donde_texto(h["recursos"])]
                 for h in habitos])
        elif meta == "promedio":
            inf.seccion(
                "Lo que el plan de Carrera te reserva para llegar",
                "Nada: tu meta es 'promedio', asi que el plan llena todas tus horas con "
                "cursos. Pon PLAN_CARRERA['meta'] = '10%' para que reserve horas a "
                "producir pruebas.")

        # --- 6. PRUEBAS QUE NO CUENTAN --------------------------------------
        no_cuentan = [(p, p.problema) for p in lista if p.problema]
        no_cuentan += [(p, f"caducada: el 10% se mide por lo de los ultimos "
                           f"{PRACTICAS_10[p.practica]['ventana_10']} dias")
                       for c in ev.values() for p in c.get("caducadas", [])]
        if no_cuentan:
            inf.seccion(
                "Pruebas que no cuentan",
                "Estan en PRACTICAS de perfil.py pero no suben tu escalon. Corrigelas o "
                "quitalas: un reclutador las leera igual que este agente.",
                ["Practica", "Tipo", "Fecha", "Por que no cuenta"],
                [[p.practica or "—", p.tipo or "—",
                  p.fecha.isoformat() if p.fecha else "—", motivo]
                 for p, motivo in no_cuentan])

        # --- 7. FUENTES -----------------------------------------------------
        usadas = sorted({f for c in orden for f in PRACTICAS_10[c]["fuentes"]}
                        | {"macnamara_2014"})
        inf.seccion("Fuentes", "\n".join(
            f"- **{FUENTE_CORTA.get(f, f)}**: {FUENTES_10[f]['que']} ({FUENTES_10[f]['url']}"
            f", comprobado {FUENTES_10[f]['comprobado']})" for f in usadas))

        # --- RECOMENDACIONES ------------------------------------------------
        if res["faltan"]:
            g = res["faltan"][0]
            reservado = next((h for h in habitos if h["practica"] == g), None)
            donde = pr.recursos(g, rol, limite=1)
            inf.recomendaciones.append(
                f"Esta semana, {nombres[g].lower()}: {_primer_paso(g, rol)}."
                + (f" Donde, sin pagar: {donde[0]['nombre'].split(' — ')[0]} "
                   f"({donde[0]['url']})." if donde else "")
                + (f" El plan de Carrera ya te reserva {reservado['horas_semana']:g} "
                   "h/semana para esto." if reservado else ""))
        # La ganancia mas barata de todas: una hora, una vez. Si tu ingles es el
        # que declaras, el EF SET lo convierte en prueba; si no lo es, te lo dice
        # antes que un reclutador.
        if ev["ingles"]["escalon"] == "90%":
            ef = pr.recursos("ingles", rol, limite=1)
            if ef:
                inf.recomendaciones.append(
                    f"Una sola vez, una hora: {ef[0]['nombre'].split(' — ')[0]} "
                    f"({ef[0]['url']}, gratis). Si tu ingles es el que declaras, sales con "
                    "un certificado con URL: anotalo en PRACTICAS como ('ingles', 'b2' o "
                    "'c1', fecha, url) y esa practica sube al 10% hoy mismo.")
        if not [p for p in validas if p.origen == "PRACTICAS"]:
            inf.recomendaciones.append(
                "Anota tus pruebas en PRACTICAS de app/perfil.py: (practica, tipo, "
                "fecha, url, nota). Sin URL no cuenta: es lo mismo que hara el "
                "reclutador.")
        if not registrar:
            inf.recomendaciones.append(
                "Registra tu foto de hoy (`python app/ultra.py elite --registrar`, o "
                "\"ver como voy\" en Claude Code) y repitelo cada mes: el agente compara "
                "contra tu punto de partida y contra el ritmo del plan.")
        inf.recomendaciones.append(
            f"Para el 1%, un pico y no todo: {cp['nombre'].lower()}. El 1% "
            f"{cp['hace_el_1']}.")
        if meta == "promedio":
            inf.recomendaciones.append(
                "Tu meta es 'promedio': pon PLAN_CARRERA['meta'] = '10%' en "
                "app/perfil.py para que el plan reserve horas a producir pruebas.")

        # --- LO QUE NO SABE ---------------------------------------------------
        inf.advertencias.append(
            "El 10% y el 1% de este informe son una RUBRICA escrita en "
            "`ultragentes/conocimiento.py`, no un percentil medido: no existe un "
            "registro de los mejores de ciberseguridad contra el que medirte, y la "
            "ley de Sturgeon es un dicho, no una medicion. Solo un 'Top N%' de una "
            "plataforma compara contra una poblacion real: la de esa plataforma.")
        inf.advertencias.append(
            "El agente no abre las URL (no sale a internet): comprueba que haya URL y "
            "fecha. Que la prueba diga lo que dices es tu responsabilidad, como todo "
            "perfil.py.")
        if any(p.tipo == "percentil" and not p.problema for p in lista):
            inf.advertencias.append(
                "Tus percentiles de plataforma comparan contra sus usuarios activos, y "
                "los puntos miden cuanto practicas, no tu nivel (fuente TryHackMe).")
        dicho = ingles_declarado()
        if dicho and ev["ingles"]["escalon"] == "90%":
            inf.advertencias.append(
                f"Declaras ingles \"{dicho}\" en perfil.py, pero sin constancia: para "
                "este agente no cuenta hasta que haya la URL de un examen (EF SET es "
                "gratis).")
        if corpus.n < 30:
            inf.advertencias.append(
                f"Solo {corpus.n} anuncios con descripcion en tu segmento: lo que piden "
                "como prueba es orientativo.")
        if aviso_tarjetas(corpus):
            inf.advertencias.append(aviso_tarjetas(corpus))

        inf.metodo = (
            "Tu escalon en cada practica sale de tus PRUEBAS (PRACTICAS en perfil.py: "
            "practica, tipo, fecha, URL) y de tus certificaciones obtenidas: 10% con el "
            "minimo de pruebas vigentes de la rubrica (por ejemplo, 4 writeups en un "
            "ano); 1% con una prueba de 1% de los ultimos dos anos y la regularidad "
            "del 10%. Lo que no tiene URL o fecha no cuenta, y lo viejo caduca. "
            "'Profundidad en un rol' se calcula: lo que cubres del nucleo del rol, "
            "cada familia entera si la declaras en 'medio' o mas y la mitad en "
            f"'basico' (10% desde {pct(FOCO_10)}). Por que pruebas y no horas: en las "
            "profesiones la practica deliberada explica menos del 1% de las "
            "diferencias de rendimiento (Macnamara 2014). Lo que piden los anuncios "
            "se mide con terminos por practica sobre anuncios con descripcion; "
            "intervalo de Wilson al 95% y prueba z entre la entrada y los puestos de "
            "arriba. El rol, el nucleo y el plan salen del ULTRAGENTE de Carrera; la "
            "historia, de la tabla `trayectoria` (una foto por dia, solo cuando se "
            "registra).")
        return inf
