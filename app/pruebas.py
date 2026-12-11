"""
Corre TODAS las pruebas (los `app/test_*.py`) y dice cuales fallan.

Un comando en vez de diez, el mismo en Windows y en Linux, y el que usa la CI
de GitHub (`.github/workflows/pruebas.yml`). Cada guion corre en su propio
proceso, como si lo lanzaras a mano: una prueba que cambia `almacen.BD` o un
global no puede contaminar a la siguiente.

    python app/pruebas.py              # todas
    python app/pruebas.py elite serv   # solo las que contienen esos textos
    python app/pruebas.py -v           # con la salida completa de cada una

Sale con 1 si alguna falla (y ensena su salida), con 0 si todas pasan.
`pytest` tambien funciona: `tests/test_guiones.py` usa este mismo modulo.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
TIEMPO_MAX = 600          # segundos por guion; hoy el mas lento tarda ~2


def guiones(filtros: list[str] | tuple[str, ...] = ()) -> list[Path]:
    """Los `test_*.py` de app/, en orden; con filtros, los que contienen alguno."""
    todos = sorted(RAIZ.glob("test_*.py"))
    return [g for g in todos if not filtros or any(f in g.stem for f in filtros)]


def correr(guion: Path, tiempo_max: int = TIEMPO_MAX) -> tuple[int, str, float]:
    """(codigo de salida, salida, segundos). -1 si se paso de tiempo."""
    # UTF-8 a la fuerza: en Windows la consola por defecto (cp1252) revienta
    # con los acentos y las flechas que imprimen las pruebas.
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    inicio = time.monotonic()
    try:
        r = subprocess.run([sys.executable, str(guion)], cwd=RAIZ.parent,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=entorno, timeout=tiempo_max)
        codigo, salida = r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired as e:
        parcial = e.stdout or b""
        if isinstance(parcial, bytes):
            parcial = parcial.decode("utf-8", "replace")
        codigo, salida = -1, f"(se paso de {tiempo_max} s)\n{parcial}"
    return codigo, salida, time.monotonic() - inicio


def _ultima_linea(salida: str) -> str:
    lineas = [x.strip() for x in salida.strip().splitlines() if x.strip()]
    return lineas[-1] if lineas else ""


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args = list(sys.argv[1:] if argv is None else argv)
    detalle = "-v" in args
    filtros = [a for a in args if not a.startswith("-")]
    lista = guiones(filtros)
    if not lista:
        print(f"Ninguna prueba contiene {filtros}. Hay: "
              + ", ".join(g.stem for g in guiones()))
        return 2

    print(f"{len(lista)} guiones de prueba con {sys.executable} "
          f"(Python {sys.version.split()[0]})\n")
    fallidas: list[tuple[Path, str]] = []
    total = 0.0
    for g in lista:
        codigo, salida, segundos = correr(g)
        total += segundos
        marca = "ok   " if codigo == 0 else "FALLO"
        print(f"  {marca} {g.name:<22} {segundos:5.1f} s  {_ultima_linea(salida)[:72]}",
              flush=True)
        if codigo != 0:
            fallidas.append((g, salida))
        elif detalle:
            print("\n".join("        " + x for x in salida.rstrip().splitlines()) + "\n")

    for g, salida in fallidas:
        print(f"\n{'=' * 72}\n{g.name} (salida completa)\n{'=' * 72}\n{salida.rstrip()}")
    print(f"\n{len(lista) - len(fallidas)}/{len(lista)} guiones pasan en {total:.1f} s")
    if fallidas:
        print("Fallan: " + ", ".join(g.name for g, _ in fallidas))
    return 1 if fallidas else 0


if __name__ == "__main__":
    sys.exit(main())
