"""
Para quien escribe `pytest`: corre cada `app/test_*.py` en su propio proceso.

Los `app/test_*.py` son GUIONES (se lanzan con `python`, imprimen sus casos y
salen con 1 si alguno falla), no modulos de pytest: importados, ejecutarian
sus casos al recogerlos y harian `sys.exit`. Por eso `pytest.ini` limita la
busqueda a esta carpeta y aqui cada guion es un test.

    pytest            # todos los guiones, uno por test
    pytest -k elite   # solo el del 10%
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

import pruebas  # noqa: E402


@pytest.mark.parametrize("guion", pruebas.guiones(), ids=lambda g: g.stem)
def test_guion(guion: Path) -> None:
    codigo, salida, _ = pruebas.correr(guion)
    assert codigo == 0, f"{guion.name} salio con {codigo}:\n{salida[-6000:]}"
