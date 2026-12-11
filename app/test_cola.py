"""
Casos del marcador de candidaturas (`cola.situacion` y `cola.rendimiento`).
Se ejecutan; no son documentacion.

Por que importan. El marcador es la cifra que el panel pone arriba de todo
("cuantas puertas tocaste") y ya mintio dos veces, las dos en silencio:
aprobar diez borradores desde el telefono la subio de 14 a 24 sin que saliera
un solo correo (27-ago-2026), y cuatro postulaciones por portal fallaron sin
avisar y contaron igual (24-ago-2026). Aqui se fija que estado cuenta y cual
no, y que lo que espera el acuse de la bolsa se vea aparte en vez de
esconderse.

Base temporal; no toca la tuya ni sale a internet.

    python app/test_cola.py
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import almacen                                                       # noqa: E402

almacen.BD = Path(tempfile.mkdtemp()) / "prueba_cola.db"

import cola                                                          # noqa: E402
from almacen import conexion                                         # noqa: E402

FALLOS: list[str] = []
TOTAL = 0


def caso(nombre: str, obtenido, esperado) -> None:
    global TOTAL
    TOTAL += 1
    if obtenido == esperado:
        print(f"  ok   {nombre}")
    else:
        FALLOS.append(nombre)
        print(f"  FALLO {nombre}\n         obtenido: {obtenido!r}\n         esperado: {esperado!r}")


def vacante(ident: str) -> None:
    with conexion() as con:
        con.execute("INSERT OR REPLACE INTO vacantes (id, titulo, empresa, aplicada) "
                    "VALUES (?, 'Analista SOC jr', 'Empresa de prueba', 0)", (ident,))


def candidatura(ident: str, estado: str, via: str = "correo-directo", tipo: str | None = None,
                respondida: str | None = None) -> None:
    with conexion() as con:
        con.execute("INSERT OR REPLACE INTO candidaturas (id, via, estado, tipo, enviada, "
                    "respondida, creada, actualizada) VALUES (?,?,?,?,?,?,?,?)",
                    (ident, via, estado, tipo, "2026-12-01", respondida,
                     "2026-12-01T10:00:00", "2026-12-01T10:00:00"))


def estado_de(ident: str) -> str | None:
    with conexion() as con:
        f = con.execute("SELECT estado FROM candidaturas WHERE id=?", (ident,)).fetchone()
    return f["estado"] if f else None


def s(clave: str):
    return cola.situacion().get(clave) or 0


print("\nLa lista blanca: que estado cuenta como 'salio'")
CUENTAN = {"enviada", "acuse", "entrevista", "oferta", "rechazo", "silencio", "rebote",
           "pendiente-accion"}
NO_CUENTAN = {"propuesta", "borrador", "aprobada", "enviando", "bloqueada", "en-portal",
              "descartada", "pendiente-acuse"}
caso("SQL_CUENTA es exactamente la lista decidida",
     set(re.findall(r"'([a-z-]+)'", cola.SQL_CUENTA)), CUENTAN)
caso("ningun estado de 'no salio' se cuela", CUENTAN & NO_CUENTAN, set())

print("\nEl recorrido de una postulacion por portal")
vacante("v1")
ident = cola.registrar({"id": "v1", "empresa_id": None, "via": "portal-occ"}, "Asunto", "Cuerpo")
caso("registrar deja un borrador", estado_de(ident), "borrador")
caso("un borrador no cuenta", (s("enviadas"), s("borradores")), (0, 1))
caso("y no bloquea la vacante (la cola no es una ruleta)", "v1" in cola._ya_postuladas(), False)

caso("marcar enviada devuelve True", cola.marcar_enviada(ident), True)
caso("queda esperando el acuse, no 'enviada'", estado_de(ident), "pendiente-acuse")
caso("NO sube el marcador todavia", s("enviadas"), 0)
caso("pero se ve aparte: sin_confirmar", s("sin_confirmar"), 1)
caso("y ya no se vuelve a proponer", "v1" in cola._ya_postuladas(), True)
with conexion() as con:
    aplicada = con.execute("SELECT aplicada FROM vacantes WHERE id='v1'").fetchone()["aplicada"]
caso("la vacante queda aplicada", aplicada, 1)

with conexion() as con:   # lo que hace postular.confirmar al leer el acuse en Gmail
    con.execute("UPDATE candidaturas SET estado='enviada' WHERE id=?", (ident,))
caso("con el acuse de la bolsa, cuenta", (s("enviadas"), s("sin_confirmar")), (1, 0))
caso("marcar enviada algo que no existe", cola.marcar_enviada("no-existe"), False)

print("\nLas dos cicatrices")
for i in range(10):
    candidatura(f"aprob{i}", "aprobada")
caso("diez aprobadas desde el movil no suben el marcador (27-ago-2026)", s("enviadas"), 1)
candidatura("env1", "enviando")
caso("una a medio enviar ('enviando') tampoco", s("enviadas"), 1)

print("\nRespuestas")
candidatura("reb1", "rebote", respondida="2026-12-02")
caso("un rebote cuenta como enviada...", s("enviadas"), 2)
caso("...pero NO como respuesta, aunque el servidor 'contestara'", s("con_respuesta"), 0)
candidatura("acu1", "acuse", respondida="2026-12-03")
candidatura("ent1", "entrevista")
caso("acuse (alguien contesto en el hilo) y entrevista son respuestas",
     (s("enviadas"), s("con_respuesta"), s("entrevistas")), (4, 2, 1))
caso("tasa de respuesta sobre lo que salio", cola.situacion()["tasa_respuesta"], 50.0)
candidatura("gest1", "enviada", tipo="gestion")
caso("una gestion (no un puesto) va aparte", (s("enviadas"), s("gestiones")), (4, 1))

print("\nRendimiento por canal")
r = cola.rendimiento()
caso("el portal y el correo se miden por separado", sorted(r), ["correo", "portal"])
caso("portal: 1 enviada, 0 respuestas", (r["portal"]["enviadas"], r["portal"]["respuestas"]),
     (1, 0))
caso("tasa suavizada de Laplace: (0+1)/(1+2)", r["portal"]["tasa_suave"], 33.3)
caso("con menos de 10 casos no es fiable", r["portal"]["fiable"], False)
caso("correo: 3 enviadas (rebote incluido), 2 respuestas",
     (r["correo"]["enviadas"], r["correo"]["respuestas"]), (3, 2))

print("\nEl acuse de la bolsa confirma las postulaciones del Plan de hoy")
import types                                                         # noqa: E402

import postular                                                      # noqa: E402

caso("via de una URL de OCC", postular.via_de("https://www.occ.com.mx/empleo/oferta/1"),
     "portal-occ")
caso("via de una URL de Indeed", postular.via_de("https://mx.indeed.com/viewjob?jk=2"),
     "portal-indeed")
caso("una bolsa sin acuse conocido es 'portal'",
     postular.via_de("https://www.linkedin.com/jobs/view/3"), "portal")
caso("sin URL tambien", postular.via_de(None), "portal")


def del_plan(vid: str, empresa: str, url: str) -> str:
    """Una postulacion como las del Plan de hoy: la cola la propone con via
    'portal', el panel registra la carta y el usuario pulsa 'enviada'."""
    with conexion() as con:
        con.execute("INSERT OR REPLACE INTO vacantes (id, titulo, empresa, url, aplicada) "
                    "VALUES (?, 'Analista SOC jr', ?, ?, 0)", (vid, empresa, url))
    ident = cola.registrar({"id": vid, "empresa_id": None, "via": "portal", "url": url},
                           "Postulacion a Analista SOC jr", "carta")
    cola.marcar_enviada(ident)
    return ident


a = del_plan("va", "Seguridad Norte", "https://www.occ.com.mx/empleo/oferta/10")
b = del_plan("vb", "Ciber Monterrey", "https://www.linkedin.com/jobs/view/11")
c = del_plan("vc", "Grupo Acero", "https://mx.indeed.com/viewjob?jk=12")
with conexion() as con:
    vias = dict(con.execute("SELECT id, via FROM candidaturas WHERE id IN (?,?,?)",
                            (a, b, c)).fetchall())
caso("en la base queda la bolsa concreta", (vias[a], vias[b], vias[c]),
     ("portal-occ", "portal", "portal-indeed"))


class _Llamada:
    def __init__(self, resultado):
        self.resultado = resultado

    def execute(self):
        return self.resultado


class _Mensajes:
    """Dos acuses en el 'correo': uno de OCC que nombra a Seguridad Norte y a
    Grupo Acero, y uno de Computrabajo que nombra a Ciber Monterrey."""
    ACUSES = {
        "occ": {"id": "m-occ", "threadId": "hilo-occ", "internalDate": "1765200000000",
                "snippet": "Tu postulacion a Seguridad Norte y a Grupo Acero fue enviada",
                "payload": {"headers": [{"name": "Subject", "value": "Postulacion enviada"}]}},
        "computrabajo": {"id": "m-ct", "threadId": "hilo-ct", "internalDate": "1765200000000",
                         "snippet": "Ciber Monterrey recibio tu candidatura",
                         "payload": {"headers": [{"name": "Subject", "value": "Candidatura"}]}},
    }

    def list(self, userId, q, maxResults):                          # noqa: N803
        bolsa = ("occ" if "occ" in q else "computrabajo" if "computrabajo" in q else None)
        return _Llamada({"messages": [{"id": self.ACUSES[bolsa]["id"]}]} if bolsa else {})

    def get(self, userId, id, format, metadataHeaders):              # noqa: N803, A002
        return _Llamada(next(m for m in self.ACUSES.values() if m["id"] == id))


class _Servicio:
    def users(self):
        return self

    def messages(self):
        return _Mensajes()


falso = types.ModuleType("correo_gmail")
falso.puede_leer = lambda: True
falso._servicio = lambda: _Servicio()
sys.modules["correo_gmail"] = falso          # antes de que nada importe el de verdad

antes = s("enviadas")
hechas = postular.confirmar()
caso("se confirman la de OCC (por la empresa de la vacante) y la de 'portal'",
     sorted(h["id"] for h in hechas), sorted([a, b]))
caso("la de Indeed NO, aunque un acuse de OCC nombre a su empresa",
     (estado_de(c), c in [h["id"] for h in hechas]), ("pendiente-acuse", False))
caso("confirmadas pasan a 'enviada' y suben el marcador",
     (estado_de(a), estado_de(b), s("enviadas") - antes), ("enviada", "enviada", 2))
with conexion() as con:
    hilo = con.execute("SELECT hilo_gmail FROM candidaturas WHERE id=?", (a,)).fetchone()[0]
caso("y quedan ancladas al hilo del acuse", hilo, "hilo-occ")
caso("el informe dice la empresa, no el asunto de la carta",
     sorted(h["empresa"] for h in hechas), ["Ciber Monterrey", "Seguridad Norte"])
caso("una segunda pasada no confirma nada mas", postular.confirmar(), [])

print("\nEl panel y la consola ensenan lo que espera el acuse")
panel = (Path(__file__).resolve().parent.parent / "panel.html").read_text(encoding="utf-8")
caso("el marcador del panel usa sin_confirmar", "s.sin_confirmar" in panel, True)
caso("la consola tambien", "sin_confirmar" in Path(cola.__file__).read_text(encoding="utf-8")
     .split('if __name__ == "__main__":')[1], True)

print(f"\n{TOTAL - len(FALLOS)}/{TOTAL} casos correctos")
sys.exit(1 if FALLOS else 0)
