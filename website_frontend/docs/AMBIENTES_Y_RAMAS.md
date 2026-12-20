# Ambientes y promoción de cambios

## Servicios y aislamiento actual

| Uso | Servicio Railway | Rama GitHub | URL |
| --- | --- | --- | --- |
| Producción pública | `link-in-bio` | `produccion` | [Producción](https://link-in-bio-production.up.railway.app/) |
| Desarrollo y pruebas | `link-in-bio-desarrollo` (antes `link-in-bio-reflex-trial`) | `desarrollo` (rama destino de la configuración) | [Desarrollo](https://link-in-bio-reflex-trial-production.up.railway.app/) |

Hoy son servicios separados dentro del mismo entorno `production` de Railway. No es un entorno Railway independiente ni una base de datos separada. El servicio de desarrollo puede dormir cuando está inactivo y su primera carga puede tardar; se conserva su URL existente y su acceso de lectura a Supabase. No usar esta configuración compartida para probar escrituras o migraciones. Si eso hace falta, provisionar datos y credenciales aislados primero.

Ambos servicios usan el Dockerfile de `website_frontend`, Reflex en puerto único y `/ping` como chequeo de salud. No copiar variables sensibles a GitHub ni a la documentación. La rama `prueba/reflex-0.12.1-puerto-unico` queda como referencia histórica y para recuperación del servicio de pruebas.

## Flujo recomendado

`feature/<area>/<tema> → desarrollo → produccion`

1. Crear la rama desde `desarrollo`. Ejemplos: `feature/ci/mejorar-checks`, `feature/ui/tarjetas-proyectos`. Si hace falta coordinar una versión, usar `release/<version>`; para correcciones normales basta una feature.
2. Abrir PR hacia `desarrollo` y esperar Ruff, mypy y pytest en verde antes de fusionar. Mantener el workflow de GitHub dedicado solo a verificaciones y dejar el despliegue en Railway.
3. En el servicio de desarrollo, verificar que Railway desplegó el commit esperado, que `/ping` responda y que la portada, las interacciones y la lectura de destacados funcionen.
4. Abrir PR de `desarrollo` a `produccion`, esperar el CI de ese PR y promocionar con **merge commit** (si está habilitado). Entre ramas permanentes conserva el ancestro común y hace más claras las siguientes promociones. Evitar unir cambios no validados en este PR.
5. Confirmar el CI del push, el despliegue y `/ping` en producción. No usar producción para probar cambios de código o configuración.

**Importante:** hasta que se resuelva el [incidente de Wait for CI](https://station.railway.com/questions/wait-for-ci-turns-off-after-applying-the-9d8d1ce7), no asumir que Railway bloquea el despliegue automático por un CI fallido. El control previo es revisar el resultado **antes** de fusionar. Este flujo no cambia por sí solo las reglas de protección de ramas en GitHub.

## Validación del origen de promoción

El check **Origen de promoción** permite únicamente PRs a `produccion` cuya rama de origen sea `desarrollo` del mismo repositorio. No acepta PRs directos de una feature ni una rama homónima de un fork. GitHub toma el workflow de la rama base (`pull_request_target`): compara metadatos, no hace checkout ni ejecuta código del PR y no pide permisos al token.

Para incorporarlo sin bloquear la primera promoción: primero fusionar el workflow mediante el PR normal de `desarrollo` a `produccion`, luego comprobar que el check se ejecuta y reporta su resultado en PRs hacia `produccion`. Solo entonces exigir **Origen de promoción** en un ruleset separado que aplique únicamente a `produccion`, seleccionando GitHub Actions como origen si está disponible. Mantener **Ruff, mypy y pytest** como check obligatorio de ambas ramas; no exigir Origen de promoción en `desarrollo`.

Si falta el check de origen, revisar en GitHub que el PR tenga base `produccion` y que el workflow esté en esa rama. Un CI verde no sustituye el check de origen. Si el check se ejecuta y falla, cerrar el PR directo y abrir uno hacia `desarrollo`; no omitir la protección para fusionarlo.
