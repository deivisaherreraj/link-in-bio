# Link in Bio

[English](README.md) · [Español](README.es.md)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-yellow?style=for-the-badge&logo=python&logoColor=white&labelColor=101010)](https://www.python.org/)
[![Reflex 0.12.1](https://img.shields.io/badge/Reflex-0.12.1-5646ED?style=for-the-badge&logo=reflex&logoColor=white&labelColor=101010)](https://reflex.dev/)
[![CI · Link in Bio](https://github.com/deivisaherreraj/link-in-bio/actions/workflows/ci-link-in-bio.yml/badge.svg)](https://github.com/deivisaherreraj/link-in-bio/actions/workflows/ci-link-in-bio.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

Sitio web personal estilo link in bio que reúne mi perfil, redes sociales, proyectos destacados, artículos técnicos e información de transmisiones en un solo lugar. Desarrollado como una aplicación full-stack en Python con Reflex.

**[Visitar el sitio público](https://link-in-bio-production.up.railway.app/)** · [Guía de desarrollo (EN)](website_frontend/README.md)

## Funcionalidades

- Perfil adaptable, información de contacto y redes sociales categorizadas.
- Tarjetas de proyectos destacados y datos de perfil leídos desde Supabase, con alternativas cuando los datos no están disponibles.
- Listado del blog con filtros y rutas directas de artículos.
- Integraciones con Twitch para el estado de las transmisiones y ConfigCat para los horarios.
- Servicio nativo de Reflex para HTML, recursos estáticos y eventos del backend, con WebSockets del mismo origen en producción.
- Páginas de error y mantenimiento, incluido HTTP 404 para rutas públicas desconocidas.

Este README describe la implementación de la rama de integración. El sitio público puede ejecutar una revisión aprobada anterior; un CI verde por sí solo no confirma el commit desplegado.

## Inicio rápido

Requisitos: Python 3.12 o superior y [uv](https://docs.astral.sh/uv/). Clona el repositorio y trabaja desde su rama de integración:

```bash
git clone https://github.com/deivisaherreraj/link-in-bio.git
cd link-in-bio
git switch desarrollo
cd website_frontend
uv sync --locked --dev
uv run --locked reflex run
```

Abre el frontend local en http://localhost:3000. Reflex se ejecuta en modo de desarrollo por defecto. La [guía de desarrollo (EN)](website_frontend/README.md#configuration) explica la configuración opcional del entorno, las pruebas y el flujo con contenedores; nunca guardar secretos en Git.

## Arquitectura

El siguiente diagrama ilustra las responsabilidades de la aplicación full-stack (no es un diagrama de un despliegue activo):

```text
Navegador
   │ HTTPS / WebSocket
   ▼
Aplicación Reflex (Python)
   ├── pages / views / components
   ├── state / content
   └── services / integrations
         ├── Supabase (datos de solo lectura)
         ├── Twitch (estado en vivo)
         └── ConfigCat (horarios)
```

La aplicación vive en [website_frontend/](website_frontend/README.md); los modelos, utilidades compartidas, estilos e integraciones se organizan dentro del paquete Python. Las dependencias están fijadas con uv. El contenedor de producción utiliza Reflex 0.12.1, Python 3.12, uv 0.10.12 y Bun 1.4.4. Reflex sirve frontend, backend y WebSockets en un solo puerto sin Caddy. Consulta la [guía de puerto único](website_frontend/docs/REFLEX_PUERTO_UNICO.md) para conocer la justificación y las evidencias.

## Calidad y despliegue

GitHub Actions valida formato y lint con Ruff, tipos con mypy y pruebas con pytest. Railway construye y ejecuta la aplicación; GitHub CI no la despliega. El endpoint `/ping` comprueba la salud del proceso, no la conexión con Supabase ni la revisión Git desplegada.

La [guía de desarrollo (EN)](website_frontend/README.md#quality-checks) permite reproducir los checks existentes de CI localmente. La [guía de operación](website_frontend/docs/CI_Y_DESPLIEGUE.md) documenta las comprobaciones de despliegue, pruebas de humo y reversión.

## Documentación técnica

| Guía | Descripción |
| --- | --- |
| [Guía de desarrollo (EN)](website_frontend/README.md) | Desarrollo local, configuración, Docker y controles de calidad. |
| [Política de ramas](docs/BRANCHING.md) | Integración, promoción y reglas de protección de ramas. |
| [Ambientes y ramas](website_frontend/docs/AMBIENTES_Y_RAMAS.md) | Servicios Railway de desarrollo y producción. |
| [CI y despliegue](website_frontend/docs/CI_Y_DESPLIEGUE.md) | CI, operación, verificación de despliegues y reversión. |
| [Reflex en un solo puerto](website_frontend/docs/REFLEX_PUERTO_UNICO.md) | Arquitectura de ejecución y evidencias de la migración. |
| [Propuestas técnicas](docs/proposals/README.md) | Ideas y su estado de revisión/implementación; no son funcionalidades publicadas. |
| [Registros históricos](website_frontend/docs/historico/PRUEBA_REFLEX_0_12_1.md) | Ensayo previo, no instrucciones operativas vigentes. |

## Contribuciones

Utiliza el flujo de trabajo existente:

```text
feature/<area>/<topic> → desarrollo → produccion
```

Parte de `desarrollo`, mantén los PRs acotados, documenta los cambios pertinentes y ejecuta los checks existentes. La promoción a producción requiere aprobación separada. Consulta la [política de ramas](docs/BRANCHING.md) y las [instrucciones para agentes](AGENTS.md).

## Licencia

Este proyecto se distribuye bajo la [licencia Apache 2.0](LICENSE).

## Créditos

[![Built with Gentle-AI](https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/assets/brand/built-with-gentle-ai.png)](https://github.com/Gentleman-Programming/gentle-ai)

## Hola 👋, mi nombre es Deivis Herrera Julio

### Ingeniero de Sistemas y Desarrollador Full-Stack

[![YouTube Channel Subscribers](https://img.shields.io/youtube/channel/subscribers/UCZzzvfJZIiBEmmWqTpxi-bw?style=social)](https://youtube.com/@dherrerajdev?sub_confirmation=1)
[![Twitch Status](https://img.shields.io/twitch/status/deivisaherreraj?style=social)](https://twitch.com/deivisaherreraj)
[![Discord](https://img.shields.io/discord/1207900147326132254?style=social&label=Discord&logo=discord)](https://discord.gg/4pqbjXsrUX)
[![X / Twitter Follow](https://img.shields.io/twitter/follow/deivisaherreraj?style=social)](https://twitter.com/deivisaherreraj)
[![GitHub Followers](https://img.shields.io/github/followers/deivisaherreraj?style=social)](https://github.com/deivisaherreraj?tab=followers)
[![GitHub Stars](https://img.shields.io/github/stars/deivisaherreraj?style=social)](https://github.com/deivisaherreraj)

Ingeniero de sistemas con más de 11 años de experiencia en desarrollo de software, enfocado en aplicaciones web full-stack, soluciones técnicas robustas y prácticas DevOps. También me encuentras como **[@dherrerajdev](https://youtube.com/@dherrerajdev)**.

### En mi perfil de GitHub tienes más información

[![GitHub — DHerreraJDev](https://img.shields.io/badge/GitHub-DHerreraJDev-14a1f0?style=for-the-badge&logo=github&logoColor=white&labelColor=101010)](https://github.com/deivisaherreraj)
