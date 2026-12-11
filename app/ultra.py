"""
Lanzador de los ULTRAGENTES desde la terminal.

    python app/ultra.py                      # lista los agentes y su pregunta
    python app/ultra.py carrera              # tu plan de carrera, en Markdown
    python app/ultra.py mercado --json       # el informe en JSON
    python app/ultra.py todos --guardar      # los seis, y deja los .md en
                                             # app/datos/ultragentes/
    python app/ultra.py elite                # que hace el 10% de arriba y
                                             # como vas tu frente a ellos
    python app/ultra.py elite --registrar    # ...y guarda la foto de hoy
                                             # (tu trayectoria: "¿voy bien?")
    python app/ultra.py interpretar          # Claude lee los seis y te dice
    python app/ultra.py interpretar --pregunta "¿SOC o GRC?"

Los seis agentes no salen a internet ni llaman a ningun modelo: leen la base
que llena la recoleccion (`python app/pipeline.py` o `python app/dia.py`).
`--registrar` es lo unico que escribe: una foto al dia en la tabla
`trayectoria`. `interpretar` es lo unico que SI sale: manda los seis informes
a la API de Claude (unos 0,10-0,35 USD por lectura) y comprueba cada cita que
devuelve.
Necesita `pip install -r requirements-opcional.txt` y una credencial
(`ant auth login`, o ANTHROPIC_API_KEY). Ver `app/ultragentes/interprete.py`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

import ultragentes                      # noqa: E402
from nucleo import DATOS                # noqa: E402

CARPETA = DATOS / "ultragentes"


def guardar(informe) -> Path:
    CARPETA.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA / f"{informe.agente}.md"
    ruta.write_text(informe.a_markdown(), encoding="utf-8")
    (CARPETA / f"{informe.agente}.json").write_text(informe.a_json(), encoding="utf-8")
    return ruta


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("agente", nargs="?", help="clave del agente, o 'todos'")
    p.add_argument("--json", action="store_true", help="imprime el informe en JSON")
    p.add_argument("--guardar", action="store_true",
                   help="guarda .md y .json en app/datos/ultragentes/")
    p.add_argument("--pregunta", default="",
                   help="con 'interpretar': una pregunta tuya para Claude")
    p.add_argument("--registrar", action="store_true",
                   help="con 'elite' (o 'todos'): guarda la foto de hoy en tu trayectoria")
    a = p.parse_args(argv)

    if a.agente == "interpretar":
        from ultragentes import interprete
        conf = interprete.configuracion()
        if not conf["paquete"]:
            print("Falta el cliente de Anthropic: pip install -r requirements-opcional.txt")
            return 2
        print(f"Claude ({conf['modelo']}) esta leyendo los seis informes; "
              "tarda uno o dos minutos...", file=sys.stderr)
        try:
            r = interprete.interpretar(a.pregunta)
        except interprete.ErrorInterprete as e:
            print(f"No se pudo interpretar: {e}")
            return 1
        print(json.dumps(r, ensure_ascii=False, indent=2) if a.json
              else interprete.a_markdown(r))
        print(f"\n[guardado en {interprete.ARCHIVO}]", file=sys.stderr)
        return 0

    if not a.agente:
        print("ULTRAGENTES disponibles:\n")
        for f in ultragentes.listar():
            print(f"  {f['clave']:16} {f['pregunta']}")
            print(f"  {'':16} especialidad: {f['especialidad']}\n")
        print("Uso: python app/ultra.py <agente> [--json] [--guardar]  |  todos")
        print("     python app/ultra.py interpretar [--pregunta \"...\"]   "
              "(Claude lee los seis; sale a la API)")
        print("     python app/ultra.py elite --registrar        "
              "(guarda tu foto de hoy: \"¿voy bien?\")")
        return 0

    if a.registrar and a.agente not in ("elite", "todos"):
        print("--registrar solo va con 'elite' (o 'todos'): es el agente que lleva "
              "tu trayectoria.")
        return 2
    opciones = {"registrar": True} if a.registrar else {}
    if a.agente == "todos":
        informes = ultragentes.ejecutar_todos(**opciones)
    else:
        try:
            informes = [ultragentes.ejecutar(a.agente, **opciones)]
        except KeyError as e:
            print(e.args[0])
            return 2
    if a.registrar:
        print("[foto de hoy guardada en la tabla trayectoria]", file=sys.stderr)

    for inf in informes:
        print(inf.a_json() if a.json else inf.a_markdown())
        if a.guardar:
            print(f"\n[guardado en {guardar(inf)}]\n", file=sys.stderr)
        if len(informes) > 1 and not a.json:
            print("\n" + "-" * 78 + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
