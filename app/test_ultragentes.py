"""
Casos de los ULTRAGENTES. Se ejecutan; no son documentacion.

Por que importan. Un plan de carrera equivocado no lanza ningun error: te manda
a estudiar tres meses lo que no toca. Por eso aqui se prueba la estadistica con
valores conocidos, el vocabulario con sus trampas ("go-to-market" no es Go,
"IDs" no es un IDS) y el planificador con sus reglas duras: con presupuesto
cero no se elige nada de pago, y no se salta un requisito.

Todo con vacantes SINTETICAS: no toca la base ni sale a internet.

    python app/test_ultragentes.py
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import ultragentes                                                  # noqa: E402
from nucleo import normalizar                                       # noqa: E402
from ultragentes.base import (Corpus, Informe, elegir_segmento,     # noqa: E402
                              familias_en, wilson)
from ultragentes.brechas import cobertura, desbloqueos, metricas    # noqa: E402
from ultragentes.carrera import (Objetivo, _horas_de, candidatos,   # noqa: E402
                                 planificar)
from ultragentes.certificaciones import evaluar as evaluar_certs    # noqa: E402
from ultragentes.conocimiento import CERTIFICACIONES, FAMILIAS, ROLES  # noqa: E402
from ultragentes.mercado import demanda                             # noqa: E402
from ultragentes.roles import roles_de                              # noqa: E402

fallos: list[str] = []
hechos = 0


def caso(descripcion: str, obtenido, esperado) -> None:
    global hechos
    hechos += 1
    if obtenido != esperado:
        fallos.append(f"{descripcion}\n      esperado: {esperado!r}\n      obtenido: {obtenido!r}")


def cerca(a: float, b: float, tol: float = 0.001) -> bool:
    return abs(a - b) <= tol


def fam(texto: str) -> set[str]:
    return familias_en(normalizar(texto), FAMILIAS)


def vacante(titulo: str, descripcion: str = "", dias: int = 5, **extra) -> dict:
    return {"titulo": titulo, "descripcion": descripcion,
            "primera_vez": (date.today() - timedelta(days=dias)).isoformat(),
            "nivel": "junior", "area": "ciberseguridad", "elegible_mx": 1,
            "ubicacion": "Monterrey, Mexico", "empresa": "Empresa", **extra}


# ---------------------------------------------------------------------------
# ESTADISTICA: valores conocidos del intervalo de Wilson
# ---------------------------------------------------------------------------
p, lo, hi = wilson(5, 10)
caso("Wilson 5/10: centro 0.5", p, 0.5)
caso("Wilson 5/10: limites 0.237-0.763", (cerca(lo, 0.2366), cerca(hi, 0.7634)), (True, True))
p, lo, hi = wilson(0, 10)
caso("Wilson 0/10: el limite inferior es 0, el superior NO (~0.278)",
     (lo, cerca(hi, 0.2775)), (0.0, True))
caso("Wilson sin datos: no se inventa una proporcion", wilson(0, 0), (0.0, 0.0, 1.0))

# ---------------------------------------------------------------------------
# VOCABULARIO: las trampas medidas
# ---------------------------------------------------------------------------
caso("Splunk y QRadar son SIEM", "siem" in fam("Experiencia con Splunk o QRadar"), True)
caso("CONTROL: 'go-to-market' no es el lenguaje Go",
     "scripting" in fam("Apoyo a la estrategia go-to-market del producto"), False)
caso("CONTROL: 'IDs' de empleado no es un IDS",
     "redes" in fam("Gestion de IDs de empleados y altas"), False)
caso("CONTROL: 'social' no dispara SOC ni nada", fam("Servicio social universitario"), set())
caso("'javascript' no cuenta como Java pero si como scripting",
     ("scripting" in fam("Conocimientos de JavaScript")), True)
caso("ISO 27001 cae en marcos GRC", "grc" in fam("Implementacion de ISO 27001"), True)
caso("prompt injection es seguridad de IA",
     "seguridad_ia" in fam("Pruebas de prompt injection en LLM"), True)
caso("toda familia tiene nombre y terminos",
     all(f.get("nombre") and f.get("terminos") for f in FAMILIAS.values()), True)
caso("todo rol apunta a familias que existen",
     all(f in FAMILIAS for r in ROLES.values() for f in r["nucleo"] + r["complemento"]),
     True)
caso("toda certificacion cubre familias que existen",
     all(f in FAMILIAS for c in CERTIFICACIONES.values() for f in c["cubre"]), True)
caso("todo requisito de certificacion existe",
     all(r in CERTIFICACIONES for c in CERTIFICACIONES.values()
         for r in c.get("requiere", [])), True)

# ---------------------------------------------------------------------------
# CONOCIMIENTO FECHADO: el caso que justifica escribir la fuente
# ---------------------------------------------------------------------------
cc = CERTIFICACIONES["isc2_cc"]
caso("ISC2 CC ya NO figura como gratis (programa cerrado el 20-may-2026)",
     cc["costo_usd"] == 0, False)
caso("...y lleva fuente y fecha de comprobacion", bool(cc["fuente"] and cc["comprobado"]), True)
caso("un precio gratis siempre lleva fecha de comprobacion",
     all(c["comprobado"] for c in CERTIFICACIONES.values() if c.get("costo_usd") == 0), True)

# ---------------------------------------------------------------------------
# ROLES por titulo
# ---------------------------------------------------------------------------
caso("Analista SOC Jr -> soc", "soc" in roles_de("Analista SOC Jr."), True)
caso("Practicante de Cumplimiento -> grc", "grc" in roles_de("Practicante de Cumplimiento"), True)
caso("AI Red Team Intern -> ia_seguridad", "ia_seguridad" in roles_de("AI Red Team Intern"), True)
caso("CONTROL: 'Asociado' no es SOC", "soc" in roles_de("Asociado de Ventas"), False)

# ---------------------------------------------------------------------------
# MERCADO: proporciones y tendencia sobre un corpus sintetico
# ---------------------------------------------------------------------------
recientes = [vacante(f"Analista SOC {i}", "Monitoreo con Splunk", dias=3) for i in range(25)]
antiguas = [vacante(f"Analista GRC {i}", "Cumplimiento ISO 27001", dias=90) for i in range(25)]
d = demanda(Corpus(recientes + antiguas, "prueba"))
por_clave = {f["clave"]: f for f in d["familias"]}
caso("SIEM: 25 de 50 -> 50%", por_clave["siem"]["p"], 0.5)
caso("SIEM sube (todo lo reciente lo pide, nada de lo anterior)",
     por_clave["siem"]["tendencia"], "sube")
caso("GRC baja", por_clave["grc"]["tendencia"], "baja")
pocas = demanda(Corpus(recientes[:5], "prueba"))
caso("CONTROL: con 5 vacantes no se habla de tendencia",
     {f["tendencia"] for f in pocas["familias"]}, {"sin historia"})

# ---------------------------------------------------------------------------
# SEGMENTO: se amplia y lo dice
# ---------------------------------------------------------------------------
seg = elegir_segmento([vacante("Analista SOC") for _ in range(40)])
caso("40 vacantes junior abiertas a Mexico: segmento natural, sin ampliar",
     (seg.n, seg.ampliado), (40, False))
seg = elegir_segmento([vacante("Analista SOC", nivel="senior") for _ in range(40)])
caso("si no hay junior, se amplia y queda marcado", seg.ampliado, True)

# ---------------------------------------------------------------------------
# BRECHAS: cobertura y desbloqueos
# ---------------------------------------------------------------------------
caso("cobertura de una vacante sin familias es None (no se mide)", cobertura(set(), {"siem"}), None)
caso("cobertura 1 de 3", cerca(cobertura({"siem", "redes", "edr"}, {"redes"}), 1 / 3), True)
por_v = [{"siem", "redes", "edr"}, {"siem", "redes"}, {"grc"}]
m = metricas(por_v, {"redes"})
caso("alcanzables con {redes}: solo la de {siem, redes}", m["alcanzables"], 1)
g = desbloqueos(por_v, {"redes"})
caso("aprender SIEM desbloquea la de tres familias", g["siem"], 1)
caso("aprender GRC desbloquea la de GRC", g["grc"], 1)
caso("CONTROL: lo que ya es alcanzable no cuenta como desbloqueo", sum(g.values()), 3)

# ---------------------------------------------------------------------------
# CERTIFICACIONES: el presupuesto es un filtro, no un matiz
# ---------------------------------------------------------------------------
vacs = [vacante("Analista SOC", "Splunk, firewall, respuesta a incidentes") for _ in range(20)]
filas = evaluar_certs(vacs, set(), presupuesto=0)
caso("con 0 USD, todo lo 'en tu presupuesto' es gratis",
     {f["alcance"] for f in filas if f["alcance"] in ("gratis", "en tu presupuesto")
      and (f["costo_usd"] or 0) > 0}, set())
caso("el precio sin confirmar se marca como tal",
     next(f["alcance"] for f in filas if f["clave"] == "isc2_cc"), "precio sin confirmar")
caso("lo que ya tienes no se vuelve a recomendar",
     any(f["clave"] == "fortinet_fcf"
         for f in evaluar_certs(vacs, set(), 0, ya={"fortinet_fcf"})), False)

# ---------------------------------------------------------------------------
# CARRERA: el planificador respeta presupuesto, requisitos y horas
# ---------------------------------------------------------------------------
caso("'10-15 horas' -> 12.5", _horas_de("10-15 horas"), 12.5)
caso("'120 horas' -> 120", _horas_de("120 horas"), 120.0)
caso("sin numero -> 20 (supuesto)", _horas_de("a tu ritmo"), 20.0)

cands, sin_precio = candidatos(set(), presupuesto=0)
caso("con 0 USD ningun candidato cuesta", any(c["costo"] > 0 for c in cands), False)
caso("lo de precio desconocido queda fuera y se lista",
     "ISC2 Certified in Cybersecurity (CC)" in sin_precio, True)

lfd = next((c for c in cands if "LFD121" in c["nombre"]), None)
caso("CONTROL: 'Linux Foundation' en la credencial no ensena Linux (sistemas)",
     lfd is not None and "sistemas" in lfd["cubre"], False)
portswigger = next((c for c in cands if "Web Security Academy" in c["nombre"]), None)
caso("CONTROL: 'inyecciones (SQLi)' no ensena SQL",
     portswigger is not None and "datos" in portswigger["cubre"], False)
caso("pero PortSwigger si ensena AppSec",
     portswigger is not None and "appsec" in portswigger["cubre"], True)

vacs_nube = [vacante("Cloud Security Intern", "AWS, IAM, Terraform y redes") for _ in range(20)]
from ultragentes.mercado import familias_por_vacante   # noqa: E402
obj = Objetivo(familias_por_vacante(vacs_nube), ROLES["nube"])
pasos = planificar(obj, set(), cands, presupuesto=0, horas_totales=500, proba={})
ids = [p["id"] for p in pasos]
caso("el plan elige al menos un paso", bool(pasos), True)
if "cert:oci_architect" in ids:
    caso("OCI Architect solo despues de OCI Foundations (requisito)",
         ids.index("cert:oci_foundations") < ids.index("cert:oci_architect"), True)
caso("cada paso sube la cobertura", all(p["despues"] > p["antes"] for p in pasos), True)
corto = planificar(obj, set(), cands, presupuesto=0, horas_totales=1, proba={})
caso("con 1 hora disponible, como mucho el primer paso", len(corto) <= 1, True)
caro = [{"id": "x", "nombre": "Cara", "tipo": "certificacion", "cubre": {"nube"},
         "horas": 10.0, "costo": 300.0, "url": None, "requiere": [],
         "credencial": True, "menciones": [], "nivel": "entry"}]
from ultragentes.carrera import nivel_alcanzable   # noqa: E402
medio = {"cubre": {"appsec", "ofensiva"}, "nivel": "medium"}
caso("un 'medium' sin ninguna base en sus familias NO es alcanzable",
     nivel_alcanzable(medio, {"grc"}), False)
caso("un 'medium' con base en una de sus familias SI",
     nivel_alcanzable(medio, {"appsec"}), True)
caso("un 'entry' siempre", nivel_alcanzable({"cubre": {"siem"}, "nivel": "entry"}, set()), True)
caso("'advanced' pide la mitad de lo que ensena",
     (nivel_alcanzable({"cubre": {"a", "b"}, "nivel": "advanced"}, {"a"}),
      nivel_alcanzable({"cubre": {"a", "b", "c"}, "nivel": "advanced"}, {"a"})), (True, False))
solo_medio = [{"id": "m", "nombre": "Intermedio", "tipo": "curso", "cubre": {"nube"},
               "horas": 5.0, "costo": 0.0, "url": None, "requiere": [],
               "credencial": False, "menciones": [], "nivel": "medium"}]
caso("CONTROL: el plan no empieza por un 'medium' de un area sin base",
     planificar(obj, set(), solo_medio, presupuesto=0, horas_totales=500, proba={}), [])
from datos_cursos import CATALOGO, NIVELES_CURSO   # noqa: E402
caso("todo curso del catalogo tiene nivel valido",
     [c["nombre"] for c in CATALOGO if c.get("nivel") not in NIVELES_CURSO], [])
caso("toda certificacion tiene nivel valido",
     [k for k, c in CERTIFICACIONES.items() if c.get("nivel") not in NIVELES_CURSO], [])
caso("CONTROL: un curso que el proveedor dice 'para principiantes' es entry",
     next(c["nivel"] for c in CATALOGO if c["nombre"] == "OverTheWire: Bandit"), "entry")

caso("CONTROL: con 0 USD no se elige algo de 300 USD aunque sea lo unico",
     planificar(obj, set(), caro, presupuesto=0, horas_totales=500, proba={}), [])

# ---------------------------------------------------------------------------
# LOS CINCO, de punta a punta, sin datos y con datos: nunca revientan
# ---------------------------------------------------------------------------
for clave in ultragentes.REGISTRO:
    for nombre, datos in (("sin vacantes", []), ("con vacantes", recientes + antiguas)):
        try:
            inf = ultragentes.ejecutar(clave, vacantes=datos)
            ok = isinstance(inf, Informe) and bool(inf.titular) and bool(inf.metodo)
            md = inf.a_markdown()
            ok = ok and md.startswith("# ") and inf.titular in md
        except Exception as e:   # noqa: BLE001
            ok = f"{type(e).__name__}: {e}"
        caso(f"{clave} {nombre}: informe completo", ok, True)

inf = Informe("x", "X", "¿?", titular="t")
inf.seccion("s", columnas=["a"], filas=[["con | barra"]])
caso("una barra en una celda no rompe la tabla Markdown",
     "con / barra" in inf.a_markdown(), True)


if __name__ == "__main__":
    print(f"\n{hechos} casos de los ULTRAGENTES")
    if fallos:
        print(f"\nFALLARON {len(fallos)}:\n")
        for f in fallos:
            print("  -", f)
        sys.exit(1)
    print("todos pasan\n")
