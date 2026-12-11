#!/usr/bin/env bash
# ---------------------------------------------------------------------
#  ULTRA CHAMBA - ciclo diario (Linux; probado en Linux Mint 21.3, 22.2 y 23)
#
#  Lo mismo que ciclo-diario.bat: lanza `app/dia.py`, que recolecta,
#  limpia, sigue el correo, prepara la cola del dia y regenera los
#  derivados. Deja todo listo para que el usuario solo tenga que aprobar
#  en el panel.
#
#  A mano:            ./ciclo-diario.sh            (o: bash ciclo-diario.sh)
#  Sus opciones:      ./ciclo-diario.sh --help     (pasan tal cual a dia.py)
#  Que corra solo:    con cron o un temporizador de systemd; ver el README,
#                     "Linux Mint". Este proyecto no lo programa por su cuenta.
#  Otro Python:       ULTRACHAMBA_PYTHON=/ruta/al/python ./ciclo-diario.sh
#                     (por defecto, el del .venv del proyecto o python3).
# ---------------------------------------------------------------------

# A la carpeta del proyecto, se lance desde donde se lance (cron arranca en
# tu carpeta personal) y aunque la ruta lleve espacios ("ULTRA CHAMBA").
cd "$(dirname "$(readlink -f "$0")")" || exit 1

# Se prefiere el Python del entorno virtual del proyecto: es el que tiene las
# dependencias instaladas (ver requirements.txt). Si no existe, se cae al
# python3 del sistema, que puede no tenerlas y hacer fallar el primer import.
if [ -n "${ULTRACHAMBA_PYTHON:-}" ]; then
  PY=$ULTRACHAMBA_PYTHON          # otro Python, si lo pides (conda, pyenv...)
elif [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
else
  PY=python3
fi

"$PY" -X utf8 app/dia.py "$@"

# Nunca devuelve error, igual que el .bat: si un paso falla, queda anotado en
# app/datos/dia.log y el resto del ciclo ya se ejecuto igual.
exit 0
