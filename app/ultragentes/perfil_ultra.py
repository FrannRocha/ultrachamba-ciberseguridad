"""
Lo que los ULTRAGENTES leen de `perfil.py`, y nada mas.

Igual que el resto del proyecto: lo que no esta en el perfil no se supone.
Si `PLAN_CARRERA` no existe, se usan valores prudentes Y el agente lo dice.
"""
from __future__ import annotations

import re

from nucleo import normalizar, sin_acentos

from .base import familias_en
from .conocimiento import CERTIFICACIONES, FAMILIAS

PLAN_POR_DEFECTO = {
    "presupuesto_usd": 0,     # presupuesto cero: solo se planifica lo gratuito
    "horas_semana": 8,
    "meses": 12,
    "rol_objetivo": None,     # None = lo elige el ULTRAGENTE de Roles
    # Contra quien te mides: "promedio", "10%" o "1%". Con "10%" o "1%" el plan
    # reserva horas para producir pruebas (ver `practicas.RESERVA_HABITOS`).
    # Por defecto "10%": lo pidio el usuario el 9-dic-2026 ("comparame con el
    # 10% bueno, no con gente normal").
    "meta": "10%",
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


# Cuanto de una familia te da cada nivel de COMPETENCIAS. "basico" es la
# mitad: justo el umbral de base (`base.UMBRAL_BASE`), lo que ya puedes
# declarar pero no dominas. Antes contaba entero, y con "basico" en SIEM y en
# respuesta a incidentes un perfil real cubria el nucleo SOC completo: 1% en
# profundidad y un plan de Carrera sin nada que estudiar (11-dic-2026).
# "medio" o mas cuenta entero, como siempre; un nivel fuera de la escala de
# las bolsas tambien, como antes de esta regla.
DOMINIO_POR_NIVEL = {"basico": 0.5, "medio": 1.0, "avanzado": 1.0, "experto": 1.0}


def dominio_de_nivel(nivel) -> float:
    """0 con "ninguno" o vacio; si no, DOMINIO_POR_NIVEL (1 si no esta en la escala)."""
    n = sin_acentos(str(nivel or "")).strip().lower()
    if n in ("", "ninguno"):
        return 0.0
    return DOMINIO_POR_NIVEL.get(n, 1.0)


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


def dominio_declarado() -> dict[str, float]:
    """Familia -> dominio (0-1) segun el NIVEL con que declaras cada competencia."""
    try:
        from perfil import COMPETENCIAS
    except Exception:
        return {}
    dominio: dict[str, float] = {}
    for clave, valor in COMPETENCIAS.items():
        d = dominio_de_nivel(valor[0] if isinstance(valor, (tuple, list)) else valor)
        if d <= 0:
            continue
        for f in familias_en(normalizar(clave), FAMILIAS):
            dominio[f] = max(dominio.get(f, 0.0), d)
    return dominio


def familias_del_perfil() -> dict[str, float]:
    """Lo que tu perfil cubre de cada familia, de 0 a 1.

    Las competencias cuentan segun su nivel (`DOMINIO_POR_NIVEL`: "basico" es
    la mitad) y las certificaciones obtenidas, enteras. Si una familia sale de
    varias, vale la mayor. Solo salen las familias con algo declarado, asi que
    `f in familias_del_perfil()` sigue diciendo si la declaras, y
    `base.como_dominio` lo acepta tal cual.
    """
    dominio = dominio_declarado()
    texto = normalizar(" | ".join(certificaciones_obtenidas()))
    de_certs = set(familias_en(texto, FAMILIAS)) if texto else set()
    for clave in certs_que_ya_tienes():
        de_certs.update(CERTIFICACIONES[clave]["cubre"])
    for f in de_certs:
        dominio[f] = 1.0
    return dominio


_DOMINIO_DE_MUESTRA = re.compile(r"^https?://([\w-]+\.)*example\.(com|org|net)\b", re.I)


def _es_ejemplo(entrada) -> bool:
    """Las filas de muestra de la plantilla no cuentan como pruebas.

    La marca es la de toda la plantilla: un campo que EMPIEZA por "EJEMPLO"
    (en mayusculas), o una URL de un dominio reservado para ejemplos
    (example.com, RFC 2606) o con "tu-usuario". No basta con que la palabra
    aparezca: "un ejemplo de deteccion" en una nota real no es una muestra.
    """
    campos = [str(x or "").strip() for x in (entrada.values() if isinstance(entrada, dict)
                                              else entrada or ())]
    return any(c.startswith("EJEMPLO") or _DOMINIO_DE_MUESTRA.match(c)
               or "tu-usuario" in c for c in campos)


def pruebas_declaradas() -> list:
    """Las entradas de PRACTICAS en perfil.py, sin las de muestra."""
    try:
        from perfil import PRACTICAS
    except Exception:
        return []
    return [e for e in (PRACTICAS or []) if not _es_ejemplo(e)]


def ingles_declarado() -> str:
    """Lo que dice CANDIDATO["ingles"]: un dicho, no una prueba."""
    try:
        from perfil import CANDIDATO
    except Exception:
        return ""
    return str(CANDIDATO.get("ingles") or "")
