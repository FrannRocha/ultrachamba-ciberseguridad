"""
Lo que los ULTRAGENTES leen de `perfil.py`, y nada mas.

Igual que el resto del proyecto: lo que no esta en el perfil no se supone.
Si `PLAN_CARRERA` no existe, se usan valores prudentes Y el agente lo dice.
"""
from __future__ import annotations

from nucleo import normalizar

from .base import familias_en
from .conocimiento import CERTIFICACIONES, FAMILIAS

PLAN_POR_DEFECTO = {
    "presupuesto_usd": 0,     # presupuesto cero: solo se planifica lo gratuito
    "horas_semana": 8,
    "meses": 12,
    "rol_objetivo": None,     # None = lo elige el ULTRAGENTE de Roles
}


def plan_carrera() -> tuple[dict, bool]:
    """(configuracion del plan, si viene del perfil o son valores por defecto)."""
    try:
        import perfil
        propio = getattr(perfil, "PLAN_CARRERA", None)
    except Exception:
        propio = None
    if not isinstance(propio, dict):
        return dict(PLAN_POR_DEFECTO), False
    return {**PLAN_POR_DEFECTO, **{k: v for k, v in propio.items() if v is not None
                                   or k == "rol_objetivo"}}, True


def competencias_declaradas() -> list[str]:
    try:
        from perfil import COMPETENCIAS
    except Exception:
        return []
    return [clave for clave, valor in COMPETENCIAS.items()
            if (valor[0] or "").lower() not in ("", "ninguno")]


def certificaciones_obtenidas() -> list[str]:
    try:
        from perfil import CERTIFICACIONES as CERTS_PERFIL
    except Exception:
        return []
    return [n for n, _area in CERTS_PERFIL.get("obtenidas", [])
            if not str(n).upper().startswith("EJEMPLO")]


def certs_que_ya_tienes() -> set[str]:
    """Claves de `conocimiento.CERTIFICACIONES` que tu perfil dice obtenidas."""
    obtenidas = normalizar(" | ".join(certificaciones_obtenidas()))
    if not obtenidas:
        return set()
    from nucleo import tiene_termino
    return {clave for clave, c in CERTIFICACIONES.items()
            if any(tiene_termino(obtenidas, m) for m in c["menciones"])}


def familias_del_perfil() -> set[str]:
    """Las familias que tu perfil ya cubre: competencias declaradas + certificaciones."""
    texto = normalizar(" | ".join(competencias_declaradas() + certificaciones_obtenidas()))
    fams = familias_en(texto, FAMILIAS) if texto else set()
    for clave in certs_que_ya_tienes():
        fams.update(CERTIFICACIONES[clave]["cubre"])
    return fams
