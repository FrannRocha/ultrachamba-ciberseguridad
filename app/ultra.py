"""
Lanzador de los ULTRAGENTES desde la terminal.

    python app/ultra.py                      # lista los agentes y su pregunta
    python app/ultra.py carrera              # tu plan de carrera, en Markdown
    python app/ultra.py mercado --json       # el informe en JSON
    python app/ultra.py todos --guardar      # los cinco, y deja los .md en
                                             # app/datos/ultragentes/

No salen a internet ni llaman a ningun modelo: leen la base que llena la
recoleccion (`python app/pipeline.py` o `python app/dia.py`). Ver
`app/ultragentes/__init__.py`.
"""
from __future__ import annotations

import argparse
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
    a = p.parse_args(argv)

    if not a.agente:
        print("ULTRAGENTES disponibles:\n")
        for f in ultragentes.listar():
            print(f"  {f['clave']:16} {f['pregunta']}")
            print(f"  {'':16} especialidad: {f['especialidad']}\n")
        print("Uso: python app/ultra.py <agente> [--json] [--guardar]  |  todos")
        return 0

    if a.agente == "todos":
        informes = ultragentes.ejecutar_todos()
    else:
        try:
            informes = [ultragentes.ejecutar(a.agente)]
        except KeyError as e:
            print(e.args[0])
            return 2

    for inf in informes:
        print(inf.a_json() if a.json else inf.a_markdown())
        if a.guardar:
            print(f"\n[guardado en {guardar(inf)}]\n", file=sys.stderr)
        if len(informes) > 1 and not a.json:
            print("\n" + "-" * 78 + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
