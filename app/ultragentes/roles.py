"""
ULTRAGENTE de Roles: ¿a que puesto de entrada apuntar?

Cruza dos cosas que se miden por separado: cuanta DEMANDA tiene cada rol en tu
segmento (por el titulo del anuncio, que es donde la empresa dice lo que
busca) y cuanto de su NUCLEO ya cubres (las familias sin las que no pasas la
entrevista tecnica). Un rol con mucha demanda y cero encaje es una apuesta
larga; uno con encaje alto y poca demanda es una puerta estrecha.
"""
from __future__ import annotations

from nucleo import normalizar, tiene_termino

from .base import Ultragente, como_dominio, corpus_por_defecto, pct, wilson
from .conocimiento import FAMILIAS, ROLES
from .perfil_ultra import familias_del_perfil

# Peso del encaje frente a la demanda en la nota del rol. Con 0,5 un rol con
# la mitad de demanda pero el doble de encaje empata: se prefiere no mandar a
# nadie a un rol que pide todo lo que no tiene solo porque es popular.
PESO_ENCAJE = 0.5


def roles_de(titulo: str) -> set[str]:
    t = normalizar(titulo or "")
    return {clave for clave, r in ROLES.items()
            if any(tiene_termino(t, p) for p in r["titulos"])}


def medir_roles(vacantes: list[dict], tienes) -> list[dict]:
    """Demanda y encaje de cada rol. `tienes`: conjunto o dominio {familia: 0-1}.

    El encaje suma tu dominio de cada familia del nucleo: una en "basico"
    cuenta la mitad (`perfil_ultra.DOMINIO_POR_NIVEL`), no entera.
    """
    d = como_dominio(tienes)
    n = len(vacantes)
    salida = []
    for clave, r in ROLES.items():
        x = sum(1 for v in vacantes if clave in roles_de(v.get("titulo") or ""))
        p, lo, hi = wilson(x, n) if n else (0.0, 0.0, 1.0)
        nucleo = r["nucleo"]
        parte = {f: min(1.0, max(0.0, d.get(f, 0.0))) for f in nucleo}
        cubiertas = [f for f in nucleo if parte[f] >= 1 - 1e-9]
        encaje = sum(parte.values()) / len(nucleo) if nucleo else 0.0
        faltan = [f for f in nucleo if parte[f] < 1 - 1e-9]
        a_medias = [f for f in nucleo if 0 < parte[f] < 1 - 1e-9]
        # Nota: demanda relativa (contra el rol mas demandado) y encaje.
        salida.append({"clave": clave, "nombre": r["nombre"], "n": x, "p": p,
                       "lo": lo, "hi": hi, "encaje": encaje,
                       "faltan": faltan, "a_medias": a_medias, "cubiertas": cubiertas})
    maximo = max((s["p"] for s in salida), default=0) or 1
    for s in salida:
        demanda_rel = s["p"] / maximo if n else 1.0
        s["nota"] = round(100 * ((1 - PESO_ENCAJE) * demanda_rel
                                 + PESO_ENCAJE * s["encaje"]), 1)
    salida.sort(key=lambda s: s["nota"], reverse=True)
    return salida


class UltragenteRoles(Ultragente):
    clave = "roles"
    nombre = "ULTRAGENTE de Roles"
    pregunta = "¿A que puesto de entrada te conviene apuntar, por demanda y por encaje?"
    especialidad = "demanda por rol (titulo del anuncio) cruzada con tu nucleo de habilidades"

    def ejecutar(self, vacantes: list[dict] | None = None, **_opciones):
        inf = self.informe()
        # Todos los anuncios, con o sin descripcion: el rol se lee del TITULO.
        corpus = corpus_por_defecto(vacantes, solo_descritas=False)
        tienes = familias_del_perfil()
        roles = medir_roles(corpus.vacantes, tienes)
        inf.datos = {"roles": roles, "n": corpus.n, "segmento": corpus.segmento}
        nombre_fam = {k: f["nombre"] for k, f in FAMILIAS.items()}

        mejor = roles[0]
        if corpus.n:
            inf.titular = (f"Apunta a {mejor['nombre']}: lo piden {mejor['n']} de "
                           f"{corpus.n} vacantes ({pct(mejor['p'])}) y ya cubres "
                           f"{pct(mejor['encaje'])} de su nucleo.")
        else:
            inf.titular = (f"Sin vacantes en la base, por encaje con tu perfil: "
                           f"{mejor['nombre']} ({pct(mejor['encaje'])} de su nucleo cubierto).")

        inf.seccion(
            "Roles de entrada, de mejor a peor apuesta",
            f"Nota = {int((1 - PESO_ENCAJE) * 100)}% demanda relativa + "
            f"{int(PESO_ENCAJE * 100)}% encaje con tu perfil.",
            ["Rol", "Vacantes", "Demanda", "IC 95%", "Encaje", "Te falta", "Nota"],
            [[r["nombre"], r["n"], pct(r["p"]), f"{pct(r['lo'])}–{pct(r['hi'])}",
              pct(r["encaje"]),
              ", ".join(nombre_fam[f] + (" (a medias)" if f in r["a_medias"] else "")
                        for f in r["faltan"]) or "nada del nucleo",
              r["nota"]] for r in roles])

        if mejor["faltan"]:
            inf.recomendaciones.append(
                f"Para {mejor['nombre']} te falta: "
                + ", ".join(nombre_fam[f] + (" (la tienes a medias)"
                                             if f in mejor["a_medias"] else "")
                            for f in mejor["faltan"])
                + ". El ULTRAGENTE de Carrera ordena como cerrarlo.")
        inf.recomendaciones.append(
            "Proyecto de portafolio para ese rol: " + ROLES[mejor["clave"]]["proyecto"])
        if len(roles) > 1 and roles[1]["nota"] >= mejor["nota"] - 5:
            inf.recomendaciones.append(
                f"Plan B casi empatado: {roles[1]['nombre']}. Comparten familias, "
                "asi que lo que estudies para uno suma al otro.")

        if corpus.n == 0:
            inf.advertencias.append(
                "Sin vacantes, la demanda no se pudo medir: la nota es solo encaje.")
        elif corpus.n < 30:
            inf.advertencias.append(
                f"Solo {corpus.n} vacantes: la demanda por rol es orientativa.")
        sin_rol = sum(1 for v in corpus.vacantes if not roles_de(v.get("titulo") or ""))
        if corpus.n and sin_rol / corpus.n > 0.4:
            inf.advertencias.append(
                f"{sin_rol} de {corpus.n} titulos no encajan en ningun rol de la lista "
                "(\"Practicante de TI\", \"Becario\"...): la demanda por rol esta "
                "subestimada para todos por igual.")
        inf.metodo = (
            "Un anuncio cuenta para un rol si su TITULO contiene alguno de los "
            "patrones del rol (`conocimiento.ROLES`); puede contar para varios. "
            "Encaje = lo que cubres del nucleo del rol: cada familia que declaras "
            "cuenta entera, y la mitad si es 'basico'.")
        return inf
