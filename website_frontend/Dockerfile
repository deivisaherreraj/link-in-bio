# Python ejecuta Reflex; uv y Bun se fijan para reproducir el build de la rama.
FROM python:3.12

COPY --from=ghcr.io/astral-sh/uv:0.10.12 /uv /uvx /bin/
COPY --from=oven/bun:1.4.4 /usr/local/bin/bun /usr/local/bin/bun

# Reflex usa el Bun incluido en la imagen, sin descargar otro runtime al iniciar.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=0 \
    PATH="/app/.venv/bin:$PATH" \
    REFLEX_TELEMETRY_ENABLED=false \
    REFLEX_USE_SYSTEM_BUN=true \
    NPM_CONFIG_REGISTRY=https://registry.npmjs.org

RUN apt-get update -y \
    && apt-get install -y --no-install-recommends ca-certificates curl unzip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Separar el lock del código permite reutilizar la capa de dependencias.
# Las variables y credenciales de Supabase se entregan al arrancar, no al build.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY . .
RUN reflex init

# 8080 es el valor local por defecto; start.sh usa PORT cuando Railway lo inyecta.
EXPOSE 8080
CMD ["sh", "/app/start.sh"]
