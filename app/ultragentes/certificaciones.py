"""
ULTRAGENTE de Certificaciones: ¿que certificacion te da mas mercado por hora y
por dolar?

Dos maneras de que una certificacion valga, y se miden por separado porque no
coinciden:

  1. POR NOMBRE: el anuncio la pide literalmente ("Security+ deseable"). Pasa
     el filtro de RR.HH. aunque nadie mire lo que sabes.
  2. POR TEMARIO: te ensena familias que tus vacantes piden. Sube tu cobertura
     aunque ningun anuncio la nombre.

El ranking usa las dos, y lo cruza con lo que cuesta EN TU CASO: con
presupuesto cero, una certificacion de 400 USD no es "cara", es imposible, y
el agente la separa en vez de recomendarla con un asterisco.
"""
from __future__ import annotations

from nucleo import tiene_termino

from .base import (Ultragente, aporte, aviso_tarjetas, como_dominio, corpus_por_defecto,
                   pct, sumar_dominio, texto_de_vacante, wilson)
from .brechas import metricas
from .conocimiento import CERTIFICACIONES, FAMILIAS
from .mercado import familias_por_vacante
from .perfil_ultra import certs_que_ya_tienes, familias_del_perfil, plan_carrera


def menciones(textos: list[str], cert: dict) -> int:
    """Vacantes (ya normalizadas) que nombran la certificacion."""
    return sum(1 for t in textos
               if any(tiene_termino(t, m) for m in cert["menciones"]))


def alcance_economico(cert: dict, presupuesto: float) -> str:
    costo = cert.get("costo_usd")
    if costo is None:
        return "precio sin confirmar"
    if costo == 0:
        return "gratis"
    return "en tu presupuesto" if costo <= presupuesto else "fuera de presupuesto"


def evaluar(vacantes: list[dict], tienes, presupuesto: float,
            ya: set[str] | None = None) -> list[dict]:
    """Una fila por certificacion, con todo lo que pesa en la decision.

    `tienes`: conjunto o dominio {familia: 0-1} (lo de "basico" vale la mitad).
    """
    ya = ya or set()
    dominio = como_dominio(tienes)
    por_vacante = familias_por_vacante(vacantes)
    textos = [texto_de_vacante(v) for v in vacantes]
    base = metricas(por_vacante, dominio)
    n = len(vacantes)
    salida = []
    for clave, c in CERTIFICACIONES.items():
        if clave in ya:
            continue
        # Lo que te ensena y aun no dominas: sin declarar o a medias.
        nuevas = {f for f in c["cubre"] if dominio.get(f, 0.0) < 1 - 1e-9}
        horas = c.get("horas") or 20
        # El temario cuenta con las horas que de verdad le dedica a cada
        # familia (ver `conocimiento.horas_para_dominar`), no entero por
        # nombrarlo: una cert de 10 h sobre tres familias no las domina.
        ap = aporte(c["cubre"], horas)
        despues = metricas(por_vacante, sumar_dominio(dominio, ap))
        x = menciones(textos, c) if n else 0
        p, lo, hi = wilson(x, n) if n else (0.0, 0.0, 1.0)
        d_alc = despues["p_alcanzables"] - base["p_alcanzables"]
        d_media = despues["media"] - base["media"]
        if base["medibles"]:
            puntos = 100 * d_alc + 50 * d_media + 100 * p
        else:
            # Sin vacantes que medir: cuantas familias nuevas ensena. Peor que
            # medir, mejor que nada, y el informe lo advierte.
            puntos = 10 * sum(min(ap.get(f, 0), 1 - dominio.get(f, 0.0)) for f in nuevas)
        salida.append({
            "clave": clave, "nombre": c["nombre"], "emisor": c["emisor"],
            "nivel": c["nivel"], "costo_usd": c.get("costo_usd"),
            "costo_nota": c.get("costo_nota", ""), "horas": horas,
            "alcance": alcance_economico(c, presupuesto),
            "menciones": x, "p_mencion": p, "lo": lo, "hi": hi,
            "nuevas": sorted(nuevas), "dominio": {f: round(ap[f], 2) for f in sorted(nuevas)},
            "d_alcanzables": d_alc, "d_media": d_media,
            "puntos": round(puntos, 2),
            "por_10h": round(10 * puntos / horas, 2),
            "ruta_gratis": c.get("ruta_gratis"), "comprobado": c.get("comprobado"),
            "requiere": c.get("requiere", []),
        })
    salida.sort(key=lambda s: (s["puntos"], s["por_10h"]), reverse=True)
    return salida


def _costo(s: dict) -> str:
    if s["costo_usd"] is None:
        return "?"
    return "0" if s["costo_usd"] == 0 else f"{s['costo_usd']:.0f} USD"


class UltragenteCertificaciones(Ultragente):
    clave = "certificaciones"
    nombre = "ULTRAGENTE de Certificaciones"
    pregunta = ("¿Que certificacion te da mas mercado, por hora de estudio y por "
                "dolar, con tu presupuesto?")
    especialidad = "valor de mercado de cada certificacion (por nombre y por temario) contra su costo"

    def ejecutar(self, vacantes: list[dict] | None = None, **_opciones):
        inf = self.informe()
        corpus = corpus_por_defecto(vacantes)
        tienes = familias_del_perfil()
        plan, propio = plan_carrera()
        presupuesto = float(plan.get("presupuesto_usd") or 0)
        filas = evaluar(corpus.vacantes, tienes, presupuesto, certs_que_ya_tienes())
        nombre_fam = {k: f["nombre"] for k, f in FAMILIAS.items()}
        inf.datos = {"certificaciones": filas, "presupuesto_usd": presupuesto,
                     "n": corpus.n, "segmento": corpus.segmento}

        posibles = [f for f in filas if f["alcance"] in ("gratis", "en tu presupuesto")]
        mejor = posibles[0] if posibles else None
        if mejor:
            if corpus.n:
                inf.titular = (
                    f"Con {presupuesto:.0f} USD de presupuesto, la que mas mercado te "
                    f"abre es {mejor['nombre']} ({_costo(mejor)}, ~{mejor['horas']} h): "
                    f"vacantes alcanzables +{pct(mejor['d_alcanzables'], 1)}.")
            else:
                inf.titular = (f"Con {presupuesto:.0f} USD, empieza por {mejor['nombre']} "
                               f"({_costo(mejor)}, ~{mejor['horas']} h).")
        else:
            inf.titular = "Ninguna certificacion del catalogo cabe en tu presupuesto."

        def tabla(lista):
            return [[s["nombre"], s["nivel"], _costo(s), s["horas"], s["alcance"],
                     f"{s['menciones']} ({pct(s['p_mencion'], 1)})",
                     f"+{pct(s['d_alcanzables'], 1)}",
                     ", ".join(f"{nombre_fam[f]} {pct(s['dominio'].get(f, 0))}"
                               for f in sorted(s["nuevas"], key=lambda f: -s["dominio"].get(f, 0))[:3])
                     or "nada nuevo",
                     s["por_10h"]] for s in lista]

        columnas = ["Certificacion", "Nivel", "Examen", "Horas", "Para ti",
                    "La piden por nombre", "Alcanzables", "Te ensena", "Valor/10h"]
        if posibles:
            inf.seccion("Las que puedes sacar con tu presupuesto",
                        "Ordenadas por el mercado que te abren. En 'Te ensena', el "
                        "dominio que te deja cada familia con las horas del temario.",
                        columnas,
                        tabla(posibles[:8]))
        otras = [f for f in filas if f not in posibles]
        if otras:
            inf.seccion(
                "Las que valen la pena cuando haya dinero",
                "Su material suele ser gratis: puedes estudiar ya y pagar el examen "
                "despues. Mira la columna 'ruta gratis' en el JSON del agente.",
                columnas, tabla(otras[:8]))

        por_nombre = sorted([f for f in filas if f["menciones"]],
                            key=lambda f: f["menciones"], reverse=True)
        if por_nombre:
            inf.seccion(
                "Las que el mercado pide POR NOMBRE",
                "Pasan el filtro de RR.HH. aunque nadie lea tu temario.",
                ["Certificacion", "Vacantes", "Probabilidad", "IC 95%"],
                [[f["nombre"], f["menciones"], pct(f["p_mencion"], 1),
                  f"{pct(f['lo'], 1)}–{pct(f['hi'], 1)}"] for f in por_nombre[:8]])

        for s in posibles[:3]:
            linea = f"{s['nombre']} ({_costo(s)}, ~{s['horas']} h)"
            if s["ruta_gratis"]:
                linea += f": empieza en {s['ruta_gratis']}"
            if s["requiere"]:
                linea += (" — antes: " + ", ".join(
                    CERTIFICACIONES[r]["nombre"] for r in s["requiere"]))
            inf.recomendaciones.append(linea)
        caras = [s for s in otras if s["ruta_gratis"]][:2]
        for s in caras:
            inf.recomendaciones.append(
                f"Estudia gratis el temario de {s['nombre']} ({s['ruta_gratis']}) y "
                f"deja el examen ({_costo(s)}) para cuando haya presupuesto.")

        if not propio:
            inf.advertencias.append(
                "No hay PLAN_CARRERA en perfil.py: se asumio presupuesto 0 USD. "
                "Anadelo si puedes invertir algo.")
        sin_comprobar = [s["nombre"] for s in filas[:10] if not s["comprobado"]]
        if sin_comprobar:
            inf.advertencias.append(
                "Precio aproximado, sin comprobar en la web oficial: "
                + "; ".join(sin_comprobar[:5]) + ". Confirmalo antes de pagar.")
        if not corpus.n:
            inf.advertencias.append(
                "Sin vacantes en la base: el orden es solo por familias nuevas "
                "que ensena cada una, no por demanda medida.")
        inf.metodo = (
            "Para cada certificacion de `conocimiento.CERTIFICACIONES`: menciones = "
            "vacantes que la nombran (palabra entera); 'Alcanzables' = cuanto sube "
            "el % de vacantes con cobertura >= 50% si anadieras a tu perfil las "
            "familias de su temario, cada una con el dominio que dan sus horas "
            "(horas repartidas entre lo que ensena; ~20 h llenan una familia "
            "amplia y ~10 h una acotada, ver `conocimiento.horas_para_dominar`). Puntos = 100*Δalcanzables + 50*Δcobertura "
            "media + 100*P(la piden por nombre). Valor/10h = puntos por cada 10 "
            "horas de estudio.")
        if aviso_tarjetas(corpus):
            inf.advertencias.append(aviso_tarjetas(corpus))
        return inf
