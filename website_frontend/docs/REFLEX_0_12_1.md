# Actualización de Link in Bio a Reflex 0.12.1

## Alcance y motivo

Se actualiza Reflex de 0.8.28.post1 a 0.12.1 sin cambiar la arquitectura de producción. Railway conserva un puerto público atendido por Caddy. Caddy sirve el frontend exportado y solo reenvía las rutas necesarias al backend Reflex, que escucha en 127.0.0.1:8000. No se cambian las variables de Railway, las políticas de Supabase ni el workflow existente.

La actualización incorpora las sesiones de navegador de Reflex 0.12 y las correcciones de rutas y apagado de 0.12.1. El cierre normal del contenedor no forma parte de este cambio: se conserva el STOPSIGNAL anterior. No se mezclan cambios de arquitectura con el salto de versión.

- [Notas 0.12.0](https://github.com/reflex-dev/reflex/releases/tag/v0.12.0)
- [Notas 0.12.1](https://github.com/reflex-dev/reflex/releases/tag/v0.12.1)

## Archivos y decisiones

| Archivo | Cambio y motivo |
| --- | --- |
| pyproject.toml | Fija Reflex a 0.12.1 para evitar actualizaciones implícitas. |
| uv.lock | Registra el conjunto de dependencias Python de esa versión. La instalación sigue siendo con uv sync --locked. |
| reflex.lock/bun.lock y reflex.lock/package.json | Registran dependencias frontend de Reflex; Bun se fija a la versión esperada por Reflex. |
| Dockerfile | Conserva Caddy, la exportación del frontend durante el build y el backend separado. Elimina argumentos de build que no usa la app; configura Bun y mantiene las credenciales fuera del build. |
| .dockerignore | Excluye archivos .env para evitar copiar credenciales en la imagen. |
| Caddyfile | Extrae la configuración del Dockerfile. Reenvía el WebSocket exacto y la ruta de sesión nueva; el resto de APIs personalizadas sigue sin publicarse. Resuelve los HTML exportados y el acceso directo a artículos del blog. |
| start.sh | Declara el origen HTTPS de Railway para la sesión de navegador, inicia Caddy y mantiene Reflex en loopback. |
| website_frontend/views/system_page.py | Acota el tipo de color a los tres valores Radix que ya usa la app. |
| tests/state/test_page_state.py y tests/views/test_blog_pages.py | Inicializan el estado por la vía de Reflex, compatible con las comprobaciones de 0.12. |
| tests/test_deployment_contract.py | Protege el contrato de Caddy y backend separado. |
| docs/REFLEX_0_12_1.md | Documenta el motivo, los cambios, las comprobaciones y la reversión. |

## Verificación y reversión

- Desde website_frontend: ejecutar uv sync --locked --dev, Ruff, mypy y pytest.
- Construir desde website_frontend y ejecutar la imagen con el puerto público 8080. Comprobar /ping, /, un proyecto devuelto por Supabase, el filtro interactivo de /blog, el enlace directo /blog/estructurar-api-net-saas y su recarga. Confirmar que /featured no expone la API privada.
- En Railway verificar el commit activo y repetir los controles en HTTPS. Si los eventos o los datos fallan, revertir el commit de actualización para que Git y Railway vuelvan a coincidir con la versión anterior; 4275f96 es la referencia previa. No sobrescribir el historial.
- No introducir secretos como argumentos de build. Para conservar las sesiones entre reinicios, configurar REFLEX_SECRET_KEY como secreto de Railway en una operación aparte. Si no está configurada, Reflex genera una clave temporal.

## Ensayo separado: puerto único nativo

La rama prueba/reflex-0.12.1-puerto-unico quita Caddy para que Reflex sirva frontend y backend en el mismo puerto y proceso. No forma parte de este cambio. Para promocionarla más adelante, validar el contenedor, las sesiones HTTPS y los datos reales de Supabase en un servicio de ensayo antes de cambiar producción.

## Resultado antes de publicar

Ruff (formato y lint), mypy y 168 pruebas de pytest pasaron. También se exportó el frontend estático y se levantaron Caddy y el backend por separado. Chromium confirmó la portada con un registro servido por un simulador local de Supabase, el filtro del blog por WebSocket, una sesión de navegador con HTTP 200, acceso y recarga directa del artículo y que /featured devuelve 404 por el proxy. La validación de Docker y Supabase real corresponde al despliegue de Railway; no se usaron credenciales reales en el ensayo local.
