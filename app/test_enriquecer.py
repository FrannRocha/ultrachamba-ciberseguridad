"""
Prueba del enriquecimiento de fichas de Computrabajo (`enriquecer.py`).

Salio de un fallo medido el 9-dic-2026: el ciclo decia "120 leidas, 120
escritas" y las descripciones seguian siendo la tarjeta del listado (230
caracteres de media, contra ~950 de la ficha). Dos defectos a la vez:

  1. `enriquecer` leia ubicacion y contrato, pero nunca la descripcion.
  2. `almacen.guardar` hacia `descripcion=excluded.descripcion`, asi que la
     siguiente recoleccion habria vuelto a pisar la ficha con la tarjeta.

Se prueba contra una base temporal y una red falsa: no toca la base real ni
sale a internet.

Uso:
    python test_enriquecer.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import almacen  # noqa: E402
import enriquecer  # noqa: E402

FALLOS: list[str] = []
TOTAL = 0


def caso(nombre: str, ok: bool, detalle: str = "") -> None:
    global TOTAL
    TOTAL += 1
    print(f"  {'OK   ' if ok else 'FALLO'} {nombre}" + (f"  ({detalle})" if detalle and not ok else ""))
    if not ok:
        FALLOS.append(nombre)


LARGA = ("*Requisitos: 1. Conocimiento en monitoreo de alertas SIEM y SOC.<br/>"
         "2. Python basico para automatizar.<br/>Ofrecemos &quot;mentor&quot; "
         "y capacitacion. " + "Buscamos a alguien con ganas de aprender. " * 15)


def ficha(descripcion: str | None, envoltorio: str = "graph",
          ciudad: str = "Monterrey", estado: str = "Nuevo Le\\u00f3n") -> str:
    """HTML minimo con la forma que tiene una ficha real de Computrabajo."""
    posting = {"@type": "JobPosting", "title": "Becario SOC",
               "employmentType": "INTERN", "validThrough": "2099-01-01",
               "jobLocation": {"address": {"addressLocality": "@ESTADO@",
                                           "addressRegion": "@CIUDAD@"}}}
    if descripcion is not None:
        posting["description"] = descripcion
    if envoltorio == "graph":
        datos = {"@context": "https://schema.org",
                 "@graph": [{"@type": "Organization", "name": "X"},
                            {"@type": "WebPage"}, posting]}
    elif envoltorio == "lista":
        datos = [{"@type": "WebPage"}, posting]
    else:
        datos = posting
    js = json.dumps(datos).replace("@ESTADO@", estado).replace("@CIUDAD@", ciudad)
    return (f'<html><head><script type="application/ld+json">{js}</script>'
            f'</head><body>...</body></html>')


def probar_extraccion() -> None:
    print("\nDESCRIPCION DESDE EL JSON-LD")
    d = enriquecer.descripcion_de_ficha(ficha(LARGA))
    caso("@graph: encuentra el JobPosting entre Organization y WebPage", "SIEM" in d)
    caso("quita el HTML y decodifica entidades", "<br" not in d and '"mentor"' in d)
    caso("no corta en las comillas escapadas", "capacitacion" in d)
    caso("objeto suelto", "SIEM" in enriquecer.descripcion_de_ficha(ficha(LARGA, "suelto")))
    caso("lista de objetos", "SIEM" in enriquecer.descripcion_de_ficha(ficha(LARGA, "lista")))
    caso("sin JobPosting -> cadena vacia",
         enriquecer.descripcion_de_ficha('<script type="application/ld+json">'
                                         '{"@type":"WebPage"}</script>') == "")
    caso("JSON roto no revienta",
         enriquecer.descripcion_de_ficha('<script type="application/ld+json">{roto</script>') == "")
    caso("html vacio", enriquecer.descripcion_de_ficha("") == "")


def vacante(ident: str, descripcion: str, score: int = 50) -> dict:
    # La URL de "vacia" no lleva "-en-<ciudad>-<HEX>": si la llevara,
    # `_ciudad_de_url` sacaria la ubicacion de ella y la ficha ya no seria
    # "sin datos".
    cola = "" if ident == "vacia" else "-en-monterrey-ABCDEF0123456789"
    return {"id": ident, "titulo": "Becario SOC", "empresa": "Acme",
            "url": f"https://mx.computrabajo.com/ofertas-de-trabajo/oferta-{ident}-{cola}",
            "fuente": "computrabajo", "ubicacion": "Monterrey",
            "descripcion": descripcion, "score": score, "nivel": "practicas"}


def leer(ident: str) -> dict:
    with almacen.conexion() as con:
        return dict(con.execute("SELECT * FROM vacantes WHERE id=?", (ident,)).fetchone())


def probar_ciclo(tmp: Path) -> None:
    print("\nENRIQUECER + RECOLECCION SIGUIENTE (base temporal)")
    almacen.BD = tmp / "prueba.db"
    tarjeta = "Becario de ciberseguridad SOC nivel 1. Requisitos: egresado."

    corrida = almacen.abrir_corrida("prueba")
    almacen.guardar([vacante("buena", tarjeta, 90), vacante("vacia", tarjeta, 80),
                     vacante("corta", tarjeta * 3, 70)], corrida)

    paginas = {
        "buena": (200, ficha(LARGA)),
        # Ficha que no trae nada: ni direccion, ni tipo, ni descripcion.
        "vacia": (200, "<html><body>sin json-ld</body></html>"),
        # Ficha con descripcion mas corta que la que ya hay.
        "corta": (200, ficha("Corta.")),
    }

    def red_falsa(url, timeout=20, **kw):
        for k, v in paginas.items():
            if f"oferta-{k}-" in url:
                return v
        return 404, ""

    original = enriquecer.obtener_texto
    enriquecer.obtener_texto = red_falsa
    try:
        r = enriquecer.computrabajo(10)
    finally:
        enriquecer.obtener_texto = original

    b = leer("buena")
    caso("guarda la descripcion completa de la ficha",
         "SIEM" in (b["descripcion"] or "") and len(b["descripcion"]) > 300,
         f"len={len(b['descripcion'] or '')}")
    caso("sella descripcion_fecha", bool(b["descripcion_fecha"]))
    caso("sigue guardando la ubicacion de la ficha",
         b["ubicacion_ficha"] == "Monterrey, Nuevo León", b["ubicacion_ficha"])
    caso("cuenta las descripciones traidas", r.get("descripciones") == 2, str(r))

    c = leer("corta")
    caso("una ficha mas corta no borra la descripcion que habia",
         c["descripcion"] == tarjeta * 3, c["descripcion"][:40])
    caso("...pero se marca como mirada", bool(c["descripcion_fecha"]))

    v = leer("vacia")
    caso("ficha sin datos: cuenta el intento", v["detalle_intentos"] == 1, str(v["detalle_intentos"]))
    caso("ficha sin datos: no inventa descripcion_fecha", v["descripcion_fecha"] is None)

    # Lo que rompia todo: la recoleccion de manana trae la tarjeta otra vez.
    corrida2 = almacen.abrir_corrida("prueba 2")
    almacen.guardar([vacante("buena", tarjeta, 90)], corrida2)
    b2 = leer("buena")
    caso("la recoleccion siguiente NO pisa la ficha con la tarjeta",
         b2["descripcion"] == b["descripcion"], (b2["descripcion"] or "")[:40])

    # Y una descripcion entrante MAS LARGA si se acepta.
    mas_larga = LARGA + " Extra." * 50
    almacen.guardar([vacante("buena", mas_larga, 90)], corrida2)
    caso("una descripcion mas larga si sustituye a la de la ficha",
         leer("buena")["descripcion"] == mas_larga)

    # Sin ficha leida, la regla vieja sigue: lo entrante manda, aunque sea mas
    # corto (es como entra la version limpia de entidades).
    almacen.guardar([vacante("vacia", "Limpia.", 80)], corrida2)
    caso("sin ficha leida, lo entrante manda aunque sea mas corto",
         leer("vacia")["descripcion"] == "Limpia.")

    # Ya enriquecidas no se vuelven a pedir; la vacia, hasta 3 intentos.
    pedidas: list[str] = []

    def contar(url, timeout=20, **kw):
        pedidas.append(url)
        return red_falsa(url)

    enriquecer.obtener_texto = contar
    try:
        enriquecer.computrabajo(10)
        enriquecer.computrabajo(10)
        enriquecer.computrabajo(10)
    finally:
        enriquecer.obtener_texto = original
    caso("las ya leidas no se piden otra vez",
         not any("oferta-buena-" in u or "oferta-corta-" in u for u in pedidas))
    caso("la que no trae nada se deja de pedir al tercer intento",
         sum("oferta-vacia-" in u for u in pedidas) == 2 and leer("vacia")["detalle_intentos"] == 3,
         f"pedidas={sum('oferta-vacia-' in u for u in pedidas)} intentos={leer('vacia')['detalle_intentos']}")


def probar_linkedin(tmp: Path) -> None:
    print("\nLINKEDIN: SEGUNDA PASADA Y RELLENO DESDE LA BASE")
    import fuentes_linkedin as fl

    almacen.BD = tmp / "linkedin.db"
    corrida = almacen.abrir_corrida("prueba li")

    def li(ident, descripcion=""):
        v = vacante(ident, descripcion)
        v.update(fuente="linkedin", url=f"https://www.linkedin.com/jobs/view/{ident}",
                 extra={"id_linkedin": ident})
        return v

    larga = "Security analyst with SIEM and Python. " * 20
    almacen.guardar([li("li-ok"), li("li-429"), li("li-cerrada"), li("li-ya", larga)], corrida)

    # Una descripcion vacia (ficha caida por 429) no borra la que habia,
    # aunque esa no viniera de `enriquecer` (descripcion_fecha NULL).
    almacen.guardar([li("li-ya", "")], corrida)
    caso("una descripcion vacia nunca pisa a una existente",
         leer("li-ya")["descripcion"] == larga)

    def ficha_falsa(v):
        jid = v["extra"]["id_linkedin"]
        if jid == "li-429":
            v["verificacion"] = {"estado": "sin-verificar", "http": 0}
        elif jid == "li-cerrada":
            v["verificacion"] = {"estado": "cerrada", "http": 200,
                                 "detalle": "huella: 'no longer accepting'"}
            v["descripcion"] = "x"
        else:
            v["verificacion"] = {"estado": "viva", "http": 200}
            v["descripcion"] = larga
        return v

    original = fl.enriquecer
    fl.enriquecer = ficha_falsa
    try:
        r = enriquecer.linkedin(10, pausa=0)
    finally:
        fl.enriquecer = original

    caso("rellena la descripcion de la que entro vacia",
         leer("li-ok")["descripcion"] == larga.strip() and bool(leer("li-ok")["descripcion_fecha"]))
    caso("un 429 no cuenta como intento ni sella",
         leer("li-429")["descripcion_fecha"] is None and not leer("li-429")["detalle_intentos"])
    caso("la cerrada queda cerrada con su huella",
         leer("li-cerrada")["ver_estado"] == "cerrada"
         and "no longer" in (leer("li-cerrada")["ver_detalle"] or ""))
    caso("no pide las que ya tienen descripcion larga",
         r["leidas"] == 3, str(r))
    caso("cuenta las fallidas para reintentar", r.get("fallidas") == 1, str(r))

    # La segunda pasada del colector: solo reintenta las de HTTP 0.
    pedidas = []

    def ficha_contada(v):
        pedidas.append(v["id"])
        v["verificacion"] = {"estado": "viva", "http": 200}
        v["descripcion"] = larga
        return v

    lista = [{"id": "a", "verificacion": {"http": 200}},
             {"id": "b", "verificacion": {"http": 0}},
             {"id": "c", "verificacion": {"http": 0}}]
    fl.enriquecer = ficha_contada
    try:
        lista = fl.reintentar_fallidas(lista, pausa=0)
    finally:
        fl.enriquecer = original
    caso("la segunda pasada reintenta solo las fallidas", pedidas == ["b", "c"], str(pedidas))
    caso("...y las recupera", all(v["verificacion"]["http"] == 200 for v in lista))


def main() -> int:
    original = almacen.BD
    with tempfile.TemporaryDirectory() as d:
        try:
            probar_extraccion()
            probar_ciclo(Path(d))
            probar_linkedin(Path(d))
        finally:
            almacen.BD = original
    print("-" * 72)
    print(f"{TOTAL - len(FALLOS)}/{TOTAL} casos correctos")
    return 1 if FALLOS else 0


if __name__ == "__main__":
    raise SystemExit(main())
