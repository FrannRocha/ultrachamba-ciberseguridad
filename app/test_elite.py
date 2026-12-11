"""
Casos del ULTRAGENTE del 10% y de su enlace con el Plan de Carrera. Se
ejecutan; no son documentacion.

Por que importan. Un agente que te dice "estas en el 10%" sin razon es peor
que no tener agente: te quedas quieto. Aqui se prueba la regla de prueba
(sin URL no cuenta, lo viejo caduca, un "Top 7%" vale 10%), que la rubrica
no se confunda con un percentil medido, que los anuncios se midan sin
contar beneficios ("apoyo en certificaciones") como requisitos, y que
Carrera y el agente del 10% se hablen con la MISMA regla.

Todo con datos SINTETICOS y una base temporal: no toca tu base ni sale a
internet.

    python app/test_elite.py
"""
from __future__ import annotations

import re
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import almacen                                                       # noqa: E402

# La base temporal ANTES de que nada la abra: el agente registra fotos.
almacen.BD = Path(tempfile.mkdtemp()) / "prueba_elite.db"

import cursos                                                        # noqa: E402
import perfil                                                        # noqa: E402
import ultra                                                         # noqa: E402
import ultragentes                                                   # noqa: E402
from datos_cursos import CATALOGO                                    # noqa: E402
from ultragentes import interprete                                   # noqa: E402
from ultragentes import practicas as pr                              # noqa: E402
from ultragentes.base import Informe                                 # noqa: E402
from ultragentes.carrera import (UltragenteCarrera, _horas_de,       # noqa: E402
                                 _solo_certifica, candidatos)
from ultragentes.conocimiento import (FUENTES_10, NO_SON_CERTIFICACION,  # noqa: E402
                                      PICO_POR_ROL, PRACTICAS_10, ROLES)
from ultragentes.elite import (UltragenteElite, como_vas, con_el_nivel,  # noqa: E402
                               fotos, lo_que_piden)
from ultragentes.perfil_ultra import _es_ejemplo                     # noqa: E402

# La identidad de la PLANTILLA, no la tuya. El agente del 10% y Carrera no
# leen solo las `pruebas=` que se les pasan: suman las certificaciones
# obtenidas de perfil.py, miden el rol con sus COMPETENCIAS, leen el ingles de
# CANDIDATO y, sin `pruebas=`, tambien PRACTICAS. Estos casos se escribieron
# contra la plantilla, que es con la que corre GitHub. Con un perfil relleno de
# verdad, tus certificaciones contaban como pruebas y tus competencias cubrian
# el rol: cuatro casos fallaban en tu ordenador y `python app/pruebas.py` decia
# que algo estaba roto sin estarlo. Cada guion corre en su propio proceso
# (`pruebas.correr`), asi que esto no toca tu perfil fuera de aqui.
perfil.COMPETENCIAS = {
    "ciberseguridad": ("medio", ""), "iso 27001": ("basico", ""),
    "grc": ("basico", ""), "powershell": ("basico", ""),
    "python": ("basico", ""), "ingles": ("medio", ""),
    "sql": ("ninguno", ""), "sap": ("ninguno", ""),
}
perfil.CERTIFICACIONES = {"obtenidas": [], "pendientes": []}
perfil.PRACTICAS = []
perfil.CANDIDATO["ingles"] = "B2 / intermedio"

fallos: list[str] = []
hechos = 0


def caso(descripcion: str, obtenido, esperado) -> None:
    global hechos
    hechos += 1
    if obtenido != esperado:
        fallos.append(f"{descripcion}\n      esperado: {esperado!r}\n      obtenido: {obtenido!r}")


HOY = date(2026, 12, 9)


def hace(dias: int) -> str:
    return (HOY - timedelta(days=dias)).isoformat()


RELLENO = " Buscamos una persona responsable para sumarse al equipo." * 6


def vacante(titulo: str, descripcion: str = "", nivel: str = "junior", **extra) -> dict:
    return {"titulo": titulo, "descripcion": descripcion + RELLENO,
            "primera_vez": hace(5), "nivel": nivel, "area": "ciberseguridad",
            "elegible_mx": 1, "ubicacion": "Monterrey, Mexico", "empresa": "Empresa",
            **extra}


# ---------------------------------------------------------------------------
# EL CONOCIMIENTO: fuentes y criterio, sin huecos
# ---------------------------------------------------------------------------
caso("toda fuente lleva URL y fecha de comprobacion",
     all(f["url"].startswith("https://") and f["comprobado"] for f in FUENTES_10.values()),
     True)
caso("toda practica cita fuentes que existen",
     all(f in FUENTES_10 for p in PRACTICAS_10.values() for f in p["fuentes"]), True)
caso("toda practica declarable tiene tipos, minimo y ventana",
     all(p["tipos"] and p["minimo_10"] >= 1 and p["ventana_10"] > 0
         for k, p in PRACTICAS_10.items() if k != "foco"), True)
caso("los tipos valen 10, 1 o lo que diga la plataforma",
     all(v in ("10", "1", None) for p in PRACTICAS_10.values() for v in p["tipos"].values()),
     True)
caso("todo rol tiene sus practicas de pico, y existen",
     (set(PICO_POR_ROL) == set(ROLES)
      and all(p in PRACTICAS_10 for v in PICO_POR_ROL.values() for p in v)), True)
caso("CONTROL: 'splunk' es una herramienta, no una certificacion pedida",
     NO_SON_CERTIFICACION & set(PRACTICAS_10["certificar"]["senales"]), set())
caso("CONTROL: 'cve' a secas no cuenta como pedir hallazgos (es gestion de vulns)",
     "cve" in PRACTICAS_10["hallazgos"]["senales"], False)
caso("la meta 'promedio' no reserva nada", pr.RESERVA_HABITOS["promedio"], 0.0)

# ---------------------------------------------------------------------------
# LA REGLA DE PRUEBA
# ---------------------------------------------------------------------------
pruebas = pr.leer_pruebas([
    ("escribir", "writeup", hace(10), "https://blog.mio.mx/1", ""),
    ("escribir", "writeup", hace(10), "", "sin url"),
    ("escribir", "poema", hace(10), "https://blog.mio.mx/2", ""),
    ("cocinar", "receta", hace(10), "https://x.mx", ""),
    ("escribir", "writeup", (HOY + timedelta(days=3)).isoformat(), "https://blog.mio.mx/3", ""),
    ("escribir", "writeup", "ayer", "https://blog.mio.mx/4", ""),
    {"practica": "construir", "tipo": "proyecto", "fecha": hace(3),
     "url": "https://github.com/yo/mini-soc"},
    ("foco", "x", hace(1), "https://x.mx", ""),
], HOY)
caso("una prueba con URL y fecha vale su escalon", pruebas[0].escalon, "10%")
caso("CONTROL: sin URL no cuenta (dicho, sin prueba)",
     "sin URL" in pruebas[1].problema, True)
caso("un tipo que no existe se dice cual valen", "valen:" in pruebas[2].problema, True)
caso("una practica que no existe no cuenta", bool(pruebas[3].problema), True)
caso("CONTROL: una fecha en el futuro no cuenta", pruebas[4].problema, "fecha en el futuro")
caso("una fecha sin formato no cuenta", pruebas[5].problema, "sin fecha AAAA-MM-DD")
caso("tambien vale escrita como dict", (pruebas[6].escalon, pruebas[6].problema), ("10%", ""))
caso("CONTROL: la profundidad en el rol no se declara, se calcula",
     bool(pruebas[7].problema), True)

caso("'Top 7%' de una plataforma vale 10%", pr.escalon_de_percentil("Top 7% TryHackMe"), "10%")
caso("'top 10%' es la frontera y entra", pr.escalon_de_percentil("top 10%"), "10%")
caso("'Top 0,8%' vale 1%", pr.escalon_de_percentil("Top 0,8% en THM"), "1%")
caso("'Top 30%' no llega al 10%", pr.escalon_de_percentil("Top 30%"), "90%")
caso("sin 'Top N%' no hay percentil", pr.escalon_de_percentil("muy arriba"), None)
p_sin = pr.leer_pruebas([("practicar", "percentil", hace(5), "https://tryhackme.com/p/yo",
                          "voy muy bien")], HOY)[0]
caso("un percentil sin 'Top N%' en la nota no cuenta", bool(p_sin.problema), True)

caso("fila de muestra de la plantilla: no cuenta",
     _es_ejemplo(("escribir", "writeup", "2026-01-01", "https://example.com/x",
                  "EJEMPLO — borra")), True)
caso("CONTROL: 'un ejemplo de deteccion' en una nota real SI cuenta",
     _es_ejemplo(("escribir", "writeup", "2026-01-01", "https://blog.mio.mx/x",
                  "un ejemplo de deteccion con Sigma")), False)

# ---------------------------------------------------------------------------
# EL ESCALON: regularidad, caducidad y el pico
# ---------------------------------------------------------------------------
TIENES = {"grc", "scripting"}


def escalon(filas, practica, tienes=TIENES, rol="soc"):
    return pr.evaluar(pr.leer_pruebas(filas, HOY), rol, tienes, HOY)[practica]["escalon"]


tres = [("escribir", "writeup", hace(30 * i), f"https://blog.mio.mx/{i}", "")
        for i in range(1, 4)]
cuatro = tres + [("escribir", "articulo", hace(200), "https://blog.mio.mx/4", "")]
caso("3 writeups en un ano: aun no es regularidad del 10% (pide 4)",
     escalon(tres, "escribir"), "90%")
caso("4 en un ano: 10%", escalon(cuatro, "escribir"), "10%")
caso("4 y uno citado por otros: 1%",
     escalon(cuatro + [("escribir", "citado", hace(40), "https://news.x/yo", "")],
             "escribir"), "1%")
caso("un citado suelto, sin regularidad: 10%, no 1%",
     escalon([("escribir", "citado", hace(40), "https://news.x/yo", "")], "escribir"), "10%")
ev_viejo = pr.evaluar(pr.leer_pruebas(
    [("practicar", "perfil", hace(200), "https://tryhackme.com/p/yo", "")], HOY),
    "soc", TIENES, HOY)
caso("CONTROL: un perfil de labs sin actividad en 120 dias ya no es el 10%",
     ev_viejo["practicar"]["escalon"], "90%")
caso("...y se lista como caducada, no desaparece", len(ev_viejo["practicar"]["caducadas"]), 1)
caso("un 1% de hace mas de dos anos ya no vale",
     escalon([("hallazgos", "cve", hace(800), "https://cve.org/x", "")], "hallazgos"), "90%")

certs = pr.pruebas_de_certificaciones(
    ["Fortinet Certified Fundamentals (FCF)", "OSCP (OffSec)", "Cisco CCNA"])
caso("una certificacion de entrada vale 10%", certs[0].escalon, "10%")
caso("OSCP vale 1%", certs[1].escalon, "1%")
caso("una de nivel medio del catalogo (CCNA) vale 1%", certs[2].escalon, "1%")
caso("las certificaciones de perfil.py no caducan (sin fecha)",
     pr.evaluar(certs[:1], "soc", TIENES, HOY)["certificar"]["escalon"], "10%")

soc = ROLES["soc"]
caso("foco: 4 de 5 del nucleo SOC = 80% = escalon 10%",
     pr._foco("soc", set(soc["nucleo"][:4]))["escalon"], "10%")
caso("foco: 3 de 5 no llega", pr._foco("soc", set(soc["nucleo"][:3]))["escalon"], "90%")
caso("foco: nucleo entero y medio complemento = 1%",
     pr._foco("soc", set(soc["nucleo"]) | set(soc["complemento"][:2]))["escalon"], "1%")
# Desde el 11-dic-2026 foco SUMA el dominio: antes una familia contaba entera
# desde el 50%, y "basico" (0,5) en todo el nucleo daba el 1%.
caso("foco suma el dominio: 0,6 en todo el nucleo es 60%, no llega",
     pr._foco("soc", {f: 0.6 for f in soc["nucleo"]})["escalon"], "90%")
caso("foco: 'basico' en todo el nucleo no es profundidad (era 1%)",
     pr._foco("soc", {f: 0.5 for f in soc["nucleo"]})["escalon"], "90%")
_tres_y_dos = {**{f: 1.0 for f in soc["nucleo"][:3]}, **{f: 0.5 for f in soc["nucleo"][3:]}}
caso("foco: tres enteras y dos en 'basico' = 80% = escalon 10%",
     pr._foco("soc", _tres_y_dos)["escalon"], "10%")
caso("foco: lo que tienes a medias sale aparte", pr._foco("soc", _tres_y_dos)["a_medias"],
     soc["nucleo"][3:])

# Una persona en el 10% de SOC: pruebas en las seis practicas del rol.
DIEZ_SOC = cuatro + [
    ("practicar", "perfil", hace(20), "https://tryhackme.com/p/yo", ""),
    ("construir", "proyecto", hace(60), "https://github.com/yo/mini-soc", ""),
    ("certificar", "cert-entrada", hace(90), "https://creds.x/yo", ""),
    ("ingles", "b2", hace(100), "https://efset.org/cert/yo", ""),
]
TIENES_SOC = set(soc["nucleo"])
ev10 = pr.evaluar(pr.leer_pruebas(DIEZ_SOC, HOY), "soc", TIENES_SOC, HOY)
r10 = pr.resumen(ev10, "soc")
caso("las practicas que definen SOC: sus tres de pico y las comunes",
     r10["practicas_rol"], ["practicar", "construir", "escribir", "certificar", "ingles", "foco"])
caso("todas en 10%: estas en el 10% de la rubrica", r10["estas_en"], "10%")
ev_com = pr.evaluar(pr.leer_pruebas(DIEZ_SOC + [
    ("comunidad", "charla", hace(10), "https://bsides.x/yo", ""),
    ("comunidad", "participacion", hace(50), "https://meetup.x/yo", "")], HOY),
    "soc", TIENES_SOC, HOY)
caso("CONTROL: un 1% fuera de los picos del rol (charla en SOC) no te hace 1% de SOC",
     pr.resumen(ev_com, "soc")["estas_en"], "10%")
ev1 = pr.evaluar(pr.leer_pruebas(DIEZ_SOC + [
    ("practicar", "percentil", hace(5), "https://tryhackme.com/p/yo", "Top 1% TryHackMe")],
    HOY), "soc", TIENES_SOC, HOY)
caso("con pico de 1% en una practica de SOC: estas en el 1%",
     pr.resumen(ev1, "soc")["estas_en"], "1%")
r_falta = pr.resumen(pr.evaluar(pr.leer_pruebas(DIEZ_SOC[:-1], HOY), "soc", TIENES_SOC, HOY),
                     "soc")
caso("sin el ingles demostrado, no: y dice que falta",
     (r_falta["estas_en"], r_falta["faltan"]), ("90%", ["ingles"]))

ev0 = pr.evaluar([], "soc", set(), HOY)
caso("sin pruebas, el pico es la primera practica del rol", pr.elegir_pico(ev0, "soc"),
     "practicar")
caso("el pico va donde ya hay avance (2 de 4 writeups)",
     pr.elegir_pico(pr.evaluar(pr.leer_pruebas(tres[:2], HOY), "soc", set(), HOY), "soc"),
     "escribir")

# ---------------------------------------------------------------------------
# LOS HABITOS QUE EL PLAN RESERVA
# ---------------------------------------------------------------------------
caso("meta 'promedio': ningun habito, ninguna hora",
     pr.habitos(ev0, "soc", "promedio", 8), ([], 0.0))
h10, u10 = pr.habitos(ev0, "soc", "10%", 8)
caso("meta 10% con 8 h: un cuarto (2 h) para practicar, lo primero de SOC",
     ([h["practica"] for h in h10], u10), (["practicar"], 2.0))
h1, u1 = pr.habitos(ev0, "soc", "1%", 8)
caso("meta 1% con 8 h: cabe mas, y nunca pasa de dos quintos",
     (len(h1) > len(h10), u1 <= 0.4 * 8 + 1e-9), (True, True))
caso("CONTROL: certificar y la profundidad del rol no son habitos (son el plan)",
     any(h["practica"] in ("certificar", "foco")
         for m in ("10%", "1%") for h in pr.habitos(ev0, "soc", m, 40)[0]), False)
caso("lo que ya esta en 10% no se vuelve a reservar con meta 10%",
     any(h["practica"] == "escribir" for h in pr.habitos(ev10, "soc", "10%", 40)[0]), False)
hp, _ = pr.habitos(ev10, "soc", "1%", 40)
caso("meta 1%: el pico va primero y apunta al 1%",
     (hp[0]["es_pico"], hp[0]["hacia"]) if hp else None, (True, "1%"))
caso("una meta que no existe se trata como el 10%",
     pr.habitos(ev0, "soc", "top", 8), pr.habitos(ev0, "soc", "10%", 8))

# ---------------------------------------------------------------------------
# DONDE PRACTICAR SIN PAGAR: el catalogo de cursos conectado a los habitos
# ---------------------------------------------------------------------------
# Un habito sin lugar donde hacerlo es un buen proposito. Cada practica del 10%
# apunta a recursos REALES del catalogo (comprobados con su fecha), primero los
# de tu rol, y nunca a una beca: no es gratis hasta que te la aprueban.
cat = {c["nombre"]: c for c in CATALOGO}
etiquetados = [c for c in CATALOGO if c.get("practicas")]
caso("el catalogo trae recursos etiquetados por practica (al menos 10)",
     len(etiquetados) >= 10, True)
caso("CONTROL: toda etiqueta 'practicas' es una practica del 10% que existe",
     sorted({p for c in etiquetados for p in c["practicas"]} - set(PRACTICAS_10)), [])
caso("CONTROL: todo 'roles' del catalogo es un rol que existe",
     sorted({r for c in CATALOGO for r in (c.get("roles") or ())} - set(ROLES)), [])
caso("CONTROL: lo que solo certifica lleva su practica (si no, no saldria en ningun lado)",
     [c["nombre"] for c in CATALOGO if c.get("solo_certifica") and not c.get("practicas")], [])

r_soc = pr.recursos("practicar", "soc")
caso("practicar en SOC: tres sitios, y los de SOC antes que los generales",
     [bool(cat[r["nombre"]].get("roles")) for r in r_soc], [True, True, True])
caso("...entre ellos LetsDefend, el que ya nombra el primer paso",
     any(r["nombre"].startswith("LetsDefend") for r in r_soc), True)
caso("...lo de entrada antes que lo de nivel medio",
     [r["nivel"] for r in r_soc], sorted((r["nivel"] for r in r_soc), key=pr._NIVELES.index))
caso("...y cada uno con su URL y la fecha en que se comprobo",
     all(r["url"].startswith("https://") and r["comprobado"] for r in r_soc), True)
r_pen = pr.recursos("practicar", "pentest", limite=20)
caso("CONTROL: a quien va a pentest no le salen los labs de otro rol (SOC)",
     [r["nombre"] for r in r_pen
      if cat[r["nombre"]].get("roles") and "pentest" not in cat[r["nombre"]]["roles"]], [])
caso("...y si la Web Security Academy de PortSwigger",
     any(r["nombre"].startswith("Web Security Academy") for r in r_pen), True)
caso("sin rol, solo lo general",
     any(cat[r["nombre"]].get("roles") for r in pr.recursos("practicar", None, limite=20)),
     False)
ing = pr.recursos("ingles", "soc")
caso("para demostrar el ingles: el EF SET, gratis",
     [(r["nombre"].split(" — ")[0], r["coste"]) for r in ing], [("EF SET", "gratis")])
caso("una practica sin recursos en el catalogo devuelve lista vacia, no inventa",
     pr.recursos("escribir", "soc"), [])
pago = [r for r in pr.recursos("practicar", "grc", limite=20) if r["gratis"] != "total"]
caso("lo que cobra el certificado dice que practicar es gratis",
     bool(pago) and all(r["coste"].startswith("practicar es gratis; ") for r in pago), True)

beca = {"nombre": "Beca de laboratorios (prueba)", "institucion": "X", "url": "https://x.mx",
        "gratis": "beca", "practicas": ["practicar"], "nivel": "entry"}
CATALOGO.append(beca)
try:
    caso("CONTROL: una beca no sale como 'sin pagar' (no es gratis hasta que te la aprueban)",
         any(r["nombre"] == beca["nombre"] for r in pr.recursos("practicar", None, limite=50)),
         False)
finally:
    CATALOGO.remove(beca)

# Lo que descartaste en Formacion no vuelve por la puerta de atras.
letsdefend = next(c for c in CATALOGO if c["nombre"].startswith("LetsDefend"))
with almacen.conexion() as bd:
    bd.execute("INSERT INTO cursos (id, nombre, institucion, descartado_motivo) VALUES (?,?,?,?)",
               (cursos.identificador(letsdefend["nombre"], letsdefend.get("institucion", "")),
                letsdefend["nombre"], letsdefend.get("institucion"), "no me sirve"))
try:
    sin_ld = pr.recursos("practicar", "soc")
    caso("CONTROL: lo que descartaste en Formacion no vuelve como recurso",
         any(r["nombre"] == letsdefend["nombre"] for r in sin_ld), False)
    caso("...y su lugar lo ocupa el siguiente", len(sin_ld), 3)
finally:
    with almacen.conexion() as bd:
        bd.execute("DELETE FROM cursos")
caso("CONTROL: lo que no esta en la base no cuenta como descartado",
     any(r["nombre"] == letsdefend["nombre"] for r in pr.recursos("practicar", "soc")), True)

caso("donde_texto: sin recursos, un guion (no una celda vacia)", pr.donde_texto([]), "-")
caso("donde_texto: nombre corto, si es gratis y su nivel",
     pr.donde_texto(ing), "EF SET (gratis, entry)")
caso("cada habito lleva donde practicarlo", all("recursos" in h for h in h10), True)
caso("...y el de practicar en SOC empieza por un sitio de SOC",
     bool(h10[0]["recursos"])
     and "soc" in (cat[h10[0]["recursos"][0]["nombre"]].get("roles") or ()), True)

# El EF SET certifica, no ensena: al plan de estudio no entra como curso.
ef = next(c for c in CATALOGO if c["nombre"].startswith("EF SET"))
caso("el EF SET dura una hora, no las 20 que se suponen sin dato", _horas_de(ef["duracion"]),
     1.0)
caso("CONTROL: el EF SET no entra al plan de estudio como curso de ingles",
     [c["nombre"] for c in candidatos(set(), 0)[0] if "EF SET" in c["nombre"]], [])
caso("...ni desde su fila de la base, que no guarda la marca",
     _solo_certifica({"nombre": ef["nombre"]}), True)
caso("CONTROL: un curso normal no se toma por examen",
     _solo_certifica({"nombre": letsdefend["nombre"]}), False)

# ---------------------------------------------------------------------------
# LO QUE PIDEN LOS ANUNCIOS (medido)
# ---------------------------------------------------------------------------
entrada = ([vacante("Analista SOC Jr", "hands-on con SIEM") for _ in range(3)]
           + [vacante("Analista SOC Jr", "monitoreo de alertas") for _ in range(17)])
arriba = ([vacante("SOC Analyst II", "hands-on experience with Splunk", nivel="medio")
           for _ in range(14)]
          + [vacante("SOC Analyst II", "alert triage", nivel="medio") for _ in range(6)])
ruido = [vacante("Consultor", "Ofrecemos apoyo en cursos y certificaciones"),
         vacante("Analista", "Experiencia con Splunk y gestion de CVE/CVSS"),
         vacante("AI Trainer", "join our diverse community in 100+ countries")]
m = lo_que_piden(entrada, entrada + arriba)
caso("'hands-on' en 3 de 20 de entrada", (m["practicar"]["x"], m["practicar"]["n"]), (3, 20))
caso("...y en 14 de 20 de arriba: sube con el nivel (z >= 1,96)",
     con_el_nivel(m["practicar"]["z"]), "sube")
caso("CONTROL: con menos de 20 por lado no se habla de 'sube'",
     lo_que_piden(entrada[:5], entrada[:5] + arriba[:5])["practicar"]["z"], None)
mr = lo_que_piden(ruido, ruido)
caso("CONTROL: 'apoyo en certificaciones' es un beneficio, no un requisito",
     mr["certificar"]["x"], 0)
caso("CONTROL: 'CVE/CVSS' no es pedir hallazgos", mr["hallazgos"]["x"], 0)
caso("CONTROL: 'our diverse community' no es pedir comunidad", mr["comunidad"]["x"], 0)
caso("una tarjeta sin descripcion no cuenta para lo que piden arriba",
     lo_que_piden([], [{"titulo": "SOC", "descripcion": "hands-on", "nivel": "medio"}])
     ["practicar"]["na"], 0)

# ---------------------------------------------------------------------------
# COMO VAS: la foto de hoy contra la primera y contra el ritmo del plan
# ---------------------------------------------------------------------------
base_foto = {"fecha": hace(61), "rol": "soc", "en_10_rol": 1, "total_rol": 6, "en_1": 0,
             "nucleo_rol": 0.10, "plan_nucleo": 0.60, "plan_meses": 5.0}
hoy_foto = {"fecha": HOY.isoformat(), "rol": "soc", "en_10_rol": 3, "total_rol": 6,
            "en_1": 0, "nucleo_rol": 0.30}
a = como_vas([base_foto], hoy_foto, HOY)
caso("con historia: desde la primera foto, +2 practicas en 10%",
     (a["hay_historia"], a["d_en_10"], a["dias"]), (True, 2, 61))
caso("ritmo: +20 puntos en 2 meses donde el plan prometia +10/mes = ~100%",
     round(a["ritmo_plan"], 1), 1.0)
caso("proyeccion: faltan 3 a +1 por mes = ~3 meses", round(a["meses_al_10"]), 3)
caso("sin fotos previas no se inventa historia", como_vas([], hoy_foto, HOY),
     {"hay_historia": False})
caso("CONTROL: con menos de dos semanas, el ritmo es ruido",
     como_vas([{**base_foto, "fecha": hace(5)}], hoy_foto, HOY)["ritmo_plan"], None)
caso("CONTROL: si cambiaste de rol, no se compara el ritmo",
     como_vas([{**base_foto, "rol": "grc"}], hoy_foto, HOY)["ritmo_plan"], None)

# ---------------------------------------------------------------------------
# DE PUNTA A PUNTA: el agente, Carrera, la foto y la terminal
# ---------------------------------------------------------------------------
plan_original = dict(perfil.PLAN_CARRERA)
try:
    # El plan entero, no solo lo que cambia: tu presupuesto o tu horizonte
    # tambien moverian el plan de Carrera.
    perfil.PLAN_CARRERA.update({"presupuesto_usd": 0, "meses": 12, "rol_objetivo": "soc",
                                "horas_semana": 8, "meta": "10%"})
    vacs = entrada + arriba
    car10 = UltragenteCarrera().ejecutar(vacantes=vacs, pruebas=[])
    caso("Carrera con meta 10%: 2 de 8 h a habitos, 6 al estudio",
         (car10.datos["horas_habitos"], car10.datos["horas_estudio"]), (2.0, 6.0))
    caso("Carrera lo dice en su informe", "Hacia el 10% de arriba" in car10.a_markdown(), True)
    perfil.PLAN_CARRERA["meta"] = "promedio"
    car_p = UltragenteCarrera().ejecutar(vacantes=vacs, pruebas=[])
    caso("Carrera con meta 'promedio': todas las horas al estudio, como antes",
         (car_p.datos["horas_habitos"], car_p.datos["horas_estudio"]), (0.0, 8.0))
    caso("CONTROL: con mas horas de estudio el plan no termina despues",
         car_p.datos["meses_plan"] <= car10.datos["meses_plan"] + 1e-9, True)
    perfil.PLAN_CARRERA["meta"] = "top"
    caso("una meta invalida se avisa en vez de callarse",
         any("no es valida" in x for x in
             UltragenteCarrera().ejecutar(vacantes=vacs, pruebas=[]).advertencias), True)
    perfil.PLAN_CARRERA["meta"] = "10%"

    sin = UltragenteElite().ejecutar(vacantes=vacs, pruebas=[], hoy=HOY)
    caso("sin pruebas, el titular lo dice y no te hunde: 'sin pruebas registradas'",
         sin.titular.startswith("Sin pruebas registradas todavia"), True)
    caso("el agente y Carrera usan el mismo rol", sin.datos["rol"], "soc")
    caso("y reservan los mismos habitos",
         [h["practica"] for h in sin.datos["habitos"]],
         [h["practica"] for h in car10.datos["habitos"]])
    rec_sin = " ".join(sin.recomendaciones)
    caso("el agente del 10% dice donde empezar sin pagar, con su URL",
         bool(re.search(r"Donde, sin pagar: .+? \(https://\S+?\)", rec_sin)), True)
    caso("...y Carrera, lo mismo en su recomendacion del habito",
         any(re.search(r"Donde, sin pagar: .+? \(https://\S+?\)", r)
             for r in car10.recomendaciones), True)
    caso("las dos tablas de habitos tienen la columna de donde, sin pagar",
         ("| Donde, sin pagar |" in sin.a_markdown(),
          "| Donde, sin pagar |" in car10.a_markdown()), (True, True))
    caso("sin el ingles demostrado, propone el EF SET (una hora, gratis)",
         "EF SET (https://www.efset.org/" in rec_sin, True)

    con = UltragenteElite().ejecutar(vacantes=vacs, pruebas=DIEZ_SOC, hoy=HOY)
    md = con.a_markdown()
    caso("con pruebas, cuenta las practicas del rol en 10%",
         "nivel 10% en 5 de las 6" in con.titular, True)
    caso("lo que falta es la profundidad en el rol (el plan de estudio)",
         con.datos["resumen"]["faltan"], ["foco"])
    caso("PRIVACIDAD: el informe (lo que puede ir a Claude) no lleva tus URL",
         re.search(r"https?://(blog\.mio|github\.com/yo|tryhackme\.com/p/yo)", md), None)
    caso("dice que es una rubrica y no un percentil medido",
         any("RUBRICA" in x for x in con.advertencias), True)
    caso("las fuentes salen con su URL y su fecha", "comprobado 2026-12-09" in md, True)
    caso("CONTROL: con el ingles ya demostrado no vuelve a proponer el EF SET",
         any("EF SET" in r for r in con.recomendaciones), False)

    # La trayectoria: dos fotos, un mes de distancia.
    UltragenteElite().ejecutar(vacantes=vacs, pruebas=DIEZ_SOC[:2],
                               hoy=HOY - timedelta(days=30), registrar=True)
    caso("registrar guarda la foto del dia", [f["fecha"] for f in fotos()],
         [(HOY - timedelta(days=30)).isoformat()])
    UltragenteElite().ejecutar(vacantes=vacs, pruebas=DIEZ_SOC[:2],
                               hoy=HOY - timedelta(days=30), registrar=True)
    caso("CONTROL: registrar dos veces el mismo dia no duplica", len(fotos()), 1)
    ahora = UltragenteElite().ejecutar(vacantes=vacs, pruebas=DIEZ_SOC, hoy=HOY)
    caso("con historia, 'como vas' compara contra la primera foto",
         (ahora.datos["como_vas"]["hay_historia"], ahora.datos["como_vas"]["d_en_10"]),
         (True, 5))
    caso("CONTROL: correr el agente sin --registrar no escribe nada", len(fotos()), 1)
    caso("la terminal se niega a --registrar con otro agente",
         ultra.main(["mercado", "--registrar"]), 2)
finally:
    perfil.PLAN_CARRERA.clear()
    perfil.PLAN_CARRERA.update(plan_original)

# ---------------------------------------------------------------------------
# QUE NADIE SE QUEDE FUERA: el interprete y la skill
# ---------------------------------------------------------------------------
caso("Claude puede citar a TODOS los agentes (si se anade uno, aqui falla)",
     set(interprete.AGENTES), set(ultragentes.REGISTRO))
for nombre, datos in (("sin vacantes", []), ("con vacantes", entrada + arriba)):
    try:
        inf = ultragentes.ejecutar("elite", vacantes=datos, hoy=HOY)
        ok = isinstance(inf, Informe) and bool(inf.titular) and bool(inf.metodo)
    except Exception as e:   # noqa: BLE001
        ok = f"{type(e).__name__}: {e}"
    caso(f"elite {nombre}: informe completo", ok, True)

skill = Path(__file__).resolve().parent.parent / ".claude" / "skills" / "ver-como-vas" / "SKILL.md"
texto = skill.read_text(encoding="utf-8") if skill.exists() else ""
cabecera = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
caso("la skill 'ver cómo vas' existe con su cabecera", bool(cabecera), True)
caso("...se llama ver-como-vas y tiene descripcion",
     bool(cabecera and re.search(r"^name: ver-como-vas$", cabecera.group(1), re.M)
          and re.search(r"^description: .{80,}", cabecera.group(1), re.M)), True)
caso("...y manda a los comandos que existen",
     all(c in texto for c in ("python app/ultra.py elite --registrar",
                              "python app/ultra.py carrera")), True)
caso("...con los mismos tipos de prueba que el codigo",
     all(f"`{t}`" in texto for p in PRACTICAS_10.values() for t in p["tipos"]), True)


if __name__ == "__main__":
    print(f"\n{hechos} casos del ULTRAGENTE del 10%")
    if fallos:
        print(f"\nFALLARON {len(fallos)}:\n")
        for f in fallos:
            print("  -", f)
        sys.exit(1)
    print("todos pasan\n")
