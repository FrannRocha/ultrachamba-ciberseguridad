"""
Las practicas del 10%: leer tus pruebas y decir en que escalon estas.

Lo comparten dos ULTRAGENTES: el del 10% (que te compara con ellos) y el de
Carrera (que reserva horas para los habitos que te faltan y elige tu pico
hacia el 1%). Vive aparte para que ninguno de los dos importe al otro: asi se
"hablan" con la misma regla, no con dos copias que se desincronizan.

LA REGLA DE PRUEBA. Cuenta lo que cualquiera puede abrir: una URL y una
fecha. Lo que declaras sin URL se lista como "dicho, sin prueba" y no sube de
escalon. No es desconfianza: es lo que hara el reclutador. El agente no abre
las URL (no sale a internet): que la prueba diga lo que dices es tu
responsabilidad, como todo lo de perfil.py.

La escalera y lo que vale cada tipo de prueba estan en
`conocimiento.PRACTICAS_10`, con sus fuentes y lo que es criterio.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime

from nucleo import normalizar, tiene_termino

from .base import como_dominio
from .conocimiento import (CERTIFICACIONES, CERTS_AVANZADAS, FOCO_1_COMPLEMENTO,
                           FOCO_10, PICO_POR_ROL, PRACTICAS_10, PRACTICAS_COMUNES,
                           ROLES)

ESCALONES = ("90%", "10%", "1%")
ARRIBA = ("10%", "1%")
VENTANA_1 = 730        # un pico de 1% vale dos anos; despues hay que renovarlo

# Cuanto de tus horas de estudio se reserva para los habitos del 10%, segun la
# meta de PLAN_CARRERA. CRITERIO, dicho como tal: producir pruebas lleva
# tiempo, y sin reserva el plan de cursos se comia todas las horas -- que es
# justo lo que hace el 90%: consumir cursos y no producir nada.
RESERVA_HABITOS = {"promedio": 0.0, "10%": 0.25, "1%": 0.40}
META_POR_DEFECTO = "10%"

_TOP = re.compile(r"top\s*(\d+(?:[.,]\d+)?)\s*%")


@dataclass
class Prueba:
    practica: str
    tipo: str
    fecha: date | None
    url: str
    nota: str = ""
    escalon: str = "90%"        # lo que vale esta prueba
    problema: str = ""          # por que no cuenta, si no cuenta
    origen: str = "PRACTICAS"   # de que parte de perfil.py sale


def _fecha(texto) -> date | None:
    if isinstance(texto, date):
        return texto
    try:
        return datetime.strptime(str(texto or "")[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def escalon_de_percentil(nota: str) -> str | None:
    """'Top 7% en TryHackMe' -> '10%'. None si la nota no trae un 'Top N%'."""
    m = _TOP.search(normalizar(nota or ""))
    if not m:
        return None
    n = float(m.group(1).replace(",", "."))
    if n <= 1:
        return "1%"
    if n <= 10:
        return "10%"
    return "90%"


def leer_pruebas(crudas, hoy: date | None = None) -> list[Prueba]:
    """Valida cada entrada de PRACTICAS (perfil.py) y le pone su escalon.

    Una entrada es (practica, tipo, fecha, url, nota) o un dict con esas
    claves. Las que no valen no se tiran: se devuelven con su `problema`,
    para que el informe diga por que no cuentan.
    """
    hoy = hoy or date.today()
    salida = []
    for e in crudas or []:
        if isinstance(e, dict):
            e = (e.get("practica"), e.get("tipo"), e.get("fecha"), e.get("url"),
                 e.get("nota", ""))
        practica, tipo, fecha, url, nota = (list(e) + [""] * 5)[:5]
        p = Prueba(str(practica or "").strip().lower(), str(tipo or "").strip().lower(),
                   _fecha(fecha), str(url or "").strip(), str(nota or "").strip())
        conf = PRACTICAS_10.get(p.practica)
        if conf is None or not conf["tipos"]:
            p.problema = f"practica desconocida '{p.practica}'"
        elif p.tipo not in conf["tipos"]:
            p.problema = (f"el tipo '{p.tipo}' no existe en {p.practica} (valen: "
                          + ", ".join(conf["tipos"]) + ")")
        elif not p.url.lower().startswith(("http://", "https://")):
            p.problema = "sin URL: dicho, sin prueba"
        elif p.fecha is None:
            p.problema = "sin fecha AAAA-MM-DD"
        elif p.fecha > hoy:
            p.problema = "fecha en el futuro"
        else:
            valor = conf["tipos"][p.tipo]
            if valor is None:           # percentil: el escalon lo da la plataforma
                esc = escalon_de_percentil(p.nota)
                if esc is None:
                    p.problema = "percentil sin 'Top N%' en la nota"
                else:
                    p.escalon = esc
            else:
                p.escalon = f"{valor}%"
        salida.append(p)
    return salida


def pruebas_de_certificaciones(nombres: list[str]) -> list[Prueba]:
    """Las certificaciones OBTENIDAS de perfil.py, como pruebas.

    Cuentan sin URL porque perfil.py ya exige poner alli solo las que tienes
    (las pendientes van aparte, con su estado). No llevan fecha y no caducan:
    una certificacion vencida se quita de alli.
    """
    salida = []
    for nombre in nombres or []:
        t = normalizar(nombre)
        clave = next((k for k, c in CERTIFICACIONES.items()
                      if any(tiene_termino(t, m) for m in c["menciones"])), None)
        avanzada = (any(tiene_termino(t, m) for m in CERTS_AVANZADAS)
                    or (clave is not None and CERTIFICACIONES[clave].get("nivel")
                        in ("medium", "advanced")))
        salida.append(Prueba("certificar", "cert-avanzada" if avanzada else "cert-entrada",
                             None, "", nombre, "1%" if avanzada else "10%",
                             origen="CERTIFICACIONES"))
    return salida


def _vigente(p: Prueba, dias: int, hoy: date) -> bool:
    return p.fecha is None or (hoy - p.fecha).days <= dias


def _foco(rol: str, tienes) -> dict:
    """Profundidad en el rol: cuanto de su nucleo y su complemento cubres.

    Suma tu DOMINIO de cada familia (0-1), no si la declaras: una familia en
    "basico" cuenta la mitad (`perfil_ultra.DOMINIO_POR_NIVEL`), igual que en
    el "Nucleo del rol" de Carrera. Antes una familia contaba entera desde el
    50%, y "basico" en todo el nucleo daba el 1%.
    """
    r = ROLES[rol]
    d = como_dominio(tienes)
    nucleo = list(r["nucleo"])
    comp = [f for f in r["complemento"] if f not in nucleo]

    def parte(f: str) -> float:
        return min(1.0, max(0.0, d.get(f, 0.0)))

    cn = sum(parte(f) for f in nucleo) / len(nucleo) if nucleo else 0.0
    cc = sum(parte(f) for f in comp) / len(comp) if comp else 1.0
    if cn >= 1 - 1e-9 and cc >= FOCO_1_COMPLEMENTO - 1e-9:
        escalon = "1%"
    elif cn >= FOCO_10 - 1e-9:
        escalon = "10%"
    else:
        escalon = "90%"
    return {"escalon": escalon, "nucleo": cn, "complemento": cc,
            "faltan": [f for f in nucleo if parte(f) < 1 - 1e-9],
            "a_medias": [f for f in nucleo if 0 < parte(f) < 1 - 1e-9],
            "n10": 0, "minimo_10": 0, "n1": 0, "ventana_10": 0,
            "pruebas": [], "sin_valor": [], "caducadas": []}


def evaluar(pruebas: list[Prueba], rol: str, tienes, hoy: date | None = None) -> dict:
    """Por practica: escalon, pruebas vigentes y las que no cuentan.

      1%   al menos una prueba de 1% de los ultimos dos anos Y la
           regularidad del 10% (las del 1% recientes cuentan para ella);
      10%  la regularidad del 10% (`minimo_10` pruebas en `ventana_10`
           dias), o un 1% sin actividad reciente;
      90%  lo demas.
    """
    hoy = hoy or date.today()
    ev: dict[str, dict] = {}
    for clave, conf in PRACTICAS_10.items():
        if clave == "foco":
            ev[clave] = _foco(rol, tienes)
            continue
        propias = [p for p in pruebas if p.practica == clave]
        validas = [p for p in propias if not p.problema]
        n10 = sum(1 for p in validas
                  if p.escalon in ARRIBA and _vigente(p, conf["ventana_10"], hoy))
        n1 = sum(1 for p in validas if p.escalon == "1%" and _vigente(p, VENTANA_1, hoy))
        caducadas = [p for p in validas if p.escalon in ARRIBA
                     and not _vigente(p, conf["ventana_10"], hoy)
                     and not (p.escalon == "1%" and _vigente(p, VENTANA_1, hoy))]
        if n1 and n10 >= conf["minimo_10"]:
            escalon = "1%"
        elif n1 or n10 >= conf["minimo_10"]:
            escalon = "10%"
        else:
            escalon = "90%"
        ev[clave] = {"escalon": escalon, "n10": n10, "minimo_10": conf["minimo_10"],
                     "n1": n1, "ventana_10": conf["ventana_10"], "pruebas": validas,
                     "sin_valor": [p for p in propias if p.problema],
                     "caducadas": caducadas}
    return ev


def practicas_del_rol(rol: str) -> list[str]:
    """Las que definen al 10% de un rol: sus tres de pico y las comunes."""
    salida = list(PICO_POR_ROL.get(rol, []))
    salida += [p for p in PRACTICAS_COMUNES if p not in salida]
    return salida


def resumen(ev: dict, rol: str) -> dict:
    """Donde estas en tu rol.

    Estas en el 10% de tu rol cuando tienes escalon 10% (o mas) en TODAS las
    practicas que lo definen; en el 1%, cuando ademas tienes un pico de 1% en
    una de las de pico del rol. Es la rubrica, no un percentil medido.
    """
    del_rol = practicas_del_rol(rol)
    en_10 = [p for p in del_rol if ev[p]["escalon"] in ARRIBA]
    en_1 = [p for p in PRACTICAS_10 if ev[p]["escalon"] == "1%"]
    pico_en_1 = [p for p in PICO_POR_ROL.get(rol, []) if ev[p]["escalon"] == "1%"]
    if len(en_10) == len(del_rol):
        estas = "1%" if pico_en_1 else "10%"
    else:
        estas = "90%"
    return {"practicas_rol": del_rol, "en_10": en_10, "en_1": en_1,
            "total_rol": len(del_rol), "estas_en": estas,
            "faltan": [p for p in del_rol if p not in en_10]}


def elegir_pico(ev: dict, rol: str) -> str:
    """La practica de pico del rol mas cerca del 1%.

    La que ya esta en 1%; si no, la primera que ya esta en 10%; si no, la que
    mas avance lleva hacia su minimo; a igualdad, el orden del rol.
    """
    candidatas = PICO_POR_ROL.get(rol) or ["practicar"]
    for esc in ("1%", "10%"):
        for p in candidatas:
            if ev[p]["escalon"] == esc:
                return p

    def avance(p):
        e = ev[p]
        return e["n10"] / e["minimo_10"] if e.get("minimo_10") else 0.0
    return max(candidatas, key=lambda p: (avance(p), -candidatas.index(p)))


# ------------------------------------------------------------------ recursos --
# DONDE se hace cada habito gratis: las entradas del catalogo de cursos
# (`datos_cursos.CATALOGO`) que declaran `practicas`. Sin esto el habito decia
# "haz laboratorios" y el usuario tenia que salir a buscar donde; ahora cita
# el sitio, su nivel, lo que cuesta y la URL comprobada.
_NIVELES = ("entry", "medium", "advanced")


def _descartados() -> set[str]:
    """Ids que el usuario descarto o que la verificacion dio por cerrados.

    Lo que no esta en la base (catalogo sin cargar, o una entrada nueva) NO
    cuenta como descartado: no estar cargado no es haber dicho que no.
    """
    try:
        from almacen import conexion
        with conexion() as con:
            return {f[0] for f in con.execute(
                "SELECT id FROM cursos WHERE descartado_motivo IS NOT NULL "
                "OR ver_estado = 'cerrada' OR convocatoria = 'cerrada' "
                "OR (estado_revision IS NOT NULL AND estado_revision != 'aceptado')")}
    except Exception:          # sin base, o sin tabla: se usa el catalogo entero
        return set()


def recursos(practica: str, rol: str | None = None, limite: int = 3) -> list[dict]:
    """Donde practicar esto SIN PAGAR, primero lo especifico de tu rol.

    Orden: lo de tu rol antes que lo general; lo gratis del todo antes que lo
    que tiene examen o certificado de pago (para practicar no hace falta); y lo
    de entrada antes que lo de nivel medio. Las becas no entran: no son gratis
    hasta que te las aprueban.
    """
    import cursos
    from datos_cursos import CATALOGO

    fuera = _descartados()
    elegidos = []
    for c in CATALOGO:
        if practica not in (c.get("practicas") or ()):
            continue
        if c.get("roles") and rol not in c["roles"]:
            continue
        if (c.get("gratis") or "") not in ("total", "examen-pago"):
            continue
        if cursos.identificador(c["nombre"], c.get("institucion", "")) in fuera:
            continue
        elegidos.append(c)
    nivel = {n: i for i, n in enumerate(_NIVELES)}
    elegidos.sort(key=lambda c: (not c.get("roles"), c.get("gratis") != "total",
                                 nivel.get(c.get("nivel") or "entry", 0), c["nombre"]))
    return [{"nombre": c["nombre"], "institucion": c.get("institucion") or "",
             "url": c.get("url") or "", "nivel": c.get("nivel") or "entry",
             "gratis": c.get("gratis"),
             "coste": ("gratis" if c.get("gratis") == "total"
                       else "practicar es gratis; " + (c.get("costo_examen")
                                                       or "el certificado se paga")),
             "comprobado": c.get("comprobado") or ""}
            for c in elegidos[:limite]]


def donde_texto(lista: list[dict], cuantos: int = 3) -> str:
    """'LetsDefend (gratis, entry) · CyberDefenders (gratis, medium)' para una tabla."""
    if not lista:
        return "-"
    return " · ".join(f"{r['nombre'].split(' — ')[0]} "
                      f"({'gratis' if r['gratis'] == 'total' else 'practica gratis'}, "
                      f"{r['nivel']})" for r in lista[:cuantos])


def habitos(ev: dict, rol: str, meta: str, horas_semana: float) -> tuple[list[dict], float]:
    """Los habitos del 10% que te faltan, en orden, dentro de la reserva.

    Devuelve (habitos, horas por semana que usan). Primero el pico si la meta
    es el 1%; despues las practicas del rol y luego las demas. Certificar y
    la profundidad en el rol no son habitos: los cierra el plan de estudio.
    """
    if meta not in RESERVA_HABITOS:
        meta = META_POR_DEFECTO
    reserva = RESERVA_HABITOS[meta] * max(float(horas_semana or 0), 0.0)
    if reserva <= 0:
        return [], 0.0
    pico = elegir_pico(ev, rol)
    del_rol = practicas_del_rol(rol)
    orden = ([pico] if meta == "1%" else []) + del_rol + list(PRACTICAS_10)
    vistos: set[str] = set()
    salida, usadas = [], 0.0
    for clave in orden:
        if clave in vistos:
            continue
        vistos.add(clave)
        conf = PRACTICAS_10[clave]
        h = float(conf["horas_semana"])
        if h <= 0:
            continue
        esc = ev[clave]["escalon"]
        if esc == "90%":
            hacia = "10%"
        elif meta == "1%" and clave == pico and esc == "10%":
            hacia = "1%"
        else:
            continue
        if usadas + h > reserva + 1e-9:
            continue
        salida.append({"practica": clave, "nombre": conf["nombre"], "horas_semana": h,
                       "hoy": esc, "hacia": hacia,
                       "meta_texto": conf["hace_el_1"] if hacia == "1%" else conf["hace_el_10"],
                       "primer_paso": conf["primer_paso"], "es_pico": clave == pico,
                       "del_rol": clave in del_rol, "recursos": recursos(clave, rol)})
        usadas += h
    return salida, usadas
