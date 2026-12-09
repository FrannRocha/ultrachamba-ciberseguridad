"""
Lo que comparten todos los ULTRAGENTES: el informe, la estadistica y el corpus.

QUE ES UN ULTRAGENTE. Un agente ultra especializado: contesta UNA pregunta y la
contesta bien. No opina de todo; sabe una cosa, la mide sobre tus datos y
entrega un informe con el mismo esqueleto que el resto del proyecto:

  - un TITULAR: la respuesta en una frase;
  - SECCIONES con la evidencia (tablas, no adjetivos);
  - RECOMENDACIONES accionables, cada una con su porque;
  - ADVERTENCIAS: lo que el agente NO sabe. Una muestra de 12 vacantes no
    permite hablar de "tendencias", y el agente lo dice en vez de disimularlo;
  - METODO: como se calculo, para que se pueda auditar.

No llaman a ningun modelo de lenguaje y no salen a internet: cuentan sobre la
base SQLite que ya llena la recoleccion. Es deliberado. Un plan de carrera que
dice "Splunk lo pide el 18% de tus vacantes" tiene que poder demostrarse con
una consulta, no con la confianza de quien lo escribio.
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta

from nucleo import ahora_iso, normalizar, tiene_termino


# ---------------------------------------------------------------------------
# EL INFORME
# ---------------------------------------------------------------------------
@dataclass
class Seccion:
    titulo: str
    texto: str = ""
    columnas: list[str] = field(default_factory=list)
    filas: list[list] = field(default_factory=list)


@dataclass
class Informe:
    agente: str
    nombre: str
    pregunta: str
    titular: str = ""
    secciones: list[Seccion] = field(default_factory=list)
    recomendaciones: list[str] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)
    metodo: str = ""
    datos: dict = field(default_factory=dict)   # lo crudo, para el panel y otros agentes
    generado: str = field(default_factory=ahora_iso)

    def seccion(self, titulo: str, texto: str = "", columnas=None, filas=None) -> Seccion:
        s = Seccion(titulo, texto, list(columnas or []), [list(f) for f in (filas or [])])
        self.secciones.append(s)
        return s

    def a_dict(self) -> dict:
        """Siempre serializable: los conjuntos y fechas pasan a listas y texto."""
        return json.loads(self.a_json())

    def a_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2,
                          default=lambda o: sorted(o) if isinstance(o, set) else str(o))

    def a_markdown(self) -> str:
        """El informe en Markdown: para la terminal, Obsidian o un correo."""
        lineas = [f"# {self.nombre}", "", f"> **Pregunta:** {self.pregunta}", ""]
        if self.titular:
            lineas += [f"**{self.titular}**", ""]
        for s in self.secciones:
            lineas += [f"## {s.titulo}", ""]
            if s.texto:
                lineas += [s.texto, ""]
            if s.columnas and s.filas:
                lineas.append("| " + " | ".join(s.columnas) + " |")
                lineas.append("|" + "|".join("---" for _ in s.columnas) + "|")
                for f in s.filas:
                    celdas = [str(c).replace("|", "/").replace("\n", " ") for c in f]
                    lineas.append("| " + " | ".join(celdas) + " |")
                lineas.append("")
        if self.recomendaciones:
            lineas += ["## Recomendaciones", ""]
            lineas += [f"{i}. {r}" for i, r in enumerate(self.recomendaciones, 1)]
            lineas.append("")
        if self.advertencias:
            lineas += ["## Lo que este agente NO sabe", ""]
            lineas += [f"- {a}" for a in self.advertencias]
            lineas.append("")
        if self.metodo:
            lineas += ["## Metodo", "", self.metodo, ""]
        lineas.append(f"_Generado {self.generado[:16].replace('T', ' ')} por el "
                      f"ULTRAGENTE `{self.agente}`._")
        return "\n".join(lineas)


class Ultragente:
    """Base de todos los agentes. Cada uno define su clave y su pregunta."""

    clave: str = ""
    nombre: str = ""
    pregunta: str = ""
    especialidad: str = ""

    def informe(self) -> Informe:
        return Informe(agente=self.clave, nombre=self.nombre, pregunta=self.pregunta)

    def ejecutar(self, **opciones) -> Informe:   # pragma: no cover - abstracto
        raise NotImplementedError

    def ficha(self) -> dict:
        return {"clave": self.clave, "nombre": self.nombre,
                "pregunta": self.pregunta, "especialidad": self.especialidad}


# ---------------------------------------------------------------------------
# ESTADISTICA
#
# Por que un intervalo y no un porcentaje a secas. "Python lo pide el 40%"
# sobre 10 vacantes y sobre 1.000 no significan lo mismo: con 10, el valor real
# puede estar entre el 17% y el 69%. El intervalo de Wilson lo dice sin pedir
# supuestos raros y se porta bien con muestras chicas y con 0% o 100%, justo
# los casos en que el intervalo "de libro" (p +- 1.96*sqrt(p(1-p)/n)) se rompe.
# ---------------------------------------------------------------------------
Z95 = 1.959964


def wilson(exitos: int, n: int, z: float = Z95) -> tuple[float, float, float]:
    """(proporcion, limite inferior, limite superior) con el intervalo de Wilson."""
    if n <= 0:
        return 0.0, 0.0, 1.0
    p = exitos / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, centro - margen), min(1.0, centro + margen)


def comparar_proporciones(x1: int, n1: int, x2: int, n2: int) -> float | None:
    """Estadistico z de dos proporciones (reciente vs anterior). None si no se puede."""
    if n1 <= 0 or n2 <= 0:
        return None
    p = (x1 + x2) / (n1 + n2)
    if p in (0.0, 1.0):
        return 0.0
    ee = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return (x1 / n1 - x2 / n2) / ee if ee else None


def pct(x: float, decimales: int = 0) -> str:
    return f"{100 * x:.{decimales}f}%"


# ---------------------------------------------------------------------------
# DETECCION DE FAMILIAS EN UN TEXTO
# ---------------------------------------------------------------------------
def familias_en(texto_n: str, familias: dict[str, dict]) -> set[str]:
    """Las familias de habilidades que un texto (ya normalizado) menciona."""
    return {clave for clave, f in familias.items()
            if any(tiene_termino(texto_n, t) for t in f["terminos"])}


def texto_de_vacante(v: dict) -> str:
    return normalizar(f"{v.get('titulo') or ''} {v.get('descripcion') or ''}")


# ---------------------------------------------------------------------------
# EL CORPUS: las vacantes contra las que se mide todo
# ---------------------------------------------------------------------------
AREAS_DEL_MERCADO = ("ciberseguridad", "ciber-ia", "ia")
NIVELES_DE_ENTRADA = ("practicas", "junior")
MINIMO_SEGMENTO = 30      # por debajo, el segmento se amplia y se avisa
DIAS_DE_MERCADO = 180     # lo de hace mas de medio ano ya no es "el mercado"


def _fecha(v: dict) -> date | None:
    for k in ("primera_vez", "publicado"):
        bruto = str(v.get(k) or "")[:10]
        try:
            return datetime.strptime(bruto, "%Y-%m-%d").date()
        except ValueError:
            continue
    return None


def cargar_vacantes(dias: int = DIAS_DE_MERCADO) -> list[dict]:
    """Las vacantes de ciberseguridad e IA vistas en los ultimos `dias`."""
    from almacen import conexion
    desde = (date.today() - timedelta(days=dias)).isoformat()
    marcas = ",".join("?" * len(AREAS_DEL_MERCADO))
    with conexion() as con:
        filas = con.execute(
            f"""SELECT id, titulo, empresa, ubicacion, descripcion, publicado,
                       primera_vez, ultima_vez, nivel, area, modalidad,
                       elegible_mx, ver_estado
                FROM vacantes
                WHERE area IN ({marcas})
                  AND COALESCE(primera_vez, publicado, '') >= ?""",
            (*AREAS_DEL_MERCADO, desde)).fetchall()
    return [dict(f) for f in filas]


@dataclass
class Corpus:
    """Las vacantes elegidas para medir, y por que esas."""
    vacantes: list[dict]
    segmento: str
    ampliado: bool = False
    total_disponible: int = 0

    @property
    def n(self) -> int:
        return len(self.vacantes)


def elegir_segmento(todas: list[dict], minimo: int = MINIMO_SEGMENTO) -> Corpus:
    """Tu segmento: entrada (practicas/junior) y abierto a Mexico.

    Si es demasiado chico para medir, se amplia por pasos y el corpus lo
    recuerda (`ampliado`), para que cada agente lo avise en vez de presentar
    una muestra de cinco vacantes como "lo que pide el mercado".
    """
    def abierto_a_mx(v):
        return bool(v.get("elegible_mx")) or "mexico" in normalizar(v.get("ubicacion") or "")

    pasos = [
        ("practicas y junior abiertas a Mexico",
         [v for v in todas if v.get("nivel") in NIVELES_DE_ENTRADA and abierto_a_mx(v)]),
        ("practicas y junior (cualquier ubicacion)",
         [v for v in todas if v.get("nivel") in NIVELES_DE_ENTRADA]),
        ("todo ciberseguridad e IA abierto a Mexico",
         [v for v in todas if abierto_a_mx(v)]),
        ("todo ciberseguridad e IA de la base", todas),
    ]
    for i, (nombre, lista) in enumerate(pasos):
        if len(lista) >= minimo or i == len(pasos) - 1:
            return Corpus(lista, nombre, ampliado=i > 0, total_disponible=len(todas))
    return Corpus([], "vacio", total_disponible=len(todas))   # pragma: no cover


def corpus_por_defecto(vacantes: list[dict] | None = None) -> Corpus:
    """El corpus de tu segmento. `vacantes` permite inyectar datos en las pruebas."""
    todas = cargar_vacantes() if vacantes is None else vacantes
    return elegir_segmento(todas)


def particion_temporal(vacantes: list[dict], dias_recientes: int = 30,
                       hoy: date | None = None) -> tuple[list[dict], list[dict]]:
    """(recientes, anteriores) por fecha de primera vista."""
    hoy = hoy or date.today()
    corte = hoy - timedelta(days=dias_recientes)
    recientes, anteriores = [], []
    for v in vacantes:
        f = _fecha(v)
        if f is None:
            continue
        (recientes if f >= corte else anteriores).append(v)
    return recientes, anteriores
