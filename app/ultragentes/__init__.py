"""
ULTRAGENTES: agentes ultra especializados de ULTRA CHAMBA.

Un ULTRAGENTE contesta UNA pregunta de tu carrera y la contesta midiendo tus
datos, no opinando. Cada uno entrega un `Informe` con titular, evidencia en
tablas, recomendaciones, lo que NO sabe y el metodo.

    mercado          ¿que habilidades pide el mercado y con que probabilidad?
    roles            ¿a que puesto de entrada apuntar?
    brechas          ¿que te falta y que te desbloquea cada cosa?
    certificaciones  ¿que certificacion da mas mercado por hora y por dolar?
    carrera          el plan por fases que orquesta a los cuatro anteriores
    elite            ¿que hace el 10% de arriba, y como vas tu frente a ellos?
                     (habla con carrera: lee su plan, y carrera reserva horas
                     para los habitos del 10% que te faltan)

Uso desde la terminal: `python app/ultra.py` (ver ese archivo).
Desde el panel: pestana "Ultragentes" (`/api/ultragentes`).
"""
from __future__ import annotations

from .base import Informe, Ultragente
from .brechas import UltragenteBrechas
from .carrera import UltragenteCarrera
from .certificaciones import UltragenteCertificaciones
from .elite import UltragenteElite
from .mercado import UltragenteMercado
from .roles import UltragenteRoles

# El orden es el de lectura recomendada: del diagnostico al plan, y del plan
# a "como vas" contra el 10% de arriba.
REGISTRO: dict[str, Ultragente] = {
    a.clave: a for a in (UltragenteMercado(), UltragenteRoles(),
                         UltragenteBrechas(), UltragenteCertificaciones(),
                         UltragenteCarrera(), UltragenteElite())
}


def listar() -> list[dict]:
    return [a.ficha() for a in REGISTRO.values()]


def ejecutar(clave: str, **opciones) -> Informe:
    if clave not in REGISTRO:
        raise KeyError(f"no existe el ULTRAGENTE '{clave}'. Hay: {', '.join(REGISTRO)}")
    return REGISTRO[clave].ejecutar(**opciones)


def ejecutar_todos(**opciones) -> list[Informe]:
    """Todos, sobre el MISMO corpus: se carga una vez y se reparte."""
    if opciones.get("vacantes") is None:
        from .base import cargar_vacantes
        opciones["vacantes"] = cargar_vacantes()
    return [a.ejecutar(**opciones) for a in REGISTRO.values()]


__all__ = ["REGISTRO", "Informe", "Ultragente", "ejecutar", "ejecutar_todos", "listar"]
