# GitHub valida; Railway despliega

GitHub Actions valida y protege los merges; Railway construye y ejecuta la aplicación. Se retiró **Deploy to Railway** en el [PR #2](https://github.com/deivisaherreraj/link-in-bio/pull/2) para no mantener dos rutas de despliegue ni credenciales de Railway en CI. No reactivar el Action antiguo como solución temporal.

## Cambios y archivos

| Pieza | Qué cambió y por qué |
| --- | --- |
| `.github/workflows/ci-link-in-bio.yml` | **CI · Link in Bio** verifica PR y pushes a `desarrollo` y `produccion`; permite ejecución manual. Usa Python 3.12, uv fijado y `uv.lock`. Solo lee el repositorio; no despliega ni usa secretos de Railway. |
| `.github/workflows/deploy-railway.yml` | Retirado para evitar un segundo camino de despliegue. Antes de eliminar credenciales antiguas, comprobar si otro workflow las utiliza. |
| `.github/workflows/branch-policy.yml` (antes `origen-promocion.yml`) | Separa del CI de código dos checks basados solo en metadatos: origen para `produccion` y nombre de rama para `desarrollo`. La autorización del nuevo archivo y su transición se describen en [Política de ramas](../../docs/BRANCHING.md); no confundir el cambio de nombre en desarrollo con su activación en producción. |
| `website_frontend/tests/test_deployment_contract.py`, `website_frontend/tests/test_promotion_origin.py` | Cubren el contrato de despliegue y ejecutan los pasos reales del shell para origen y nombre de rama; no dependen de una cuenta Railway. |
| `README.md`, `website_frontend/docs/` | El README enlaza las guías; los documentos de Reflex conservan los archivos y las razones de cada cambio de runtime. |

Validación local desde `website_frontend`, con el mismo orden que en CI:

```bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy
uv run --locked pytest
```

## Lista de verificación al desplegar

1. **Antes de fusionar:** confirmar que los checks requeridos del PR aprobaron y que el cambio funcional fue probado en desarrollo. Anotar el SHA actual de producción como referencia de recuperación.
2. **Después del merge:** verificar el CI del `push` y consultar **Deployments** en el servicio correcto. Confirmar que el SHA coincide con el commit fusionado, no solo que hay un despliegue verde. `/ping` comprueba salud del proceso; no confirma la versión ni la disponibilidad de Supabase.
3. **Pruebas de humo:** verificar `/ping` y portada por HTTPS; confirmar destacados, filtro interactivo de `/blog` y apertura y recarga de un artículo directo si el cambio los afecta. Verificar que la ruta inexistente de prueba y las rutas privadas se comporten como indica la [guía de Reflex](REFLEX_PUERTO_UNICO.md). Hacer pruebas de lectura, sin tocar datos reales.
4. **Si no se inicia el despliegue:** revisar primero la rama en **Settings → Source**, el historial y posibles filtros o cambios pendientes. Si no hay despliegue para ese SHA y se autoriza uno manual, desplegar exactamente el commit aprobado, sin aplicar cambios pendientes ni fijar la fuente a ese SHA. Confirmar de nuevo SHA, estado y `/ping`.

## Estado verificado al 20 de diciembre de 2026 (Colombia)

- **Producción:** el CI aprobó para `94d8941` tras el [PR #4](https://github.com/deivisaherreraj/link-in-bio/pull/4). Como no apareció un despliegue automático para ese commit, se desplegó manualmente ese SHA; Railway marcó el despliegue exitoso y portada y `/ping` respondieron HTTP 200. Esto no identifica la causa por la que no arrancó el automático.
- **Desarrollo:** Railway mostró el despliegue de `5189fcc` con origen `desarrollo`; al revisar el estado, la configuración consultada no devolvió la rama de disparo y no había un despliegue posterior del último HEAD de GitHub. Antes de una promoción con cambios de código, cotejar **Source** y el SHA desplegado. No asumir que la conexión se rompió ni que el último commit ya se ejecutó.
- **Wait for CI:** no está activo en producción. Existe una configuración pendiente, distinta del intento original que no persistió. El caso de soporte sigue abierto. No aplicar esa configuración durante un despliegue de código. Mientras tanto GitHub sí exige CI antes del merge; eso no sustituye el control de Railway sobre el CI del `push`.
- **Supabase:** el monitor externo de solo lectura es temporal y funciona aparte de CI, Railway y del cron interno, que no se modificó. Una lectura válida de destacados comprueba acceso a los datos en ese momento; no garantiza que el plan Free no pause el proyecto. Ante fallos, revisar el estado del proyecto, permisos de lectura y comportamiento de la portada antes de cambiar la app.

## Recuperación y cierre

- Si la aplicación falla en producción, volver al último despliegue sano **del mismo servicio** desde Railway, si está disponible. Verificar el SHA restaurado y las pruebas de humo. Luego preparar un PR de reversión por el flujo normal para alinear Git con lo desplegado. No hacer *force push*.
- Si solo falla la integración GitHub–Railway, conservar el despliegue sano. Registrar horas en UTC, rama y SHA, resultado del CI y estado del despliegue. Guardar las referencias privadas en soporte; no pegar credenciales ni IDs internos en el repo.
- Cuando soporte confirme una solución de [Wait for CI](https://docs.railway.com/deployments/github-autodeploys#wait-for-ci), probar primero en desarrollo. Dar el incidente por cerrado solo cuando el ajuste persista y se compruebe la relación entre un push nuevo, su CI y el despliegue correcto.
