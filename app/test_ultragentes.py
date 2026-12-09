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


# Relleno neutro (no casa con ninguna familia) para que los anuncios sinteticos
# pasen el minimo de descripcion util, como un anuncio real.
RELLENO = " Buscamos una persona responsable para sumarse al equipo." * 6


def vacante(titulo: str, descripcion: str = "", dias: int = 5, **extra) -> dict:
    return {"titulo": titulo, "descripcion": descripcion + RELLENO,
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
caso("CONTROL: el relleno de las pruebas no casa con ninguna familia", fam(RELLENO), set())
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

from ultragentes.base import corpus_por_defecto   # noqa: E402
tarjeta = {**vacante("Analista SOC"), "descripcion": "Analista SOC. Monterrey."}
c = corpus_por_defecto([tarjeta] + [vacante("Analista SOC", "Splunk") for _ in range(3)])
caso("una tarjeta sin descripcion no cuenta para medir habilidades...",
     (c.n, c.sin_descripcion), (3, 1))
c = corpus_por_defecto([tarjeta] * 4, solo_descritas=False)
caso("...pero si para medir roles (el titulo siempre esta)", c.n, 4)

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
# DOMINIO: un curso de una hora no da una familia entera (fallo del 9-dic-2026)
# ---------------------------------------------------------------------------
from ultragentes.base import (COMO_ENRIQUECER, aporte, aviso_tarjetas,   # noqa: E402
                              familias_con_base, sumar_dominio)

caso("CONTROL: 1 h sobre IA y seguridad de IA no domina IA (era 100%)",
     aporte({"ia_ml", "seguridad_ia"}, 1)["ia_ml"] < 0.1, True)
caso("las horas se reparten: 20 h sobre dos acotadas = 10 h cada una = llenas",
     aporte({"grc", "privacidad"}, 20), {"grc": 1.0, "privacidad": 1.0})
caso("una familia amplia necesita el doble: 10 h de nube = 50%",
     aporte({"nube"}, 10), {"nube": 0.5})
caso("el dominio se acumula de curso en curso y no pasa de 1",
     sumar_dominio({"nube": 0.5}, {"nube": 0.75}), {"nube": 1.0})
caso("sin horas no hay dominio", aporte({"nube"}, 0), {"nube": 0.0})
caso("tienes base desde 50%", familias_con_base({"nube": 0.5, "redes": 0.49}), {"nube"})
caso("cobertura con dominio fraccionario",
     cerca(cobertura({"nube", "redes"}, {"nube": 0.5, "redes": 0.25}), 0.375), True)
caso("cobertura con conjunto = cobertura con dominio a 1 (compatibilidad)",
     cobertura({"nube", "redes", "iam"}, {"nube", "redes"}),
     cobertura({"nube", "redes", "iam"}, {"nube": 1.0, "redes": 1.0}))
caso("alcanzable aunque 0,3+0,2 no sume exactamente 0,5 en coma flotante",
     metricas([{"nube"}], {"nube": 0.1 + 0.2 + 0.2})["alcanzables"], 1)

# Un curso cortisimo que "toca" lo mas pedido no gana a uno serio del rol.
vacs_ia = [vacante("Becario de IA", "machine learning y python") for _ in range(20)]
relampago = {"id": "r", "nombre": "Relampago", "tipo": "curso", "cubre": {"ia_ml"},
             "horas": 1.0, "costo": 0.0, "url": None, "requiere": [],
             "credencial": False, "menciones": [], "nivel": "entry"}
relampago["aporte"] = aporte(relampago["cubre"], relampago["horas"])
obj_ia = Objetivo(familias_por_vacante(vacs_ia), ROLES["ia_seguridad"])
plan_ia = planificar(obj_ia, set(), [relampago], presupuesto=0, horas_totales=500, proba={})
caso("CONTROL: 1 h de IA ya no vuelve 'alcanzables' a las vacantes de IA",
     plan_ia[0]["alc_despues"] if plan_ia else 0.0, 0.0)
caso("cada paso guarda el dominio antes->despues de lo que ensena",
     bool(plan_ia) and set(plan_ia[0]["cambios"]) == {"ia_ml"}, True)

# Con pocas vacantes del rol, el nucleo del rol pesa en el objetivo.
obj_mezcla = Objetivo(familias_por_vacante(vacs_ia), ROLES["soc"], peso_rol=0.5)
siem = {"id": "s", "nombre": "SIEM", "tipo": "curso", "cubre": {"siem"},
        "horas": 10.0, "costo": 0.0, "url": None, "requiere": [],
        "credencial": False, "menciones": [], "nivel": "entry"}
siem["aporte"] = aporte(siem["cubre"], siem["horas"])
caso("CONTROL: con peso al rol SOC, un curso de SIEM mejora el objetivo aunque "
     "el segmento no pida SIEM",
     obj_mezcla.valor(siem["aporte"]) > obj_mezcla.valor({}), True)
caso("...y sin peso al rol, no", Objetivo(familias_por_vacante(vacs_ia),
                                          ROLES["soc"]).valor(siem["aporte"]), 0.0)
caso("sin vacantes medibles el objetivo es solo el rol",
     Objetivo([], ROLES["soc"], peso_rol=0.5).peso_rol, 1.0)

# El aviso de tarjetas dice que hacer con CADA fuente.
c_aviso = Corpus([], "x", sin_descripcion=3,
                 sin_descripcion_por_fuente={"linkedin": 2, "ficha-corta": 1})
t_aviso = aviso_tarjetas(c_aviso) or ""
caso("el aviso manda a enriquecer LinkedIn con su comando",
     COMO_ENRIQUECER["linkedin"] in t_aviso, True)
caso("CONTROL: no manda a enriquecer lo que ya se leyo y es corto",
     "ya se leyeron en su ficha" in t_aviso and "--computrabajo" not in t_aviso, True)
caso("sin anuncios cortos no hay aviso", aviso_tarjetas(Corpus([], "x")), None)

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
