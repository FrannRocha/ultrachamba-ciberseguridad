"""
Casos de las cerraduras del servidor del panel frente a OTRAS WEBS. Se
ejecutan; no son documentacion.

Por que importan. En local el servidor no lleva token: confia en que solo le
habla quien esta dentro del ordenador. Pero el navegador del usuario esta
dentro, y con el cualquier web que tenga abierta. Antes de este archivo
(comprobado el 9-dic-2026, con estas mismas peticiones):
  - una web mandaba `POST /api/aprobar` como `text/plain` y se ejecutaba;
  - la exigencia de JSON de `interpretar` (la ruta que gasta dinero) se
    saltaba con `text/plain; x=application/json`, porque el navegador solo
    mira el tipo antes del `;` y el servidor buscaba el texto en toda la
    cabecera;
  - una web con DNS rebinding (su dominio resolviendo a 127.0.0.1) podia LEER
    /api/movil y /api/empresas: correos y contactos.

Cada ataque va junto a su CONTROL: la peticion legitima que no se puede
romper (el panel, la vista movil, el buzon de fichas de OCC, un script local).

Servidor real en un hilo, base temporal y cabeceras como las manda Chrome.
No sale a internet.

    python app/test_servidor.py
"""
from __future__ import annotations

import http.client
import json
import re
import sys
import tempfile
import threading
from http.server import HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import almacen                                                       # noqa: E402

almacen.BD = Path(tempfile.mkdtemp()) / "prueba_servidor.db"

import servidor                                                      # noqa: E402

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


srv = HTTPServer(("127.0.0.1", 0), servidor.Manejador)
PUERTO = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

PROPIO = f"http://127.0.0.1:{PUERTO}"
MALA = "https://pagina-mala.example"
OCC = "https://www.occ.com.mx"

# Lo que pone Chrome en cada tipo de peticion (Fetch Metadata).
MISMA = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}
AJENA_FETCH = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "empty"}
AJENA_CORS = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}


def pedir(metodo: str, ruta: str, cuerpo: str | bytes | None = None,
          cabeceras: dict | None = None) -> tuple[int, dict | str, dict]:
    """(codigo, json o texto, cabeceras de respuesta). Host = 127.0.0.1 salvo que se de."""
    con = http.client.HTTPConnection("127.0.0.1", PUERTO, timeout=20)
    datos = cuerpo.encode("utf-8") if isinstance(cuerpo, str) else cuerpo
    try:
        con.request(metodo, ruta, body=datos, headers=cabeceras or {})
        r = con.getresponse()
        crudo = r.read()
    except (OSError, http.client.HTTPException) as e:
        # Conexion cortada sin respuesta: el servidor reventó en la peticion.
        return 0, f"sin respuesta: {type(e).__name__}", {}
    finally:
        con.close()
    resp = dict(r.getheaders())
    try:
        return r.status, json.loads(crudo), resp
    except ValueError:
        return r.status, crudo.decode("utf-8", "replace"), resp


def post(ruta: str, cuerpo: str | bytes | None = "{}", tipo: str | None = "application/json",
         origen: str | None = PROPIO, extra: dict | None = None) -> tuple[int, dict | str]:
    cab = dict(extra or {})
    if tipo is not None:
        cab["Content-Type"] = tipo
    if origen is not None:
        cab["Origin"] = origen
    codigo, datos, _ = pedir("POST", ruta, cuerpo, cab)
    return codigo, datos


print("\nControles: lo legitimo sigue pasando")
codigo, cuerpo, _ = pedir("GET", "/")
caso("el panel se abre en local", (codigo, "<html" in str(cuerpo).lower()), (200, True))
caso("datos del panel, misma pagina", pedir("GET", "/api/facetas", None, MISMA)[0], 200)
caso("con Host localhost", pedir("GET", "/api/facetas", None, {"Host": f"localhost:{PUERTO}"})[0], 200)
caso("con Host [::1]", pedir("GET", "/api/facetas", None, {"Host": f"[::1]:{PUERTO}"})[0], 200)
caso("navegar al panel desde un enlace de otra web",
     pedir("GET", "/", None, {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate",
                              "Sec-Fetch-Dest": "document"})[0], 200)
caso("marcador o URL escrita (Sec-Fetch-Site: none)",
     pedir("GET", "/api/facetas", None, {"Sec-Fetch-Site": "none"})[0], 200)
caso("panel: marcar aplicada (POST JSON, mismo origen)",
     post("/api/aplicar", json.dumps({"id": "no-existe"}), extra=MISMA)[0], 200)
caso("movil: tramite leido (POST JSON, mismo origen)",
     post("/api/tramite-leido", json.dumps({"id": "no-existe"}), extra=MISMA)[0], 200)
caso("JSON con charset tambien vale",
     post("/api/aplicar", "{}", tipo="application/json; charset=utf-8", extra=MISMA)[0], 200)
caso("script local sin Origin (curl, Python)", post("/api/aplicar", "{}", origen=None)[0], 200)
codigo, datos = post("/api/detalle", json.dumps({"filas": []}), tipo="text/plain",
                     origen=OCC, extra=AJENA_FETCH)
caso("buzon de fichas desde OCC (no-cors, text/plain, como detalle_occ.js)",
     (codigo, datos), (200, {"recibidas": 0, "escritas": 0}))
caso("lector de fichas desde OCC (GET con CORS)",
     pedir("GET", "/api/js/detalle", None, {"Origin": OCC, **AJENA_CORS})[0], 200)
codigo, _, cab = pedir("OPTIONS", "/api/detalle", None,
                       {"Origin": OCC, "Access-Control-Request-Method": "POST"})
caso("peticion previa del buzon desde OCC", (codigo, cab.get("Access-Control-Allow-Origin")),
     (204, OCC))

print("\nCSRF: otra web no puede actuar en tu nombre")
caso("aprobar como text/plain desde otra web",
     post("/api/aprobar", json.dumps({"id": "x"}), tipo="text/plain", origen=MALA,
          extra=AJENA_FETCH)[0], 403)
caso("rechazar con formulario desde otra web",
     post("/api/rechazar", "id=x", tipo="application/x-www-form-urlencoded", origen=MALA,
          extra={"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate",
                 "Sec-Fetch-Dest": "document"})[0], 403)
caso("el truco 'text/plain; x=application/json' desde otra web",
     post("/api/aprobar", "{}", tipo="text/plain; x=application/json", origen=MALA,
          extra=AJENA_FETCH)[0], 403)
caso("el mismo truco desde un navegador viejo (sin Origin ni Sec-Fetch)",
     post("/api/aprobar", "{}", tipo="text/plain; x=application/json", origen=None)[0], 415)
caso("interpretar (gasta dinero) con el truco, sin cabeceras de pagina",
     post("/api/ultragentes/interpretar", "{}", tipo="text/plain; x=application/json",
          origen=None)[0], 415)
caso("borrador de Gmail como text/plain, sin cabeceras de pagina",
     post("/api/borrador", json.dumps({"id": "x"}), tipo="text/plain", origen=None)[0], 415)
caso("aprobar con JSON pero desde otra web (cliente que se salta CORS)",
     post("/api/aprobar", "{}", origen=MALA)[0], 403)
caso("Origin 'null' (iframe sandbox, data:)", post("/api/aprobar", "{}", origen="null")[0], 403)
caso("otra app local en otro puerto (same-site)",
     post("/api/aprobar", "{}", origen="http://127.0.0.1:3000",
          extra={"Sec-Fetch-Site": "same-site", "Sec-Fetch-Mode": "cors",
                 "Sec-Fetch-Dest": "empty"})[0], 403)
caso("buzon de fichas desde una web que no es de las tres bolsas",
     post("/api/detalle", json.dumps({"filas": []}), tipo="text/plain", origen=MALA,
          extra=AJENA_FETCH)[0], 403)
caso("buzon de fichas desde https://www.occ.com.mx.pagina-mala.example",
     post("/api/detalle", json.dumps({"filas": []}), tipo="text/plain",
          origen="https://www.occ.com.mx.pagina-mala.example", extra=AJENA_FETCH)[0], 403)

print("\nPeticiones GET de otra web: ni datos ni efectos")
caso("<img src=/api/cola> (la cola registra candidaturas al pedirse)",
     pedir("GET", "/api/cola", None, {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors",
                                      "Sec-Fetch-Dest": "image"})[0], 403)
caso("navegar desde otra web directo a /api/seguimiento?refrescar",
     pedir("GET", "/api/seguimiento?refrescar=1", None,
           {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Dest": "document"})[0], 403)
caso("meter el panel en un iframe de otra web",
     pedir("GET", "/", None, {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate",
                              "Sec-Fetch-Dest": "iframe"})[0], 403)

print("\nDNS rebinding: un dominio ajeno que resuelve a 127.0.0.1")
REBIND = f"pagina-mala.example:{PUERTO}"
caso("leer /api/movil (correos y contactos)",
     pedir("GET", "/api/movil", None, {"Host": REBIND, **MISMA})[0], 403)
caso("leer /api/empresas", pedir("GET", "/api/empresas", None, {"Host": REBIND, **MISMA})[0], 403)
caso("aprobar siendo 'mismo origen' por rebinding",
     post("/api/aprobar", "{}", origen=f"http://{REBIND}", extra={"Host": REBIND, **MISMA})[0], 403)
caso("un nombre que solo EMPIEZA por 127.0.0.1",
     pedir("GET", "/api/facetas", None, {"Host": f"127.0.0.1.pagina-mala.example:{PUERTO}"})[0], 403)

print("\nCuerpos raros: respuesta clara, no conexion cortada")
caso("Content-Length enorme", post("/api/aplicar", "{}",
                                   extra={"Content-Length": str(servidor.MAX_CUERPO + 1)})[0], 413)
caso("Content-Length que no es numero", post("/api/aplicar", "{}",
                                             extra={"Content-Length": "abc"})[0], 400)
codigo, datos = post("/api/aplicar", "[1, 2]", extra=MISMA)
caso("JSON que no es un objeto", (codigo, isinstance(datos, dict)), (400, True))
caso("JSON roto", post("/api/aplicar", "{no es json", extra=MISMA)[0], 400)

# El rechazo se tiene que LEER. Antes el servidor respondia sin leer el cuerpo y
# cerraba: el sistema cortaba la conexion y el cliente veia "tuberia rota" en
# vez del 403 (la CI de Windows lo destapo el 9-dic-2026; aqui, con un cuerpo
# grande, fallaba 1 de cada 10).
grandes = [post("/api/aprobar", "x" * 990_000, tipo="text/plain", origen=MALA,
                extra=AJENA_FETCH)[0] for _ in range(10)]
caso("10 rechazos con cuerpo grande: los 10 llegan como 403, ninguno cortado",
     grandes, [403] * 10)

# Un cliente que manda cabeceras y se calla no puede dejar sin panel al resto:
# el servidor atiende de una en una. Con 1 s de espera para no alargar la prueba.
import socket                                                        # noqa: E402

caso("el servidor no espera para siempre a un cliente callado (timeout de 1 a 60 s)",
     0 < (servidor.Manejador.timeout or 0) <= 60, True)
servidor.Manejador.timeout = 1
mudo = socket.create_connection(("127.0.0.1", PUERTO))
try:
    mudo.sendall(b"POST /api/aplicar HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                 b"Content-Type: application/json\r\nContent-Length: 100\r\n\r\n")
    caso("un cliente que se calla a medio cuerpo no deja sin panel a los demas",
         pedir("GET", "/api/facetas", None, MISMA)[0], 200)
finally:
    mudo.close()
    servidor.Manejador.timeout = 30

print("\nEn la red (con token): la cerradura es el token, no el Host")
servidor.TOKEN_ACCESO = "llave-de-prueba"
try:
    RED = f"192.168.1.20:{PUERTO}"
    caso("sin token no pasa", pedir("GET", "/api/movil", None, {"Host": RED})[0], 403)
    caso("con token y la IP de la red", pedir("GET", "/api/movil?t=llave-de-prueba", None,
                                              {"Host": RED, **MISMA})[0], 200)
    caso("la vista movil se abre sin token (es la pagina, no los datos)",
         pedir("GET", "/movil", None, {"Host": RED})[0], 200)
    caso("aprobar desde la vista movil (mismo origen, con token)",
         post("/api/aprobar?t=llave-de-prueba", json.dumps({"id": "no-existe"}),
              origen=f"http://{RED}", extra={"Host": RED, **MISMA})[0], 200)
    caso("con token, otra web sigue sin poder aprobar",
         post("/api/aprobar?t=llave-de-prueba", "{}", tipo="text/plain", origen=MALA,
              extra={"Host": RED, **AJENA_FETCH})[0], 403)
finally:
    servidor.TOKEN_ACCESO = ""

print("\nLas paginas mandan lo que el servidor exige")
RAIZ = Path(__file__).resolve().parent.parent
for pagina in ("panel.html", "movil.html"):
    texto = (RAIZ / pagina).read_text(encoding="utf-8")
    posts = [m.start() for m in re.finditer(r"""method\s*:\s*['"]POST['"]""", texto)]
    sin_json = [texto[max(0, i - 120):i + 160].replace("\n", " ")[:90]
                for i in posts if "application/json" not in texto[max(0, i - 120):i + 160]]
    caso(f"{pagina}: {len(posts)} POST, todos con application/json", (len(posts) > 0, sin_json),
         (True, []))
occ = (Path(__file__).resolve().parent / "detalle_occ.js").read_text(encoding="utf-8")
caso("detalle_occ.js escribe en una ruta con permiso de origen cruzado",
     all(r in servidor.Manejador.RUTAS_CORS for r in re.findall(r"8800(/api/[\w/]+)", occ)), True)

srv.shutdown()
print(f"\n{TOTAL - len(FALLOS)}/{TOTAL} casos correctos")
sys.exit(1 if FALLOS else 0)
