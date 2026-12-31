---
id: "LIB-2026-12-30-BUN-RUNTIME"
title: "Seguridad y compatibilidad Bun con Reflex"
kind: radar
status: proposed
created_at: "2026-12-30"
updated_at: "2026-12-31"
reviewed_by: null
reviewed_at: null
base_commit: "2ecae6970a8813aa0448e1e0c588811a63d110c4"
implementation_pr: null
implementation_commit: null
verification: null
---

# Informe técnico v1.0 — Link in Bio: seguridad y compatibilidad de Bun con Reflex

**30 de diciembre de 2026 · Colombia. Dictamen VIABLE CON CAMBIOS.** Propuesta de actualización acotada del ejecutable Bun incluido en el contenedor, no cambio del framework. No se modificaron repositorios, instalaciones, Railway, Supabase ni se ejecutaron pruebas.

## 1. Resumen ejecutivo

La aplicación es un monolito modular Python/Reflex con frontend generado por el framework. Aunque Python es el runtime de la lógica, Bun tiene una responsabilidad concreta de build/gestión de dependencias del frontend. El Dockerfile de ambos ambientes copia explícitamente Bun 1.4.4 y configura a Reflex para utilizarlo. Por ello la primera edición del Radar sobre Bun 1.5.0 estable sí merece una evaluación independiente para este proyecto.

**Recomendación:** preparar una prueba controlada de 1.4.5 (parche de seguridad mínimo) y, en una segunda variante, 1.5.0 si demuestra compatibilidad con Reflex 0.12.1, Vite, React Router y lockfile. No cambiar simultáneamente Reflex, Python, uv, layout, infraestructura ni base de datos. No atribuir al sitio una vulnerabilidad explotable sin comprobar la superficie real.

## 2. Evidencia de repositorio a la fecha

| Rama | SHA exacto | Evidencia CI |
|---|---|---|
| desarrollo | [2ecae6970a8813aa0448e1e0c588811a63d110c4](https://github.com/deivisaherreraj/link-in-bio/commit/2ecae6970a8813aa0448e1e0c588811a63d110c4) | [push success 52400354346](https://github.com/deivisaherreraj/link-in-bio/actions/runs/52400354346) |
| produccion | [ee3bb93592dd63e73f1a0107ebc4474f3b44ab69](https://github.com/deivisaherreraj/link-in-bio/commit/ee3bb93592dd63e73f1a0107ebc4474f3b44ab69) | [push success 50871194053](https://github.com/deivisaherreraj/link-in-bio/actions/runs/50871194053) |

Los CI de Python son éxitos históricos observados; no certifican un build de Docker con otra versión Bun ni el despliegue vigente. No se consultó Railway en esta edición. La última evidencia operativa histórica registra servicio nativo de puerto único y Wait for CI pendiente; no afirmar que producción o desarrollo ejecuten hoy el HEAD de GitHub. Los scripts actuales y la documentación son la fuente de la prueba propuesta.

| Componente | Configuración | Objetivo |
|---|---|---|
| Python | imagen python:3.12 | Mantener |
| uv | 0.10.12, copia desde imagen; uv.lock | Mantener lock y CI |
| Reflex | reflex==0.12.1 en pyproject.toml | Mantener. 0.12.1.post1 disponible por separado, no incluir en cambio Bun |
| Bun | oven/bun:1.4.4; REFLEX_USE_SYSTEM_BUN=true | Comparar 1.4.5 y candidato 1.5.0 |
| Frontend | lockfileVersion 2, React 19.3.1, React Router 8.5.5, Vite 8.3.8, Tailwind 4.3.0 | Mantener resoluciones; cambios de lock sólo justificados |
| Runtime web | start.sh reflex run --env prod con puerto dinámico, sin Caddy | Mantener puerto único, origen sesión, HTTP y WS |
| Railway/Supabase | CI separado, lectura de datos, health /ping | No tocar cuentas ni conexiones; pruebas con mocks o entorno aislado |

Fuentes de código:
- [Dockerfile L1–32 desarrollo](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/Dockerfile#L1-L32) y [produccion](https://github.com/deivisaherreraj/link-in-bio/blob/ee3bb93592dd63e73f1a0107ebc4474f3b44ab69/website_frontend/Dockerfile#L1-L14). Ambos tienen el pin 1.4.4.
- [pyproject.toml L1–24](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/pyproject.toml#L1-L24), [reflex.lock/package.json](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/reflex.lock/package.json), [reflex.lock/bun.lock L1–18](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/reflex.lock/bun.lock#L1-L18).
- [start.sh L1–12](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/start.sh#L1-L12), [rxconfig.py](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/rxconfig.py), [CI](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/.github/workflows/ci-link-in-bio.yml), [test_deployment_contract.py](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/tests/test_deployment_contract.py).
- [CI y despliegue](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/docs/CI_Y_DESPLIEGUE.md), [puerto único](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/docs/REFLEX_PUERTO_UNICO.md). El workflow no construye una imagen Docker; el test verifica texto del contrato Python/uv/puerto, no el binario Bun.

## 3. Qué cambió en Bun y por qué aplica

| Novedad | Dictamen para Link in Bio |
|---|---|
| 1.4.5 parche de seguridad (19 nov.) | VIABLE CON CAMBIOS: cambia mínimo en el pin; seguridad TLS/DNS/HTTP y dependencias incorporadas. |
| 1.5.0 estable (18 dic., 22:02 UTC) | VIABLE CON CAMBIOS como candidato; correcciones de instalación y runtime, Windows y compatibilidad Node. Verificar con frontend generado y no cambiar versiones de dependencias por asociación. |
| HTTP/3 GHSA | La versión 1.4.4 entra en el rango afectado, pero el fallo requiere HTTP/3 activado o node:quic; no se demuestra que la aplicación los use. No afirmar ataque ni probar el exploit. |
| Defaults producción, JSX, CSS y env | Posible cambio si alguna parte del build invoca Bun.build o sirve HTML con Bun; Reflex usa scripts React Router/Vite, así que verificar la ruta real antes de atribuir un cambio. No asumir que modifica CSS del sitio. |
| AOT, bun check/lint/fmt, bun test | NO VIABLE en esta migración; no reemplazar Python, pytest, Ruff, mypy, Vite ni React Router. |
| Rendimiento | NO VERIFICADO: medir duración, caché, tamaño imagen y arranque comparando el mismo SHA; no extrapolar benchmarks. |

Referencias oficiales: [Bun 1.5 release](https://github.com/oven-sh/bun/releases/tag/bun-v1.5.0), [migración](https://bun.com/blog/bun-v1.5#upgrading-to-1-5), [seguridad](https://bun.com/blog/bun-v1.5#security), [1.4.5](https://bun.com/blog/bun-v1.4.5), [GHSA-p268-p2w7-qr8x](https://github.com/oven-sh/bun/security/advisories/GHSA-p268-p2w7-qr8x). [Reflex v0.12.1](https://github.com/reflex-dev/reflex/releases/tag/v0.12.1), [variables](https://reflex.dev/docs/api-reference/environment-variables/), [estructura y reflex.lock](https://reflex.dev/docs/getting-started/project-structure/), [config](https://github.com/reflex-dev/reflex/blob/v0.12.1/packages/reflex-base/src/reflex_base/config.py#L180-L246) declara frozen_lockfile por defecto; [environment.py](https://github.com/reflex-dev/reflex/blob/v0.12.1/packages/reflex-base/src/reflex_base/environment.py#L744) declara REFLEX_USE_SYSTEM_BUN. La documentación viva puede describir otras versiones. No borrar reflex.lock ni sustituir por package-lock en caso de fallo. Confirmar tags/digests oficiales de Docker y límites de versión Reflex antes de implementar; no se inspeccionaron imágenes ni se hizo pull.

## 4. Opciones y arquitectura

A: conservar 1.4.4 sin cambio. Riesgo de quedarse atrás en seguridad; sólo temporal mientras se verifican candidatos. B: **1.4.5** (preferida para primera prueba), menor salto de versión y correcciones de red; revisar compatibilidad incluyendo certificados y dependencias de SQLite integradas, no desactivar validaciones. C: **1.5.0**, más fixes y posible mejora de build; cambios incompatibles requieren gates completos. No cambiar dos ejes a la vez. Si 1.5 cumple todos los gates directamente, puede proponerse como objetivo único, documentando resultado vs 1.4.5. Mantener el patrón de la imagen actual: Python + uv locked, copia del Bun verificado, reflex init, ejecución con start.sh. No introducir servidor Bun, microservicios, Caddy, otro framework o pipeline de despliegue.

## 5. Plan de implementación incremental (propuesto)

**LIB-BUN-01/P0**: verificar al iniciar el SHA vigente y estado de PRs; rama feature/release/bun-1.4.5 desde desarrollo. Confirma imagen oficial y versión/digest por arquitectura real de Railway. Cambiar sólo línea del Dockerfile, con comentario que indique la motivación de seguridad. Ejemplo conceptual, no aplicado:
~~~dockerfile
COPY --from=oven/bun:1.4.5 /usr/local/bin/bun /usr/local/bin/bun
~~~
Variante 1.5.0 en checkout independiente o PR posterior; no usar latest. Mantener env REFLEX_USE_SYSTEM_BUN=true y uv.lock/pyproject constantes. No pasar secretos como ARG/ENV al build. Revisar .dockerignore; no dar credenciales reales a una imagen de ensayo.

**LIB-BUN-02/P0**: validar lock generado de frontend. Reflex copia reflex.lock al árbol .web de trabajo para instalar. Comparar hashes de reflex.lock/package.json, reflex.lock/bun.lock y uv.lock a lo largo de build frío y segundo build. Cualquier cambio debe estar explicado por el formato/contrato real, no permitir resolución silenciosa ni deshabilitar frozen_lockfile. Verificar logs de Reflex, que el binario utilizado sea el de sistema y no un fallback descargado. Si incompatibilidad, documentar error exacto y detener, no forzar instalación. Confirmar que Vite/React Router no cambian resolución y el artefacto final contiene assets esperados.

**LIB-BUN-03/P1**: ampliar tests/test_deployment_contract.py: nuevo test que confirme el tag autorizado compatible y REFLEX_USE_SYSTEM_BUN; parametrizar únicamente los casos necesarios sin hacer test tautológico. Mantener pruebas de puerto y CI existentes. Añadir a docs/REFLEX_PUERTO_UNICO.md y CI_Y_DESPLIEGUE.md pin anterior/nuevo, fecha, motivo, compatibilidad, comandos reales, SHA y pruebas de humo; no reescribir decisiones anteriores. El test estático no sustituye Docker real. Evaluar smoke build en job separado y sólo tras aprobación; conservar GitHub validación sin credenciales y Railway único despliegue.

**LIB-BUN-04/P1**: prueba de integración en contenedor local aislado (sin Supabase real, ConfigCat/tokens ficticios o fixtures). Ejecutar el mismo Dockerfile y start.sh, no arranque alternativo. Confirmar /ping, root, blog, artículo directo y 404 real, assets, conexión WebSocket y estado del filtro BlogIndexState, cookie de sesión/HTTPS apropiado, shutdown SIGTERM. Una prueba Python actual usa un ASGI simulado; no demuestra que la compilación real sea válida. [test_http_status.py](https://github.com/deivisaherreraj/link-in-bio/blob/2ecae6970a8813aa0448e1e0c588811a63d110c4/website_frontend/tests/test_http_status.py). Medir build/arranque y comparar. No ejecutar con credenciales ni tocar datos compartidos.

**LIB-BUN-05/P1**: cuando el agente entregue el dictamen y se autorice, PR hacia desarrollo, CI y comprobación del SHA del despliegue development Railway. Sólo lectura de Supabase compartido en caso de aprobación explícita; use mock para pruebas que puedan escribir. No mezclar con Wait for CI ni reparar configuración pendiente. Promover desde desarrollo a produccion mediante PR separado y evidencia de aceptación. El soporte Railway y automatización monitor Supabase permanecen intactos.

## 6. Pruebas de aceptación propuestas (no ejecutadas)

Desde website_frontend en entorno temporal autorizado:
~~~bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy
uv run --locked pytest
uv run --locked pytest tests/test_deployment_contract.py tests/test_http_status.py
~~~

Después, en scratch únicamente, ejemplo de verificación Docker para cada variante aprobada:
~~~bash
docker build -t link-bio-bun-audit .
docker run --rm --entrypoint bun link-bio-bun-audit --version
docker run --rm -e PORT=18080 -p 127.0.0.1:18080:18080 link-bio-bun-audit
~~~
No ejecutados. Con el contenedor aislado (env sin datos reales, mocks revisados) usar navegador y curl contra loopback. Registrar respuesta 200 /ping y portada, GET/HEAD rutas reales e inexistentes con status esperado; verificar WS/filtro y shutdown. No declarar fallos de acceso a proveedor como regresiones de Bun sin separar transporte. En Docker Desktop Windows usar contenedor Linux, no confundir con Bun Windows; WSL2 Docker comparar versión/arquitectura, rutas, LF de start.sh y build sin secretos.

| Gate | Aceptación |
|---|---|
| G0 | Binario objetivo exacto, imagen oficial confirmada; versiones Python/uv/Reflex inalteradas |
| G1 | Ruff, mypy y pytest completos; lock reproducible y test contrato nuevo correcto |
| G2 | Build frío y repetido correcto; assets generados; cambios de lock explicados |
| G3 | Puerto no estándar, /ping, navegación directa, WebSocket y sesiones, 404 real, SIGTERM |
| G4 | Prueba comparativa de seguridad sin credenciales ni desactivar TLS; límites explícitos |
| G5 | CI y SHA desarrollo validados después de aprobación; documentación y rollback preparados antes de promoción |

**Rollback:** detener el ensayo, conservar imagen anterior conocida y revertir PR de pin/tests/docs. Si se hubiera promovido y falla, recuperar último despliegue sano del mismo servicio según CI_Y_DESPLIEGUE, confirmar SHA y pruebas de humo; después alinear Git mediante PR. No force-push, no restaurar DB, no cambiar RLS, no tocar cron/keep-alive. Volver al pin anterior sólo temporalmente si es imprescindible y con riesgos de seguridad explícitos.

## 7. Backlog reconciliado y límites

La auditoría integral previa del 26 dic. (INFORME_ARQUITECTURA_SOLID_LINK_IN_BIO_2026-12-26.md) sigue siendo referencia de arquitectura: monolito modular, servicios, adapters, DTO, estado reactivo y middleware. No se propone reescritura. Actualización factual: PR #19 reduced motion y PR #20 inicialización diferida de cliente Supabase/timeout de 10s ya llegaron a desarrollo; no repetir como trabajo pendiente ni suponer promoción. El offload de I/O síncrona, proyección/RLS de lectura (sólo tras comprobar contrato), DIP del lector, tipos progresivos y pruebas de slugs/GET/HEAD siguen propuestas separadas; endurecimiento Docker usuario no-root/digests/CI no se vuelve requisito masivo de la migración, aunque un digest verificado del nuevo pin ayuda. El informe no autoriza ninguna de estas tareas. Incertidumbres: versión efectiva del contenedor desplegado, compatibilidad exacta de Bun 1.5 con Reflex 0.12.1, rendimiento y disponibilidad de imágenes deben verificarse. No afirmar que Bun influye en pausa Supabase.

## 8. Prompt para agente CLI

~~~text
Actúa como Senior Python/Reflex/DevOps Architect. Lee completamente docs/proposals/2026-12-30-bun-runtime-security.es.md, documentación del repo, reglas, CI y el informe de arquitectura previo. Sólo lectura: verifica rama desarrollo, produccion, SHA y PRs actuales; confirma pin Bun y origen del runtime, lockfiles, Reflex, seguridad upstream y pruebas. Evalúa LIB-BUN-01..05 por VIABLE / VIABLE CON CAMBIOS / NO VIABLE / NO VERIFICADA; compara 1.4.5 y 1.5.0, identifica archivos y razones, planes de prueba de contenedor/WS/GET/HEAD/404/SIGTERM, riesgos, documentación, rollback y orden de PRs. Mantén Python/uv/Reflex, lock, puerto único, CI sin deploy y Railway como única ruta de publicación. No alteres repo, rama, instalación, cuenta, datos, cron ni configuración. No ejecutes pruebas que cambien sistemas o usen credenciales reales. Entrega el dictamen con evidencias, pruebas propuestas y espera autorización expresa.
~~~

## Anexo de actualización — 31 de diciembre de 2026

**Importación documental: 31 de diciembre de 2026.** El informe original permanece como referencia fechada; los hallazgos se contrastaron estáticamente con [desarrollo be4970a](https://github.com/deivisaherreraj/link-in-bio/commit/be4970adee1b20e1f31c3a9b3744d0493691b22c) y [produccion ee3bb93](https://github.com/deivisaherreraj/link-in-bio/commit/ee3bb93592dd63e73f1a0107ebc4474f3b44ab69). No se ejecutaron nuevas pruebas, no se verificó el SHA desplegado y no se autoriza la implementación. Los estados del cuerpo describen evidencias históricas, no cambian automáticamente el estado YAML ni acreditan verificación de una propuesta completa.

Se confirmó que [Dockerfile L1–14](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/Dockerfile#L1-L14) sigue copiando Bun 1.4.4 con REFLEX_USE_SYSTEM_BUN=true, y [pyproject L6–15](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/pyproject.toml#L6-L15) conserva Reflex 0.12.1. Probar primero candidato 1.4.5 y después 1.5.0 si es viable, sin mezclar actualización de [Reflex post1](2026-12-23-reflex-post1-compatibility.es.md) ni el hardening independiente. Las versiones son candidatos históricos; revalidar fuente oficial vigente al ejecutar. No se ha probado una imagen nueva. Referencias a pruebas, plan y rollback del informe original se mantienen válidas como propuestas.

| Fecha | Estado | Decisión |
| --- | --- | --- |
| 2026-12-30 | proposed | Informe v1.0 y plan de validación. |
| 2026-12-31 | proposed | Importación, verificación estática del pin y límites. |
