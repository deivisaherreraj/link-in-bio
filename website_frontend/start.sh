#!/bin/sh
set -eu

# Se registra el origen HTTPS público para el intercambio de sesiones.
# En local no se fija: Reflex usa el mismo origen que ve el navegador.
if [ -n "${RAILWAY_PUBLIC_DOMAIN:-}" ] && [ -z "${REFLEX_DEPLOY_URL:-}" ]; then
    export REFLEX_DEPLOY_URL="https://${RAILWAY_PUBLIC_DOMAIN}"
fi

# En modo prod, Reflex sirve frontend, WebSocket y backend en el mismo puerto.
# exec deja a Reflex como PID 1 para que SIGTERM llegue al proceso correcto.
exec reflex run --env prod --backend-host 0.0.0.0 --frontend-port "${PORT:-8080}"
