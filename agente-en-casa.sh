#!/usr/bin/env bash
# ---------------------------------------------------------------------
#  ULTRA CHAMBA - el agente de casa (Linux; probado en Linux Mint 21.3,
#  22.2 y 23). Para aprobar desde el telefono.
#
#  Lo mismo que agente-en-casa.bat, pero en una sola terminal. Arranca dos
#  cosas y las deja corriendo:
#
#    1. El panel escuchando EN LA RED, con su vista movil y su token.
#       Imprime el enlace: abrelo una vez en el telefono y quedara
#       guardado (el token se recuerda en el navegador).
#    2. El agente local, que cada tres minutos ejecuta lo que el usuario
#       aprobo: manda el correo o abre la pestana del portal en Chrome (o en
#       el navegador por defecto, si no hay Chrome).
#
#  POR QUE HACEN FALTA LOS DOS. El panel recoge el si; el agente lo
#  ejecuta. Si solo corre el panel, las aprobaciones se quedan en la cola;
#  si solo corre el agente, no hay desde donde aprobar. Por eso, si uno de
#  los dos se cae, este guion apaga el otro y lo dice, en vez de dejar medio
#  agente que parece entero.
#
#  SEGURIDAD. El panel sale a la red con token obligatorio, y la
#  recomendacion es Tailscale: asi solo llegan los dispositivos del usuario
#  y no cualquiera que comparta la wifi. Con Tailscale, la direccion del
#  telefono es la 100.x.y.z de esta maquina. Nunca en una wifi publica.
#
#  Se cierra con Ctrl+C o cerrando la terminal: se apagan los dos.
#
#  Opcional, en el entorno (no en este archivo, que esta en Git):
#    ULTRACHAMBA_TOKEN=...    token fijo, para que el enlace del telefono no
#                             cambie con cada arranque. Sin el, el servidor
#                             genera uno nuevo cada vez.
#    ULTRACHAMBA_PUERTO=...   otro puerto, si el 8800 esta ocupado.
#    ULTRACHAMBA_PYTHON=...   otro Python (por defecto, el del .venv o python3).
#
#    ULTRACHAMBA_TOKEN=mi-clave-larga ./agente-en-casa.sh
# ---------------------------------------------------------------------

cd "$(dirname "$(readlink -f "$0")")" || exit 1

# El Python del entorno virtual del proyecto si existe (tiene las
# dependencias); si no, el python3 del sistema.
if [ -n "${ULTRACHAMBA_PYTHON:-}" ]; then
  PY=$ULTRACHAMBA_PYTHON          # otro Python, si lo pides (conda, pyenv...)
elif [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
else
  PY=python3
fi

PUERTO="${ULTRACHAMBA_PUERTO:-8800}"
PANEL_ARGS=(--host 0.0.0.0 --puerto "$PUERTO")
if [ -n "${ULTRACHAMBA_TOKEN:-}" ]; then
  PANEL_ARGS+=(--token "$ULTRACHAMBA_TOKEN")
fi

# Al salir, por la razon que sea, no queda ninguno de los dos corriendo
# suelto en segundo plano sin que se sepa.
PANEL=
AGENTE=
# shellcheck disable=SC2329  # la llaman las trampas de abajo
apagar() {
  trap - INT TERM HUP EXIT
  for pid in $PANEL $AGENTE; do
    kill "$pid" 2>/dev/null
  done
  wait 2>/dev/null
}
trap 'apagar; exit 130' INT
trap 'apagar; exit 143' TERM
trap 'apagar; exit 129' HUP
trap apagar EXIT

"$PY" -X utf8 app/servidor.py "${PANEL_ARGS[@]}" &
PANEL=$!
"$PY" -X utf8 app/agente_local.py &
AGENTE=$!

echo
echo " Panel y agente en marcha en esta terminal. Ctrl+C cierra los dos."
echo " El enlace con el token lo imprime el panel: \"Panel EN LA RED: ...\"."
echo " Vista movil en esta maquina: http://127.0.0.1:$PUERTO/movil"
IPS=$(hostname -I 2>/dev/null)
if [ -n "${IPS// /}" ]; then
  echo " Desde el telefono, cambia 0.0.0.0 por una de estas direcciones: $IPS"
fi
echo

# Si uno de los dos termina, se apaga tambien el otro (lo hace la trampa EXIT).
wait -n
CODIGO=$?
if kill -0 "$PANEL" 2>/dev/null; then
  echo "El agente local se detuvo (codigo $CODIGO): apago tambien el panel."
else
  echo "El panel se detuvo (codigo $CODIGO): apago tambien el agente."
fi
exit "$CODIGO"
