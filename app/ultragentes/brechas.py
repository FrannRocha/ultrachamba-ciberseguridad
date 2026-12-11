"""
ULTRAGENTE de Brechas: ¿que te falta, y que te desbloquea cada cosa?

Un listado de "habilidades que piden" no dice que aprender primero. Este
agente mide algo mas util: para cada vacante, que familias pide y cuantas
cubres. Y de ahi saca la frase que decide: "si aprendes X, N vacantes que hoy
te quedan a UNA habilidad de distancia pasan a estar a tu alcance".

COBERTURA de una vacante = familias que pide y tu cubres / familias que pide.
Las vacantes que no mencionan ninguna familia no cuentan (no hay con que medir).
ALCANZABLE = cobertura >= 50%. Es un umbral de conversacion, no de
contratacion: a partir de ahi tu CV ya tiene de que hablar en la entrevista.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .base import Ultragente, aviso_tarjetas, como_dominio, corpus_por_defecto, pct
from .conocimiento import FAMILIAS
from .mercado import familias_por_vacante
from .perfil_ultra import familias_del_perfil

UMBRAL_ALCANZABLE = 0.5


def cobertura(pide: set[str], tienes) -> float | None:
    """Parte de lo que pide la vacante que cubres.

    `tienes` puede ser un conjunto (lo declarado: cada familia vale 1) o un
    dominio {familia: 0-1} (lo que deja un plan de estudio a medias; ver
    `base.aporte`). Con un conjunto el resultado es el mismo de siempre.
    """
    if not pide:
        return None
    if isinstance(tienes, dict):
        return sum(tienes.get(f, 0.0) for f in pide) / len(pide)
    return len(pide & tienes) / len(pide)


def metricas(por_vacante: list[set[str]], tienes) -> dict:
    """Cobertura media y proporcion de vacantes alcanzables para un perfil."""
    cobs = [c for c in (cobertura(p, tienes) for p in por_vacante) if c is not None]
    if not cobs:
        return {"medibles": 0, "media": 0.0, "alcanzables": 0, "p_alcanzables": 0.0}
    # El 1e-9 absorbe el redondeo de sumar dominios fraccionarios (0,3+0,2).
    alc = sum(1 for c in cobs if c >= UMBRAL_ALCANZABLE - 1e-9)
    return {"medibles": len(cobs), "media": sum(cobs) / len(cobs),
            "alcanzables": alc, "p_alcanzables": alc / len(cobs)}


def por_dominar(pide: set[str], dominio: dict[str, float]) -> list[str]:
    """Lo que pide la vacante y no dominas: sin declarar o a medias ("basico")."""
    return sorted(f for f in pide if dominio.get(f, 0.0) < 1 - 1e-9)


def desbloqueos(por_vacante: list[set[str]], tienes) -> Counter:
    """Por familia: cuantas vacantes pasarian a alcanzables si la dominaras.

    `tienes` puede ser un conjunto o un dominio: una familia que tienes a
    medias tambien desbloquea, si dominarla entera basta.
    """
    d = como_dominio(tienes)
    ganancia: Counter = Counter()
    for pide in por_vacante:
        c = cobertura(pide, d)
        if c is None or c >= UMBRAL_ALCANZABLE - 1e-9:
            continue
        for fam in por_dominar(pide, d):
            if cobertura(pide, {**d, fam: 1.0}) >= UMBRAL_ALCANZABLE - 1e-9:
                ganancia[fam] += 1
    return ganancia


class UltragenteBrechas(Ultragente):
    clave = "brechas"
    nombre = "ULTRAGENTE de Brechas"
    pregunta = "¿Que te falta para las vacantes de tu base, y que te desbloquea cada cosa?"
    especialidad = "cobertura de tu perfil vacante por vacante y habilidades que mas desbloquean"

    def ejecutar(self, vacantes: list[dict] | None = None, **_opciones):
        inf = self.informe()
        inf.metodo = (
            "Cobertura de una vacante = familias que pide y declaras / familias que "
            "pide; una familia en 'basico' cuenta la mitad. Alcanzable si la "
            "cobertura es >= 50%. 'Desbloquea' cuenta las vacantes por debajo del "
            "umbral que lo superarian dominando solo esa familia.")
        corpus = corpus_por_defecto(vacantes)
        tienes = familias_del_perfil()
        d = como_dominio(tienes)
        por_vacante = familias_por_vacante(corpus.vacantes)
        m = metricas(por_vacante, d)
        gana = desbloqueos(por_vacante, d)
        nombre_fam = {k: f["nombre"] for k, f in FAMILIAS.items()}

        def con_nivel(f: str) -> str:
            return nombre_fam[f] + (" (a medias)" if 0 < d.get(f, 0.0) < 1 - 1e-9 else "")

        inf.datos = {"metricas": m, "desbloqueos": dict(gana), "tienes": sorted(tienes),
                     "dominio": {f: d[f] for f in sorted(d)},
                     "n": corpus.n, "segmento": corpus.segmento}

        if not m["medibles"]:
            inf.titular = ("No hay vacantes con habilidades reconocibles en la base: "
                           "no se puede medir tu brecha todavia.")
            inf.recomendaciones.append("Corre una recoleccion y vuelve a preguntar.")
            if not tienes:
                inf.advertencias.append(
                    "Tu perfil no declara competencias reconocibles: rellena "
                    "`COMPETENCIAS` en `app/perfil.py`.")
            return inf

        inf.titular = (f"Hoy alcanzas {m['alcanzables']} de {m['medibles']} vacantes "
                       f"({pct(m['p_alcanzables'])}); de media cubres "
                       f"{pct(m['media'])} de lo que pide cada anuncio.")

        inf.seccion(
            "Lo que ya cubres",
            ", ".join(con_nivel(f) for f in sorted(tienes)) if tienes else
            "Tu perfil no declara ninguna familia reconocible. Rellena COMPETENCIAS "
            "en `app/perfil.py` (con el nivel real, sin inflar).")

        if gana:
            filas = []
            base = m["alcanzables"]
            for fam, n in gana.most_common(10):
                nuevo = metricas(por_vacante, {**d, fam: 1.0})
                filas.append([con_nivel(fam), n,
                              f"{pct(m['p_alcanzables'])} → {pct(nuevo['p_alcanzables'])}",
                              f"{base} → {nuevo['alcanzables']}"])
            inf.seccion(
                "Lo que mas te desbloquea, una habilidad cada vez",
                "Vacantes que hoy te quedan cortas y pasarian a alcanzables si "
                "aprendieras SOLO esa familia.",
                ["Si aprendes", "Desbloquea", "Alcanzables (%)", "Alcanzables (n)"],
                filas)
            ejemplo = {}
            for v, pide in zip(corpus.vacantes, por_vacante):
                c = cobertura(pide, d)
                if c is None or c >= UMBRAL_ALCANZABLE - 1e-9:
                    continue
                for fam in por_dominar(pide, d):
                    if cobertura(pide, {**d, fam: 1.0}) >= UMBRAL_ALCANZABLE - 1e-9:
                        ejemplo.setdefault(fam, []).append(v)
            fam_top, n_top = gana.most_common(1)[0]
            muestras = ejemplo.get(fam_top, [])[:5]
            if muestras:
                inf.seccion(
                    f"Ejemplos de lo que abre {nombre_fam[fam_top]}",
                    "", ["Vacante", "Empresa"],
                    [[(v.get("titulo") or "")[:70], (v.get("empresa") or "")[:30]]
                     for v in muestras])
            inf.recomendaciones.append(
                f"Prioridad 1: {nombre_fam[fam_top]}. Es lo que mas vacantes te "
                f"acerca ({n_top}) aprendiendo una sola cosa.")
            for fam, n in gana.most_common(3)[1:]:
                inf.recomendaciones.append(
                    f"Despues: {nombre_fam[fam]} ({n} vacantes mas a tu alcance).")
        else:
            inf.recomendaciones.append(
                "Ninguna habilidad sola cambia mucho tu alcance: tus brechas son de "
                "varias familias a la vez. Mira el plan del ULTRAGENTE de Carrera.")

        faltan = Counter()
        for pide in por_vacante:
            faltan.update(por_dominar(pide, d))
        if faltan:
            inf.seccion(
                "Lo que mas te piden y no dominas",
                "Sin declarar, o declarado en 'basico' (a medias).",
                ["Familia", "Vacantes que la piden", "Probabilidad"],
                [[con_nivel(f), n, pct(n / corpus.n)] for f, n in faltan.most_common(8)])

        if corpus.ampliado:
            inf.advertencias.append(f"Segmento ampliado por falta de datos: {corpus.segmento}.")
        sin_familias = corpus.n - m["medibles"]
        if sin_familias:
            inf.advertencias.append(
                f"{sin_familias} de {corpus.n} vacantes no mencionan ninguna habilidad "
                "reconocible y quedan fuera de la cobertura.")
        inf.advertencias.append(
            "Alcanzable no es 'te contratan': es 'tienes de que hablar en la "
            "entrevista'. Tu perfil se mide por lo que DECLARAS en perfil.py.")
        if aviso_tarjetas(corpus):
            inf.advertencias.append(aviso_tarjetas(corpus))
        return inf
