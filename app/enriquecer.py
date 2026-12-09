"""
Enriquecimiento por HTTP directo: fuentes que no bloquean al robot.

Por que existe aparte. OCC responde 403 a Python e Indeed estrangula tras cien
peticiones, asi que sus fichas hay que leerlas desde una pestana del navegador
(`detalle_occ.js`, `detalle_indeed.js`). Computrabajo NO: responde 200 a una
peticion normal y trae JSON-LD. Eso lo hace la unica fuente que se puede
enriquecer sin que nadie abra Chrome, y por tanto la unica que encaja entera
dentro del ciclo diario automatico.

Que se arregla con esto. El colector de Computrabajo tenia el mismo defecto que
el de OCC, y peor: su patron de ubicacion solo buscaba toponimos de Nuevo Leon
y, al no encontrarlos, escribia "Nuevo Leon, Mexico" por defecto. Medido el
24-ago-2026: **221 de 230 vacantes (96%) decian Nuevo Leon**. El colector ya no
inventa, pero las que estan en la base necesitan que alguien vaya a mirar.

Tambien trae la DESCRIPCION completa (9-dic-2026). Antes solo leia ubicacion y
contrato, y la descripcion se quedaba en la de la tarjeta: 230 caracteres de
media frente a los ~950 de la ficha. Con la tarjeta no aparecen "SOC", "SIEM"
ni "Python", y todo lo que mide habilidades --los ULTRAGENTES, el encaje con
el perfil-- veia menos de lo que el anuncio pide.

Y LinkedIn (9-dic-2026): su colector ya baja la ficha, pero cuando el
limitador de LinkedIn salta a mitad de la corrida (429) la vacante entra sin
descripcion. Medido ese dia: 60 de 67. `linkedin()` rellena esas desde la base,
una por una y con pausa, con el mismo lector de fichas que usa el colector.

Uso:
    python enriquecer.py --computrabajo 60
    python enriquecer.py --linkedin 60
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import time

from almacen import conexion
from nucleo import limpiar_html, log, obtener_texto

# Computrabajo intercambia los campos respecto a schema.org: pone el ESTADO en
# `addressLocality` y la CIUDAD en `addressRegion`. Comprobado en cinco fichas
# de estados distintos, siempre igual. Se leen en ese orden invertido a
# proposito; corregirlo "hacia el estandar" produciria "Nuevo Leon, San Pedro".
_RX = {
    "estado": re.compile(r'"addressLocality"\s*:\s*"([^"]{0,60})"'),
    "ciudad": re.compile(r'"addressRegion"\s*:\s*"([^"]{0,60})"'),
    "tipo": re.compile(r'"employmentType"\s*:\s*"([^"]{0,30})"'),
    "caduca": re.compile(r'"validThrough"\s*:\s*"(\d{4}-\d{2}-\d{2})'),
}

# El JSON-LD llega con los acentos escapados ("Nuevo León").
def _texto(valor: str) -> str:
    try:
        return json.loads(f'"{valor}"')
    except Exception:
        return valor


_LD = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',
                 re.S | re.I)


def descripcion_de_ficha(html: str) -> str:
    """La `description` del JobPosting del JSON-LD, ya sin HTML.

    Se parsea el JSON en vez de buscarla con una expresion regular: la
    descripcion lleva comillas escapadas, `<br/>` y acentos en \\u, y una
    regex de "hasta la siguiente comilla" la corta en la primera comilla
    escapada. Computrabajo la mete dentro de un `@graph`, junto a la
    Organization y la WebPage; se aceptan tambien el objeto suelto y la lista.
    """
    for m in _LD.finditer(html or ""):
        try:
            datos = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(datos, dict):
            nodos = datos.get("@graph") or [datos]
        elif isinstance(datos, list):
            nodos = datos
        else:
            continue
        for n in nodos:
            if isinstance(n, dict) and n.get("@type") == "JobPosting":
                return limpiar_html(n.get("description") or "")
    return ""


CONTRATO = {"FULL_TIME": "Tiempo completo", "PART_TIME": "Medio tiempo",
            "INTERN": "Practicas", "TEMPORARY": "Temporal",
            "CONTRACTOR": "Honorarios"}


def _ciudad_de_url(url: str) -> str:
    """Respaldo cuando la ficha no trae direccion: la URL lleva el slug.

    Las de Computrabajo terminan en "...-en-cuautitlan-izcalli-B2A3224B...".
    No es tan bueno como el JSON-LD --no dice el estado-- pero es infinitamente
    mejor que dar por hecho que esta en Monterrey.
    """
    # El `.*` inicial es deliberado: obliga a quedarse con el ULTIMO "-en-".
    # Sin el, una vacante titulada "Especialista en seguridad de la
    # informacion" hacia que el respaldo devolviera "Seguridad De La
    # Informacion" como ciudad, porque casaba con el primer "-en-" del titulo.
    m = re.search(r".*-en-([a-z-]+?)-[0-9A-F]{8,}", url or "")
    if not m:
        return ""
    ciudad = m.group(1).replace("-", " ").title()
    # Y una ciudad no tiene seis palabras: si sale algo asi, es el titulo otra
    # vez y es mejor no saber que afirmar una tonteria.
    return ciudad if len(ciudad.split()) <= 4 else ""


def computrabajo(limite: int = 60) -> dict:
    """Lee las fichas de Computrabajo pendientes y guarda lo que dicen."""
    import verificador_chrome as vc

    with conexion() as con:
        filas = con.execute("""
            SELECT id, url FROM vacantes
            WHERE fuente = 'computrabajo'
              AND (ubicacion_ficha IS NULL OR descripcion_fecha IS NULL)
              AND COALESCE(detalle_intentos, 0) < 3
              AND (aplicada IS NULL OR aplicada = 0)
              AND (ver_estado IS NULL OR ver_estado != 'cerrada')
            ORDER BY score DESC
            LIMIT ?""", (limite,)).fetchall()

    hoy = dt.date.today()
    resultados, cerradas, sin_datos = {}, 0, 0

    for f in filas:
        codigo, html = obtener_texto(f["url"], timeout=20)
        clave = f["id"]

        # 404/410 del portal: eso SI cierra. Un 403 o un 429 significan
        # "no me dejan mirar" y no se tocan.
        if codigo in (404, 410):
            resultados[clave] = {"estado": "cerrada"}
            cerradas += 1
            continue
        if codigo != 200 or not html:
            continue

        caduca = _RX["caduca"].search(html)
        if caduca and dt.date.fromisoformat(caduca.group(1)) < hoy:
            resultados[clave] = {"estado": "cerrada"}
            cerradas += 1
            continue

        estado = _texto((_RX["estado"].search(html) or [None, ""])[1])
        ciudad = _texto((_RX["ciudad"].search(html) or [None, ""])[1])
        tipo = (_RX["tipo"].search(html) or [None, ""])[1]

        ubicacion = ", ".join(x for x in (ciudad, estado) if x) or _ciudad_de_url(f["url"])
        descripcion = descripcion_de_ficha(html)
        if not ubicacion and not tipo and not descripcion:
            resultados[clave] = {"estado": "sin-datos"}
            sin_datos += 1
            continue

        resultados[clave] = {
            "estado": "viva",
            "ubicacion": ubicacion,
            "contratacion": CONTRATO.get(tipo, ""),
            "descripcion": descripcion,
            "educacion": "", "horario": "", "espacio": "",
        }

    # `guardar_detalle` empareja por URL, asi que se le pasan las claves que
    # entiende: aqui son ids internos, no numeros de oferta.
    escritas = _guardar(resultados)
    descripciones = sum(1 for r in resultados.values() if r.get("descripcion"))
    log(f"  computrabajo: {len(filas)} leidas, {escritas} escritas, "
        f"{descripciones} con descripcion completa, "
        f"{cerradas} cerradas, {sin_datos} sin datos")
    return {"leidas": len(filas), "escritas": escritas, "cerradas": cerradas,
            "descripciones": descripciones}


# Medido el 9-dic-2026 sobre las mismas fichas: con 0.5 s entre peticiones
# respondieron 14 de 60; con 1.5 s, 34 de 46. El limitador va por ventanas
# cortas y una pausa mas larga las salta. 60 fichas son 90 s: cabe en el ciclo.
PAUSA_LINKEDIN = 1.5


def linkedin(limite: int = 60, pausa: float = PAUSA_LINKEDIN) -> dict:
    """Rellena la descripcion de las vacantes de LinkedIn que entraron sin ella.

    En serie y con pausa a proposito: el fallo que esto repara es justamente
    el limitador de LinkedIn ante rafagas. Un 429 o un fallo de red NO cuenta
    como intento (es "no me dejan mirar", no "la ficha no trae nada"): la
    vacante se vuelve a pedir en la tanda siguiente.
    """
    import fuentes_linkedin as fl

    with conexion() as con:
        filas = con.execute("""
            SELECT id, url, extra FROM vacantes
            WHERE fuente = 'linkedin'
              AND descripcion_fecha IS NULL
              AND length(COALESCE(descripcion, '')) < 300
              AND COALESCE(detalle_intentos, 0) < 3
              AND (aplicada IS NULL OR aplicada = 0)
              AND (ver_estado IS NULL OR ver_estado != 'cerrada')
            ORDER BY score DESC
            LIMIT ?""", (limite,)).fetchall()

    resultados, cerradas, fallidas = {}, 0, 0
    for i, f in enumerate(filas):
        try:
            extra = json.loads(f["extra"] or "{}")
        except ValueError:
            extra = {}
        if not extra.get("id_linkedin"):
            continue
        if i:
            time.sleep(pausa)
        v = fl.enriquecer({"id": f["id"], "url": f["url"], "extra": extra})
        ver = v.get("verificacion") or {}
        if ver.get("http") != 200:
            fallidas += 1
            continue
        if ver.get("estado") == "cerrada":
            resultados[f["id"]] = {"estado": "cerrada", "detalle": ver.get("detalle")}
            cerradas += 1
            continue
        desc = (v.get("descripcion") or "").strip()
        resultados[f["id"]] = ({"estado": "viva", "descripcion": desc} if desc
                               else {"estado": "sin-datos"})

    escritas = _guardar(resultados)
    descripciones = sum(1 for r in resultados.values() if r.get("descripcion"))
    log(f"  linkedin: {len(filas)} leidas, {descripciones} con descripcion, "
        f"{cerradas} cerradas, {fallidas} sin respuesta (se reintentan manana)")
    return {"leidas": len(filas), "escritas": escritas, "cerradas": cerradas,
            "descripciones": descripciones, "fallidas": fallidas}


def _guardar(resultados: dict[str, dict]) -> int:
    """Escribe por id interno. UPDATE de columnas concretas, nunca guardar()."""
    from nucleo import ahora_iso

    n = 0
    with conexion() as con:
        for ident, r in resultados.items():
            if r.get("estado") == "cerrada":
                con.execute(
                    "UPDATE vacantes SET ver_estado='cerrada', ver_metodo='ficha-http', "
                    "ver_detalle=?, ver_fecha=?, detalle_fecha=? WHERE id=?",
                    (r.get("detalle") or "la ficha dice que caduco o devolvio 404",
                     ahora_iso(), ahora_iso(), ident))
                n += 1
                continue
            if r.get("estado") == "sin-datos":
                # Ni ubicacion ni contrato ni descripcion: se cuenta el
                # intento y a los 3 deja de pedirse, como en
                # `verificador_chrome`. Sin esto, una ficha que nunca trae nada
                # y tiene score alto ocupa la tanda de cada dia para siempre.
                con.execute(
                    "UPDATE vacantes SET detalle_intentos = "
                    "COALESCE(detalle_intentos, 0) + 1 WHERE id=?", (ident,))
                continue
            # La descripcion solo se sustituye si la de la ficha es MAS LARGA:
            # una ficha que la trae vacia o recortada no borra lo que ya hay.
            # `descripcion_fecha` se sella siempre que la ficha se leyo, la
            # trajera o no: es "ya se miro", no "ya se tiene".
            desc = (r.get("descripcion") or "")[:8000]
            con.execute(
                "UPDATE vacantes SET "
                " ubicacion_ficha  = COALESCE(NULLIF(?,''), ubicacion_ficha),"
                " req_contratacion = COALESCE(NULLIF(?,''), req_contratacion),"
                " descripcion = CASE WHEN length(?) > length(COALESCE(descripcion,''))"
                "                    THEN ? ELSE descripcion END,"
                " descripcion_fecha = ?,"
                " detalle_fecha    = ? WHERE id=?",
                (r.get("ubicacion", ""), r.get("contratacion", ""), desc, desc,
                 ahora_iso(), ahora_iso(), ident))
            n += 1
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--computrabajo", type=int, default=None,
                    help="cuantas fichas de Computrabajo leer en esta tanda")
    ap.add_argument("--linkedin", type=int, default=None,
                    help="cuantas vacantes de LinkedIn sin descripcion rellenar")
    a = ap.parse_args()
    # Sin argumentos hace lo de siempre: una tanda de Computrabajo.
    if a.computrabajo is None and a.linkedin is None:
        a.computrabajo = 60
    if a.computrabajo:
        print(computrabajo(a.computrabajo))
    if a.linkedin:
        print(linkedin(a.linkedin))
