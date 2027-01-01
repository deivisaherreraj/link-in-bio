# Link in Bio — developer guide

[Project (English)](../README.md) · [Proyecto (Español)](../README.es.md)

The Reflex full-stack application is contained in this directory. The root README describes the project and links to the operational documentation; this guide is the entry point for developers.

## Requirements and local development

| Component | Version or source |
| --- | --- |
| Python | 3.12 or newer; Python 3.12 in CI and Docker |
| Reflex | 0.12.1 |
| uv | 0.10.12 in CI and Docker; see [uv installation](https://docs.astral.sh/uv/getting-started/installation/) |
| Bun | 1.4.4 in the Docker image; used by Reflex, not a separate frontend project |
| Dependencies | [pyproject.toml](pyproject.toml) and [uv.lock](uv.lock) |

From `website_frontend/`, install locked dependencies (including development tools) and run the existing app:

```bash
uv sync --locked --dev
uv run --locked reflex run
```

Open http://localhost:3000 in your browser. See the upstream [Reflex CLI reference](https://reflex.dev/docs/api-reference/cli/) for development and production run modes. This repository already includes `rxconfig.py`; there is no need to scaffold a new app.

## Configuration

The table lists variable names only. Set only the values needed for your intended integrations, in a local ignored `.env` or server runtime environment. This repository does not supply provider credentials.

| Variable | Purpose |
| --- | --- |
| `SUPABASE_URL`, `SUPABASE_KEY` | Supabase project URL and authorized read-only access for profile, social links and featured projects. |
| `CONFIGCAT_SDK_KEY` | ConfigCat schedule configuration. |
| `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET` | Twitch application credentials for server-side live status. |
| `API_URL` | Optional explicit backend URL; leave unset in single-port mode unless specifically required. |
| `PORT` | Container listening port; defaults to 8080, supplied by Railway at runtime. |
| `REFLEX_DEPLOY_URL` | Optional public origin for production sessions; `start.sh` derives HTTPS from Railway's `RAILWAY_PUBLIC_DOMAIN` when available and no explicit URL is provided. |
| `REFLEX_SECRET_KEY` | Server-only session secret for persistent production sessions; configure in the target environment. |

Use least-privilege credentials, never commit `.env` or embed secret values in the frontend, image, logs or Markdown. Development and production services share read access to Supabase; use isolated data and credentials before any write or migration test. Missing provider configuration or unavailable data can result in fallback profile/links, empty data, schedule or offline status; this is not proof that a provider is connected. Use mocks in integration tests.

## Project layout

```text
website_frontend/
├── rxconfig.py                 # Reflex configuration
├── pyproject.toml, uv.lock     # Python dependency contract
├── Dockerfile, start.sh        # Container build and startup
├── assets/                     # Static assets and styles
├── website_frontend/           # Python application package
│   ├── pages/, views/, components/
│   ├── state/, content/, constants/, model/
│   ├── services/, integrations/, shared/
│   ├── styles/, api/
│   └── website_frontend.py
├── tests/
└── docs/
```

Public pages include `/`, `/blog`, article routes `/blog/[slug]` and system pages. The custom FastAPI routes are mounted in development only; the production adapter preserves HTTP 404 for unknown pages instead of returning a successful fallback HTML response. It does not modify WebSockets, assets, redirects or JSON responses.

## Docker and Railway

For a local production-style container, run from `website_frontend/`:

```bash
docker build -t link-in-bio-native .
docker run --rm -p 127.0.0.1:8080:8080 -e PORT=8080 link-in-bio-native
```

The Docker image installs locked dependencies and pinned uv/Bun. `start.sh` runs native Reflex production mode without Caddy, respecting the injected port and using `exec` to forward process signals. The container serves HTML, assets, backend events and same-origin WebSockets on one port. The build does not need any provider secret. Configure authorized provider credentials only at runtime where relevant.

On a running local container, a process health check is:

```bash
curl --fail http://127.0.0.1:8080/ping
```

A successful `/ping` does not confirm Supabase availability or the deployed Git revision. When validating an authorized development deployment, compare the actual Railway commit SHA, verify the homepage, blog filtering and direct article reload, and check that unknown public and private API routes respond as expected. Do not change a production service or real data to verify documentation.

See [environments and branches (ES)](docs/AMBIENTES_Y_RAMAS.md), [CI and deployment (ES)](docs/CI_Y_DESPLIEGUE.md) and [single-port architecture (ES)](docs/REFLEX_PUERTO_UNICO.md) for the operational contract, known constraints and rollback procedure.

## Quality checks

Use the same commands as the CI workflow from `website_frontend/`:

```bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy
uv run --locked pytest
```

Targeted tests for the deployment and route contract:

```bash
uv run --locked pytest tests/test_deployment_contract.py tests/test_http_status.py tests/test_promotion_origin.py
```

For technical proposal metadata and skill packaging:

```bash
uv run --locked pytest tests/test_proposal_metadata.py
```

Metadata tests verify document contracts, not the implementation of a proposal or the behavior of a native CLI agent. Use [the technical proposals index](../docs/proposals/README.md) for recommendations and their actual status.

## Governance and documentation

- [Branch policy (ES)](../docs/BRANCHING.md)
- [Agent instructions (ES)](../AGENTS.md)
- [Environments and branches (ES)](docs/AMBIENTES_Y_RAMAS.md)
- [CI and deployment (ES)](docs/CI_Y_DESPLIEGUE.md)
- [Technical proposals (ES)](../docs/proposals/README.md)
