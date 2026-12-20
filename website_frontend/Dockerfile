FROM python:3.12

COPY --from=ghcr.io/astral-sh/uv:0.10.12 /uv /uvx /bin/
COPY --from=oven/bun:1.4.4 /usr/local/bin/bun /usr/local/bin/bun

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
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
RUN reflex init

EXPOSE 8080
CMD ["sh", "-c", "exec reflex run --env prod --backend-host 0.0.0.0 --frontend-port \"${PORT:-8080}\""]
