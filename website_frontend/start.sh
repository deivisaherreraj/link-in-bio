#!/bin/sh
set -eu

# Trust the exact Railway HTTPS origin for Reflex's browser session.
if [ -n "${RAILWAY_PUBLIC_DOMAIN:-}" ] && [ -z "${REFLEX_DEPLOY_URL:-}" ]; then
    export REFLEX_DEPLOY_URL="https://${RAILWAY_PUBLIC_DOMAIN}"
fi

caddy start --config /app/Caddyfile --adapter caddyfile
exec reflex run --env prod --backend-only --backend-host 127.0.0.1 --backend-port 8000
