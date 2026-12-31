# Ambientes y promoción de cambios

## Servicios

| Uso | Servicio Railway | Rama prevista | URL |
| --- | --- | --- | --- |
| Producción pública | `link-in-bio` | `produccion` | [Producción](https://link-in-bio-production.up.railway.app/) |
| Desarrollo y pruebas | `link-in-bio-desarrollo` (antes `link-in-bio-reflex-trial`) | `desarrollo` | [Desarrollo](https://link-in-bio-reflex-trial-production.up.railway.app/) |

Los servicios están separados, pero comparten el entorno `production` de Railway y el acceso de lectura a Supabase. Desarrollo puede suspenderse por inactividad y conserva su URL original. **No usar ese servicio para probar escrituras o migraciones:** primero aislar datos y credenciales. No copiar valores sensibles al repositorio.

Ambos se construyen desde `website_frontend` y usan el modo nativo de un solo puerto y `/ping` como chequeo de salud. La rama de ensayo `prueba/reflex-0.12.1-puerto-unico` es una referencia histórica, no un destino para cambios nuevos. La [guía de despliegue](CI_Y_DESPLIEGUE.md) explica cómo verificar la rama y el commit que realmente se desplegó.


## Integración y promoción

Consultar la [política de ramas](../../docs/BRANCHING.md) como fuente de verdad
para nombres, reglas de GitHub, secuencia de PRs, promociones y recuperación del
workflow. Esta guía se limita a la operación de los servicios.

- Antes de promover un cambio funcional, confirmar en desarrollo el SHA exacto
  que se probó. Revisar `/ping`, portada y la funcionalidad afectada.
- Un CI verde no demuestra que Railway ejecute el commit nuevo.
- Tras una promoción aprobada, verificar CI de tipo `push`, servicio, SHA
  efectivo y pruebas de humo de producción.
- Si Railway no inicia el despliegue, seguir el procedimiento de [CI y operación](CI_Y_DESPLIEGUE.md);
  no aplicar cambios de configuración pendientes como atajo.
