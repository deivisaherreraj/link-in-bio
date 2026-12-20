import re
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DOCKERFILE = REPOSITORY_ROOT / "website_frontend" / "Dockerfile"
WORKFLOW = REPOSITORY_ROOT / ".github" / "workflows" / "ci-link-in-bio.yml"
UV_VERSION = "0.10.12"


def test_dockerfile_uses_the_locked_uv_deployment_contract() -> None:
    dockerfile = DOCKERFILE.read_text(encoding="utf-8")

    assert re.search(r"^FROM python:3\.12(?:\s|$)", dockerfile, re.MULTILINE)
    assert f"COPY --from=ghcr.io/astral-sh/uv:{UV_VERSION} " in dockerfile
    assert "COPY pyproject.toml uv.lock ./" in dockerfile
    assert "RUN uv sync --locked --no-dev --no-install-project" in dockerfile
    assert not (REPOSITORY_ROOT / "website_frontend" / "requirements.txt").exists()


def test_ci_validates_without_deploying_or_using_railway_credentials() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    # CI y Docker deben instalar con el mismo uv y sin modificar uv.lock.
    assert re.search(r"uses: astral-sh/setup-uv@[a-f0-9]{40}", workflow)
    assert f'version: "{UV_VERSION}"' in workflow
    assert "run: uv sync --locked --dev" in workflow

    for command in (
        "uv run --locked ruff format --check .",
        "uv run --locked ruff check .",
        "uv run --locked mypy",
        "uv run --locked pytest",
    ):
        assert command in workflow

    assert "contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "railway up" not in workflow
    assert "@railway/cli" not in workflow
    assert "secrets.RAILWAY_" not in workflow
    assert not WORKFLOW.with_name("deploy-railway.yml").exists()


def test_ci_runs_on_pull_requests_and_pushes_to_both_branches() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    for event in ("pull_request", "push"):
        assert re.search(
            rf"(?m)^  {event}:\n(?:    \#.*\n)?    branches:\n"
            r"      - produccion\n      - desarrollo$",
            workflow,
        )


def test_runtime_uses_one_port_without_caddy() -> None:
    dockerfile = DOCKERFILE.read_text(encoding="utf-8")
    startup = DOCKERFILE.with_name("start.sh").read_text(encoding="utf-8")

    assert 'CMD ["sh", "/app/start.sh"]' in dockerfile
    assert "exec reflex run --env prod" in startup
    assert '--frontend-port "${PORT:-8080}"' in startup
    assert "--backend-only" not in startup
    assert not DOCKERFILE.with_name("Caddyfile").exists()
    assert "SIGKILL" not in dockerfile
