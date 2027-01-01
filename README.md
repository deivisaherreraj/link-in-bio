# Link in Bio

[English](README.md) · [Español](README.es.md)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-yellow?style=for-the-badge&logo=python&logoColor=white&labelColor=101010)](https://www.python.org/)
[![Reflex 0.12.1](https://img.shields.io/badge/Reflex-0.12.1-5646ED?style=for-the-badge&logo=reflex&logoColor=white&labelColor=101010)](https://reflex.dev/)
[![CI · Link in Bio](https://github.com/deivisaherreraj/link-in-bio/actions/workflows/ci-link-in-bio.yml/badge.svg)](https://github.com/deivisaherreraj/link-in-bio/actions/workflows/ci-link-in-bio.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

A personal link-in-bio website that brings together my profile, social links, featured projects, technical articles and streaming information in one place. Built as a full-stack Python application with Reflex.

**[Visit the public website](https://link-in-bio-production.up.railway.app/)** · [Developer guide](website_frontend/README.md)

## Features

- Responsive profile, contact information and categorized social links.
- Featured project cards and profile data read from Supabase, with fallback behavior when data is unavailable.
- Blog list with filtering and direct article routes.
- Integration with Twitch for live-stream status and ConfigCat for streaming schedules.
- Native Reflex serving for HTML, assets and backend events, with same-origin WebSockets in production.
- Dedicated error and maintenance pages, including HTTP 404 for unknown public routes.

This README describes the integration branch implementation. The public website can run an earlier approved revision; green CI alone does not confirm the deployed commit.

## Quick start

Prerequisites: Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). Clone the repository and work from its integration branch:

```bash
git clone https://github.com/deivisaherreraj/link-in-bio.git
cd link-in-bio
git switch desarrollo
cd website_frontend
uv sync --locked --dev
uv run --locked reflex run
```

Open the local frontend at http://localhost:3000. Reflex runs in development mode by default. The [developer guide](website_frontend/README.md#configuration) explains optional environment configuration, test commands and the container workflow; secrets must never be committed.

## Architecture

The following diagram illustrates the responsibilities of the full-stack app (not a live deployment diagram):

```text
Browser
   │ HTTPS / WebSocket
   ▼
Reflex app (Python)
   ├── pages / views / components
   ├── state / content
   └── services / integrations
         ├── Supabase (read-only data)
         ├── Twitch (live status)
         └── ConfigCat (schedule)
```

The application lives inside [website_frontend/](website_frontend/README.md); models, shared helpers, styles and integration code are separated within the Python package. Dependencies are locked with uv. The production container uses Reflex 0.12.1, Python 3.12, uv 0.10.12 and Bun 1.4.4. Reflex serves the frontend, backend and WebSockets on one port without Caddy. See [the single-port guide](website_frontend/docs/REFLEX_PUERTO_UNICO.md) for the rationale and evidence.

## Quality and deployment

GitHub Actions validates formatting and lint with Ruff, typing with mypy and tests with pytest. Railway builds and runs the application; GitHub CI does not deploy it. The `/ping` endpoint checks process health, not Supabase connectivity or the deployed Git revision.

Use the [developer guide](website_frontend/README.md#quality-checks) to reproduce the existing CI checks locally. The [operations guide](website_frontend/docs/CI_Y_DESPLIEGUE.md) documents deployment verification, smoke tests and rollback.

## Documentation

| Guide | Description |
| --- | --- |
| [Developer guide](website_frontend/README.md) | Local development, configuration, Docker and quality checks. |
| [Branch policy (ES)](docs/BRANCHING.md) | Integration, promotion and branch protection rules. |
| [Environments and branches (ES)](website_frontend/docs/AMBIENTES_Y_RAMAS.md) | Development and production Railway services. |
| [CI and deployment (ES)](website_frontend/docs/CI_Y_DESPLIEGUE.md) | CI, operations, deployment verification and rollback. |
| [Reflex single-port mode (ES)](website_frontend/docs/REFLEX_PUERTO_UNICO.md) | Runtime architecture and migration evidence. |
| [Technical proposals (ES)](docs/proposals/README.md) | Ideas and their review/implementation status; not shipped features. |
| [Historical records (ES)](website_frontend/docs/historico/PRUEBA_REFLEX_0_12_1.md) | Previous experiment, not current operational instructions. |

## Contributing

Use the existing repository workflow:

```text
feature/<area>/<topic> → desarrollo → produccion
```

Start from `desarrollo`, keep PRs focused, document relevant changes and run the existing checks. Production promotion is a separately approved step. Review the [branch policy](docs/BRANCHING.md) and [agent instructions](AGENTS.md).

## License

This project is distributed under the [Apache License 2.0](LICENSE).

## Credits

[![Built with Gentle-AI](https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/assets/brand/built-with-gentle-ai.png)](https://github.com/Gentleman-Programming/gentle-ai)

## Hi 👋, I'm Deivis Herrera Julio

### Systems Engineer & Full-Stack Developer

[![YouTube Channel Subscribers](https://img.shields.io/youtube/channel/subscribers/UCZzzvfJZIiBEmmWqTpxi-bw?style=social)](https://youtube.com/@dherrerajdev?sub_confirmation=1)
[![Twitch Status](https://img.shields.io/twitch/status/deivisaherreraj?style=social)](https://twitch.com/deivisaherreraj)
[![Discord](https://img.shields.io/discord/1207900147326132254?style=social&label=Discord&logo=discord)](https://discord.gg/4pqbjXsrUX)
[![X / Twitter Follow](https://img.shields.io/twitter/follow/deivisaherreraj?style=social)](https://twitter.com/deivisaherreraj)
[![GitHub Followers](https://img.shields.io/github/followers/deivisaherreraj?style=social)](https://github.com/deivisaherreraj?tab=followers)
[![GitHub Stars](https://img.shields.io/github/stars/deivisaherreraj?style=social)](https://github.com/deivisaherreraj)

Systems engineer with over 11 years of software development experience, focused on full-stack web applications, robust technical solutions and DevOps practices. You can also find me as **[@dherrerajdev](https://youtube.com/@dherrerajdev)**.

### More about me on GitHub

[![GitHub — DHerreraJDev](https://img.shields.io/badge/GitHub-DHerreraJDev-14a1f0?style=for-the-badge&logo=github&logoColor=white&labelColor=101010)](https://github.com/deivisaherreraj)
