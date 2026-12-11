"""
ULTRAGENTE de Mercado: ¿que habilidades pide el mercado, y con que probabilidad?

La pregunta que contesta es estrecha a proposito: de cada 100 vacantes de TU
segmento, ¿cuantas piden SIEM, cuantas nube, cuantas Python? Y, si hay
historia suficiente en la base, ¿eso esta subiendo o bajando?

"Probabilidad de demanda" aqui significa una cosa concreta y comprobable: la
proporcion de vacantes del segmento cuyo anuncio menciona la familia de
habilidades, con su intervalo de confianza del 95% (Wilson). Es la
probabilidad de que una vacante cualquiera de tu segmento te la pida.

Los demas agentes beben de aqui: `demanda()` es la medicion compartida.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations

from .base import (Corpus, Ultragente, aviso_tarjetas, comparar_proporciones,
                   como_dominio, corpus_por_defecto, familias_en, particion_temporal,
                   pct, texto_de_vacante, wilson)
from .conocimiento import FAMILIAS
from .perfil_ultra import familias_del_perfil

MINIMO_TENDENCIA = 20      # vacantes por lado para hablar de "sube" o "baja"


def familias_por_vacante(vacantes: list[dict]) -> list[set[str]]:
    return [familias_en(texto_de_vacante(v), FAMILIAS) for v in vacantes]


def demanda(corpus: Corpus) -> dict:
    """La medicion de la que viven los demas agentes.

    Devuelve, por familia: n, proporcion, intervalo y tendencia; mas las
    familias de cada vacante (para que otros agentes no recalculen).
    """
    vacs = corpus.vacantes
    por_vacante = familias_por_vacante(vacs)
    conteo: Counter = Counter()
    for fams in por_vacante:
        conteo.update(fams)

    recientes, anteriores = particion_temporal(vacs)
    ids_recientes = {id(v) for v in recientes}
    hay_tendencia = (len(recientes) >= MINIMO_TENDENCIA
                     and len(anteriores) >= MINIMO_TENDENCIA)
    rec_conteo: Counter = Counter()
    ant_conteo: Counter = Counter()
    if hay_tendencia:
        for v, fams in zip(vacs, por_vacante):
            (rec_conteo if id(v) in ids_recientes else ant_conteo).update(fams)

    familias = []
    for clave, f in FAMILIAS.items():
        x = conteo.get(clave, 0)
        p, lo, hi = wilson(x, len(vacs))
        tendencia, z = "sin historia", None
        if hay_tendencia:
            z = comparar_proporciones(rec_conteo.get(clave, 0), len(recientes),
                                      ant_conteo.get(clave, 0), len(anteriores))
            if z is None:
                tendencia = "sin historia"
            elif z >= 1.96:
                tendencia = "sube"
            elif z <= -1.96:
                tendencia = "baja"
            else:
                tendencia = "estable"
        familias.append({"clave": clave, "nombre": f["nombre"], "n": x,
                         "p": p, "lo": lo, "hi": hi,
                         "tendencia": tendencia, "z": z})
    familias.sort(key=lambda d: d["p"], reverse=True)

    pares: Counter = Counter()
    for fams in por_vacante:
        for a, b in combinations(sorted(fams), 2):
            pares[(a, b)] += 1

    return {
        "n": len(vacs), "segmento": corpus.segmento, "ampliado": corpus.ampliado,
        "familias": familias,
        "por_vacante": por_vacante,
        "pares": pares.most_common(8),
        "recientes": len(recientes), "anteriores": len(anteriores),
        "hay_tendencia": hay_tendencia,
    }


FLECHA = {"sube": "sube", "baja": "baja", "estable": "estable",
          "sin historia": "—"}


def _lo_tienes(dominio: float) -> str:
    """'si' entera, 'a medias' en 'basico', 'no' sin declarar."""
    if dominio >= 1 - 1e-9:
        return "si"
    return "a medias" if dominio > 0 else "no"


class UltragenteMercado(Ultragente):
    clave = "mercado"
    nombre = "ULTRAGENTE de Mercado"
    pregunta = ("¿Que habilidades pide el mercado de tu segmento, con que "
                "probabilidad, y hacia donde se mueve?")
    especialidad = "probabilidad de demanda por familia de habilidades, con intervalo y tendencia"

    def ejecutar(self, vacantes: list[dict] | None = None, **_opciones):
        inf = self.informe()
        inf.metodo = (
            "Para cada vacante de ciberseguridad o IA vista en los ultimos 180 dias, "
            "con descripcion de al menos 300 caracteres, se buscan, como palabra "
            "entera en titulo y descripcion, los terminos de "
            "cada familia (`ultragentes/conocimiento.py`). Probabilidad = vacantes "
            "que la mencionan / vacantes del segmento; intervalo de Wilson al 95%. "
            "Tendencia: prueba z de dos proporciones entre los ultimos 30 dias y "
            "lo anterior; 'sube' o 'baja' solo con |z| >= 1,96.")
        corpus = corpus_por_defecto(vacantes)
        d = demanda(corpus)
        tienes = familias_del_perfil()
        dom = como_dominio(tienes)
        inf.datos = {k: v for k, v in d.items() if k != "por_vacante"}
        inf.datos["tienes"] = sorted(tienes)
        inf.datos["dominio"] = {f: dom[f] for f in sorted(dom)}

        if d["n"] == 0:
            inf.titular = ("La base no tiene vacantes de ciberseguridad o IA de los "
                           "ultimos meses: no hay mercado que medir todavia.")
            inf.recomendaciones.append(
                "Corre una recoleccion (`python app/pipeline.py` o el ciclo "
                "`python app/dia.py`) y vuelve a llamar a este agente.")
            inf.advertencias.append("Sin vacantes, cualquier porcentaje seria inventado.")
            return inf

        top = [f for f in d["familias"] if f["n"] > 0]
        if top:
            t = top[0]
            inf.titular = (f"En tu segmento ({d['n']} vacantes), lo mas pedido es "
                           f"{t['nombre']}: {pct(t['p'])} de los anuncios "
                           f"(entre {pct(t['lo'])} y {pct(t['hi'])} con 95% de confianza).")
        else:
            inf.titular = (f"{d['n']} vacantes en tu segmento, pero ninguna menciona "
                           "habilidades concretas: los anuncios son demasiado escuetos.")

        filas = []
        for f in d["familias"]:
            if f["n"] == 0:
                continue
            filas.append([f["nombre"], f["n"], pct(f["p"]),
                          f"{pct(f['lo'])}–{pct(f['hi'])}",
                          FLECHA[f["tendencia"]],
                          _lo_tienes(dom.get(f["clave"], 0.0))])
        inf.seccion(
            "Probabilidad de que una vacante de tu segmento lo pida",
            f"Segmento: **{d['segmento']}**. Una fila por familia de habilidades; "
            "el intervalo es el rango donde esta el valor real con 95% de confianza.",
            ["Familia", "Vacantes", "Probabilidad", "IC 95%", "Tendencia (30 dias)",
             "Ya lo tienes"], filas)

        if d["pares"]:
            nombres = {k: v["nombre"] for k, v in FAMILIAS.items()}
            inf.seccion(
                "Combinaciones que el mercado pide juntas",
                "Si dos familias aparecen juntas a menudo, aprenderlas juntas rinde mas.",
                ["Combinacion", "Vacantes", "Probabilidad"],
                [[f"{nombres[a]} + {nombres[b]}", n, pct(n / d["n"])]
                 for (a, b), n in d["pares"]])

        huecos = [f for f in d["familias"]
                  if f["clave"] not in tienes and f["lo"] >= 0.10]
        for f in huecos[:3]:
            inf.recomendaciones.append(
                f"Aprende {f['nombre']}: lo pide al menos el {pct(f['lo'])} de tus "
                f"vacantes (estimacion central {pct(f['p'])}) y tu perfil no lo declara.")
        subiendo = [f for f in d["familias"] if f["tendencia"] == "sube"]
        if subiendo:
            inf.recomendaciones.append(
                "Demanda al alza en los ultimos 30 dias: "
                + ", ".join(f["nombre"] for f in subiendo[:4]) + ".")
        if not huecos:
            # Con muestras chicas ningun limite inferior pasa del 10%, y eso NO
            # significa que no te falte nada. Antes este caso decia "tu perfil
            # ya declara lo que se pide" con IA/ML al 17% sin declarar
            # (medido el 9-dic-2026 sobre 48 vacantes reales). Se recomienda
            # lo mas pedido que no tienes, diciendo que la muestra es chica.
            sin_tener = [f for f in d["familias"]
                         if f["clave"] not in tienes and f["n"] > 0][:3]
            if sin_tener:
                inf.recomendaciones.append(
                    "Lo mas pedido que tu perfil no declara: "
                    + "; ".join(f"{f['nombre']} ({pct(f['p'])}, IC {pct(f['lo'])}–"
                                f"{pct(f['hi'])})" for f in sin_tener)
                    + ". Con esta muestra ninguna supera con seguridad el 10%: "
                    "tomalo como direccion, no como prioridad cerrada.")
            else:
                inf.recomendaciones.append(
                    "Tu perfil ya declara todo lo que piden estas vacantes; el "
                    "siguiente paso es demostrarlo (proyecto o certificacion).")

        if d["n"] < 30:
            inf.advertencias.append(
                f"Solo {d['n']} vacantes: los intervalos son anchos. Tomalo como "
                "orientacion, no como verdad.")
        if d["ampliado"]:
            inf.advertencias.append(
                "Tu segmento natural (practicas y junior abiertas a Mexico) tenia "
                f"menos de 30 vacantes; se midio sobre: {d['segmento']}.")
        if not d["hay_tendencia"]:
            inf.advertencias.append(
                f"Sin tendencia: hacen falta {MINIMO_TENDENCIA}+ vacantes en los "
                f"ultimos 30 dias y {MINIMO_TENDENCIA}+ antes (hay {d['recientes']} "
                f"y {d['anteriores']}). Con unas semanas de recoleccion aparecera.")
        if aviso_tarjetas(corpus):
            inf.advertencias.append(aviso_tarjetas(corpus))

        return inf
