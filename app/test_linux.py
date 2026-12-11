"""
Lo que necesita Linux (Linux Mint incluido) para funcionar igual que Windows.
Se ejecutan; no son documentacion.

Hasta el 11-dic-2026 el proyecto solo se habia usado en Windows. En Linux
faltaban los atajos (`ciclo-diario.bat` y `agente-en-casa.bat` no corren ahi)
y el agente de casa buscaba Chrome solo en rutas de Windows: en Linux Mint
abria siempre el navegador por defecto (Firefox), sin las sesiones de OCC,
LinkedIn y Gmail del usuario.

  - Cada `.bat` de la raiz tiene su `.sh` gemelo: con LF, ejecutable en Git
    y sin errores de sintaxis para bash.
  - `ciclo-diario.sh` encuentra el proyecto aunque se lance desde otra carpeta
    (cron arranca en la carpeta personal) o desde un enlace simbolico.
  - `agente-en-casa.sh` arranca el panel y el agente, y nunca deja uno suelto:
    Ctrl+C, un kill o la caida de cualquiera de los dos apagan ambos.
  - El agente encuentra Chrome en Linux (el .deb de Google, el Chromium de
    Mint o el Flatpak) y, si no hay, cae al navegador por defecto.

Las partes de bash se omiten en Windows. No sale a internet, no abre ningun
navegador, no arranca el panel de verdad y no toca la base: los dos procesos
del agente de casa los hace un Python falso.

    python app/test_linux.py
"""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import agente_local                                                  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
POSIX = os.name != "nt"
BASH = shutil.which("bash") if POSIX else None

FALLOS: list[str] = []
OMITIDOS: list[str] = []
TOTAL = 0


def caso(nombre: str, obtenido, esperado, detalle: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if obtenido == esperado:
        print(f"  ok   {nombre}")
    else:
        FALLOS.append(nombre)
        print(f"  FALLO {nombre}\n         obtenido: {obtenido!r}\n         esperado: {esperado!r}")
        if detalle:
            print("         " + detalle.strip().replace("\n", "\n         "))


def omitir(nombre: str, por_que: str) -> None:
    OMITIDOS.append(nombre)
    print(f"  --   {nombre} (omitido: {por_que})")


def esperar(condicion, segundos: float = 10.0) -> bool:
    fin = time.monotonic() + segundos
    while time.monotonic() < fin:
        if condicion():
            return True
        time.sleep(0.05)
    return condicion()


def vivo(pid: int) -> bool:
    """Si el proceso sigue corriendo (un zombi ya no corre: cuenta como muerto)."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        estado = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        return estado != "Z"
    except (OSError, IndexError):
        return True


def modo_en_git(ruta: Path) -> str | None:
    """El modo con que Git guarda el archivo ('100755' = ejecutable), o None."""
    git = shutil.which("git")
    if not git or not (RAIZ / ".git").exists():
        return None
    r = subprocess.run([git, "ls-files", "-s", "--", ruta.name], cwd=RAIZ,
                       capture_output=True, text=True)
    return r.stdout.split()[0] if r.returncode == 0 and r.stdout.strip() else None


# ---------------------------------------------------------------------------
print("Los atajos de Windows tienen su gemelo de Linux")

bats = sorted(RAIZ.glob("*.bat"))
caso("hay atajos .bat en la raiz (si no, esta parte no mira nada)", len(bats) >= 2, True)
for bat in bats:
    sh = bat.with_suffix(".sh")
    caso(f"{bat.name} tiene su gemelo {sh.name}", sh.is_file(), True)
    if not sh.is_file():
        continue
    crudo = sh.read_bytes()
    caso(f"{sh.name} empieza con #!/usr/bin/env bash",
         crudo.startswith(b"#!/usr/bin/env bash\n"), True)
    caso(f"{sh.name} no tiene finales CRLF (bash fallaria con $'\\r')",
         b"\r" in crudo, False)
    modo = modo_en_git(sh)
    if modo is None:
        omitir(f"{sh.name} es ejecutable en Git", "sin git o aun sin confirmar")
    else:
        caso(f"{sh.name} es ejecutable en Git (./{sh.name} funciona al clonar)",
             modo, "100755")
    if POSIX:
        caso(f"{sh.name} es ejecutable en esta carpeta", os.access(sh, os.X_OK), True)
    if BASH:
        r = subprocess.run([BASH, "-n", str(sh)], capture_output=True, text=True)
        caso(f"bash -n {sh.name}: sin errores de sintaxis", r.returncode, 0, r.stderr)
    else:
        omitir(f"bash -n {sh.name}", "sin bash" if POSIX else "Windows")


# ---------------------------------------------------------------------------
print("\nciclo-diario.sh encuentra el proyecto desde cualquier sitio")

if BASH:
    # Sin ULTRACHAMBA_PYTHON: se prueba la eleccion real (.venv o python3).
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("ULTRACHAMBA_")}
    with tempfile.TemporaryDirectory() as otra:
        r = subprocess.run([BASH, str(RAIZ / "ciclo-diario.sh"), "--help"], cwd=otra,
                           env=entorno, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120)
        caso("lanzado desde otra carpeta (como cron) llega a dia.py y le pasa --help",
             "--rapido" in r.stdout, True, (r.stdout + r.stderr)[-1500:])
        caso("termina con 0, como el .bat", r.returncode, 0)

        enlace = Path(otra) / "ciclo"
        try:
            enlace.symlink_to(RAIZ / "ciclo-diario.sh")
        except OSError as ex:
            omitir("lanzado por un enlace simbolico", f"no se pudo crear: {ex}")
        else:
            r = subprocess.run([BASH, str(enlace), "--help"], cwd=otra, env=entorno,
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=120)
            caso("lanzado por un enlace simbolico (p. ej. en ~/bin) tambien llega",
                 "--rapido" in r.stdout, True, (r.stdout + r.stderr)[-1500:])
else:
    omitir("ciclo-diario.sh desde otra carpeta", "sin bash" if POSIX else "Windows")


# ---------------------------------------------------------------------------
print("\nagente-en-casa.sh arranca los dos y nunca deja uno suelto")

# Hace de python: apunta con que argumentos lo llamaron y su PID, y se queda
# esperando como el panel y el agente de verdad. FALLA_PRUEBA hace que uno de
# los dos se caiga al segundo, como un panel con el puerto ocupado.
PYTHON_FALSO = """#!/usr/bin/env bash
nombre=$(basename "$3" .py)
printf '%s\\n' "$@" > "$DIR_PRUEBA/$nombre.args"
echo $$ > "$DIR_PRUEBA/$nombre.tmp" && mv "$DIR_PRUEBA/$nombre.tmp" "$DIR_PRUEBA/$nombre.pid"
if [ "$nombre" = "${FALLA_PRUEBA:-}" ]; then sleep 0.5; exit 3; fi
exec sleep 60
"""


def agente_en_casa(carpeta: Path, **entorno_extra: str) -> subprocess.Popen:
    falso = carpeta / "python-falso"
    falso.write_text(PYTHON_FALSO)
    falso.chmod(0o755)
    entorno = {k: v for k, v in os.environ.items()
               if not k.startswith("ULTRACHAMBA_") and k != "FALLA_PRUEBA"}
    entorno.update(ULTRACHAMBA_PYTHON=str(falso), DIR_PRUEBA=str(carpeta), **entorno_extra)
    # Grupo propio: asi se le puede mandar Ctrl+C a todo junto, como la terminal.
    return subprocess.Popen([BASH, str(RAIZ / "agente-en-casa.sh")], env=entorno,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace",
                            start_new_session=True)


def terminar(p: subprocess.Popen) -> tuple[int | None, str]:
    """(codigo, salida) del guion; si no acaba en 10 s, lo mata y da None."""
    try:
        salida, _ = p.communicate(timeout=10)
        return p.returncode, salida
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        salida, _ = p.communicate()
        return None, salida
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)   # red de seguridad: nada suelto
        except (ProcessLookupError, PermissionError):
            pass


def pids(carpeta: Path) -> dict[str, int]:
    return {n: int((carpeta / f"{n}.pid").read_text())
            for n in ("servidor", "agente_local") if (carpeta / f"{n}.pid").exists()}


if BASH:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        p = agente_en_casa(d, ULTRACHAMBA_TOKEN="clave-de-prueba", ULTRACHAMBA_PUERTO="8811")
        arrancaron = esperar(lambda: len(pids(d)) == 2)
        caso("arranca el panel y el agente", arrancaron, True)
        if arrancaron:
            caso("el panel sale a la red, en el puerto pedido y con el token fijo",
                 (d / "servidor.args").read_text().splitlines(),
                 ["-X", "utf8", "app/servidor.py", "--host", "0.0.0.0",
                  "--puerto", "8811", "--token", "clave-de-prueba"])
            caso("el agente local arranca sin argumentos",
                 (d / "agente_local.args").read_text().splitlines(),
                 ["-X", "utf8", "app/agente_local.py"])
            p.send_signal(signal.SIGTERM)
        codigo, salida = terminar(p)
        caso("un kill al guion lo cierra con 143", codigo, 143, salida)
        caso("...y no deja ni el panel ni el agente corriendo",
             esperar(lambda: not any(vivo(x) for x in pids(d).values()), 5), True)
        caso("imprime la vista movil con el puerto pedido",
             "http://127.0.0.1:8811/movil" in salida, True, salida)

    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        p = agente_en_casa(d)
        arrancaron = esperar(lambda: len(pids(d)) == 2)
        if arrancaron:
            caso("sin token fijo no se pasa --token: el panel genera uno",
                 (d / "servidor.args").read_text().splitlines(),
                 ["-X", "utf8", "app/servidor.py", "--host", "0.0.0.0", "--puerto", "8800"])
            # Lo que hace la terminal con Ctrl+C: SIGINT a todo el grupo. Los
            # procesos en segundo plano de un guion lo ignoran; tiene que ser
            # el guion quien los apague.
            os.killpg(p.pid, signal.SIGINT)
        codigo, salida = terminar(p)
        caso("Ctrl+C lo cierra con 130", codigo, 130, salida)
        caso("...y apaga los dos aunque ellos ignoren el Ctrl+C",
             esperar(lambda: not any(vivo(x) for x in pids(d).values()), 5), True)

    for cae, sigue, frase in (("agente_local", "servidor", "El agente local se detuvo (codigo 3)"),
                              ("servidor", "agente_local", "El panel se detuvo (codigo 3)")):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            p = agente_en_casa(d, FALLA_PRUEBA=cae)
            codigo, salida = terminar(p)
            quien = "el agente" if cae == "agente_local" else "el panel"
            caso(f"si se cae {quien}, el guion termina con su codigo (3)", codigo, 3, salida)
            caso(f"...dice que {quien} se detuvo", frase in salida, True, salida)
            otro = pids(d).get(sigue)
            caso(f"...y apaga el otro ({sigue}) en vez de dejar medio agente",
                 otro is not None and esperar(lambda: not vivo(otro), 5), True)
else:
    omitir("agente-en-casa.sh", "sin bash" if POSIX else "Windows")


# ---------------------------------------------------------------------------
print("\nEl agente de casa encuentra Chrome")

viejos = {"CHROMES": agente_local.CHROMES, "CHROMES_FLATPAK": agente_local.CHROMES_FLATPAK}
try:
    with tempfile.TemporaryDirectory() as d:
        falso = Path(d) / "chrome.exe"
        falso.write_text("")
        agente_local.CHROMES = [str(Path(d) / "no-esta.exe"), "", str(falso)]
        caso("Windows: la primera de sus rutas que existe",
             agente_local.buscar_chrome(windows=True), str(falso))
        agente_local.CHROMES = [str(Path(d) / "no-esta.exe")]
        caso("Windows: si no hay ninguna, None", agente_local.buscar_chrome(windows=True), None)

    if POSIX:
        entorno_viejo = {k: os.environ.get(k) for k in ("PATH", "HOME")}
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "bin").mkdir()
            os.environ["PATH"] = str(d / "bin")
            os.environ["HOME"] = str(d / "casa")
            agente_local.CHROMES_FLATPAK = [
                str(d / "var/lib/flatpak/exports/bin/com.google.Chrome"),
                "~/.local/share/flatpak/exports/bin/com.google.Chrome"]

            def ejecutable(ruta: Path) -> Path:
                ruta.parent.mkdir(parents=True, exist_ok=True)
                ruta.write_text("#!/bin/sh\nexit 0\n")
                ruta.chmod(0o755)
                return ruta

            try:
                caso("Linux sin Chrome ni Chromium: None (ira al navegador por defecto)",
                     agente_local.buscar_chrome(windows=False), None)
                flatpak = ejecutable(d / "casa/.local/share/flatpak/exports/bin/com.google.Chrome")
                caso("el Chrome de Flatpak del usuario (el del Gestor de software de Mint)",
                     agente_local.buscar_chrome(windows=False), str(flatpak))
                chromium = ejecutable(d / "bin/chromium")
                caso("el Chromium del PATH gana al Flatpak",
                     agente_local.buscar_chrome(windows=False), str(chromium))
                chrome = ejecutable(d / "bin/google-chrome")
                caso("Google Chrome gana a Chromium: ahi suele estar la sesion",
                     agente_local.buscar_chrome(windows=False), str(chrome))
                chrome.chmod(0o644)
                chromium.chmod(0o644)
                caso("un archivo sin permiso de ejecucion no cuenta",
                     agente_local.buscar_chrome(windows=False), str(flatpak))
            finally:
                for k, v in entorno_viejo.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
    else:
        omitir("Chrome en Linux", "Windows")
finally:
    agente_local.CHROMES = viejos["CHROMES"]
    agente_local.CHROMES_FLATPAK = viejos["CHROMES_FLATPAK"]


# ---------------------------------------------------------------------------
print("\nY lo abre bien, sin abrir nada de verdad")

import webbrowser                                                    # noqa: E402

llamadas: list[tuple[list, dict]] = []


class PopenFalso:
    def __init__(self, args, **kw):
        llamadas.append((args, kw))


class PopenRoto:
    def __init__(self, args, **kw):
        raise OSError("permiso denegado")


abiertas: list[str] = []
originales = (subprocess.Popen, agente_local.buscar_chrome, webbrowser.open)
try:
    agente_local.buscar_chrome = lambda: "/opt/falso/chrome"
    subprocess.Popen = PopenFalso
    como = agente_local.abrir_en_chrome("https://www.occ.com.mx/empleo/1")
    caso("con Chrome: lo lanza con la URL y dice 'chrome'",
         (como, llamadas[-1][0] if llamadas else None),
         ("chrome", ["/opt/falso/chrome", "https://www.occ.com.mx/empleo/1"]))
    kw = llamadas[-1][1] if llamadas else {}
    if POSIX:
        caso("en Linux va en su propia sesion: sobrevive a cerrar la terminal del agente",
             kw.get("start_new_session"), True)
        caso("...y no escribe en esa terminal",
             (kw.get("stdout"), kw.get("stderr")), (subprocess.DEVNULL, subprocess.DEVNULL))
    else:
        caso("en Windows va desacoplado (DETACHED_PROCESS)",
             kw.get("creationflags"), getattr(subprocess, "DETACHED_PROCESS", 0))

    subprocess.Popen = PopenRoto
    caso("si Chrome no arranca lo dice, no finge que abrio",
         agente_local.abrir_en_chrome("https://x.example"),
         "error al lanzar Chrome: permiso denegado")

    agente_local.buscar_chrome = lambda: None
    webbrowser.open = lambda url, *a, **k: abiertas.append(url) or True
    caso("sin Chrome: el navegador por defecto (Firefox, en un Mint recien instalado)",
         (agente_local.abrir_en_chrome("https://y.example"), abiertas),
         ("navegador por defecto", ["https://y.example"]))
finally:
    subprocess.Popen, agente_local.buscar_chrome, webbrowser.open = originales


print(f"\n{TOTAL - len(FALLOS)}/{TOTAL} casos correctos"
      + (f" ({len(OMITIDOS)} omitidos)" if OMITIDOS else ""))
sys.exit(1 if FALLOS else 0)
