# Link in Bio: modo nativo de un solo puerto

**Estado actual:** producción ya usa Reflex 0.12.1 en modo nativo de un solo puerto. La descripción inicial se conserva como registro del ensayo previo a la migración. Para operar los servicios y promover cambios, consultar [Ambientes y ramas](AMBIENTES_Y_RAMAS.md) y [CI y operación](CI_Y_DESPLIEGUE.md).

## Qué cambia y por qué

La rama de prueba partió de la actualización de Reflex 0.12.1 ya validada con Caddy. El despliegue anterior ya exponía un puerto público, pero Caddy y Reflex funcionaban por separado dentro del contenedor. En esta variante, Reflex sirve por sí mismo el HTML, los assets y el backend, incluidos los eventos WebSocket, en el mismo puerto. Durante el ensayo se quitó Caddy solo de la variante; después se promovió ese modo a producción.

## Archivos y decisiones

| Archivo | Motivo |
| --- | --- |
| Dockerfile | Mantiene Python, uv, Bun y las dependencias fijadas. Inicia Reflex sin Caddy y no pasa secretos al build. |
| start.sh | Respeta PORT de Railway (8080 local por defecto), configura el origen de la sesión en HTTPS y entrega SIGTERM a Reflex mediante exec. |
| Caddyfile | Se elimina solo en esta rama: ya no hay proxy dentro del contenedor. |
| rxconfig.py | Si no hay API_URL explícita, Reflex calcula la URL del backend a partir del puerto activo. |
| website_frontend/website_frontend.py | La API FastAPI personalizada se conserva en desarrollo, no se monta en el servicio público. |
| website_frontend/shared/http_status.py | Conserva HTTP 404 en rutas inexistentes que recibían HTML de respaldo con 200. Usa el catálogo del blog para reconocer artículos válidos y no toca JSON, WebSocket, assets ni redirecciones. |
| tests/test_deployment_contract.py y tests/test_http_status.py | Comprueban el arranque de un solo puerto, el 404 y que las respuestas de la aplicación que no son de respaldo se mantengan. |

Los comentarios dentro de los archivos explican el motivo de cada decisión, en particular dónde van los secretos, cómo se determina el puerto y qué tráfico no debe modificar el adaptador. La [guía de la actualización con Caddy](REFLEX_0_12_1.md) sigue disponible como registro del despliegue anterior.

## Prueba en un servicio aislado

Desde website_frontend:

    docker build -t link-in-bio-native .
    docker run --rm -p 127.0.0.1:8080:8080 -e PORT=8080 link-in-bio-native

En Railway, usar un servicio separado apuntando a esta rama; no cambiar la rama del servicio actual. Configurar el acceso de solo lectura a Supabase mediante variables de ejecución. Para conservar sesiones entre reinicios, definir REFLEX_SECRET_KEY como secreto del entorno. Confirmar el tiempo de arranque, el HTML y WebSocket en el mismo dominio HTTPS, la sesión, los proyectos reales en portada, los artículos por enlace directo y el HTTP 404 de las rutas inexistentes. Medir el apagado del contenedor: el ensayo local del proceso no sustituye la verificación del servicio desplegado.

## Resultado de esta implementación

- Ruff (formato y lint), mypy y 180 pruebas de pytest pasaron.
- Chromium ejecutó el arranque mediante start.sh en PORT=18123: portada con un registro de Supabase simulado, cookie HttpOnly, filtro reactivo a través del WebSocket del mismo puerto y artículo accesible directamente y al recargar.
- GET y HEAD devuelven 404 para rutas inexistentes y para las rutas FastAPI que no son públicas. /ping sigue respondiendo 200. El proceso local cerró normalmente con SIGTERM.
- En esta fase local aún faltaba validar la imagen Docker en Railway con HTTPS y datos reales. Esa comprobación se hizo en la fase siguiente.

## Resultado del ensayo en Railway

El 19 de diciembre de 2026 (hora de Colombia), Railway construyó y ejecutó la imagen del commit `f5d2033` en un servicio separado, fijado a ese commit. La instancia comenzó a escuchar en el puerto 8080 unos 43 segundos después del inicio de la réplica; `/ping` superó el health check unos 48 segundos después del inicio. Son mediciones de ese arranque, no una garantía de tiempo de arranque.

- La portada cargó el perfil y cuatro proyectos desde Supabase real. El filtro del blog cambió la lista y un artículo abrió y recargó directamente.
- HTTPS entregó una cookie `Secure` y `HttpOnly`. El WebSocket negoció Reflex 0.12.1 en el mismo dominio. `/ping` y las páginas conocidas respondieron 200; las rutas inexistentes y la API no pública respondieron 404 tanto para GET como para HEAD.
- Producción conservó el despliegue con Caddy. Solo el servicio de ensayo quedó configurado para suspenderse por inactividad. El apagado con SIGTERM se verificó localmente, no en Railway. Las sesiones del ensayo usan una clave temporal; un despliegue persistente debe configurar su propia `REFLEX_SECRET_KEY`.

## Paso a producción

La migración aplica el mismo código que se validó en el ensayo, sin cambiar el dominio ni la base de datos. El servicio principal conserva una réplica y sigue sirviendo `PORT=8080`. Se configura `/ping` con hasta 180 segundos de espera para que Railway no sustituya el despliegue activo hasta que arranque el contenedor nuevo. `REFLEX_DEPLOY_URL` coincide con el origen HTTPS público y `REFLEX_SECRET_KEY` se configura únicamente en Railway, sin guardar su valor en el repositorio.

Después de desplegar, comprobar el commit activo, los proyectos y el perfil cargados desde Supabase, los WebSockets en el mismo dominio, la cookie de sesión HTTPS, el filtro del blog, la recarga directa de un artículo y el HTTP 404 de las rutas que no se publican. Si la versión nueva falla, la referencia estable anterior es `d549568` (Reflex 0.12.1 con Caddy). Volver a ese despliegue en Railway y revertir el cambio de arquitectura en Git sin reescribir el historial. Después del ensayo, el servicio de pruebas se renombró a `link-in-bio-desarrollo`; el estado actual y la rama prevista están en la [guía de ambientes](AMBIENTES_Y_RAMAS.md).
