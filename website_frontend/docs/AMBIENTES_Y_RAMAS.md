# Ambientes y promoción de cambios

## Servicios

| Uso | Servicio Railway | Rama prevista | URL |
| --- | --- | --- | --- |
| Producción pública | `link-in-bio` | `produccion` | [Producción](https://link-in-bio-production.up.railway.app/) |
| Desarrollo y pruebas | `link-in-bio-desarrollo` (antes `link-in-bio-reflex-trial`) | `desarrollo` | [Desarrollo](https://link-in-bio-reflex-trial-production.up.railway.app/) |

Los servicios están separados, pero comparten el entorno `production` de Railway y el acceso de lectura a Supabase. Desarrollo puede suspenderse por inactividad y conserva su URL original. **No usar ese servicio para probar escrituras o migraciones:** primero aislar datos y credenciales. No copiar valores sensibles al repositorio.

Ambos se construyen desde `website_frontend` y usan el modo nativo de un solo puerto y `/ping` como chequeo de salud. La rama `prueba/reflex-0.12.1-puerto-unico` se conserva como referencia histórica, no como destino para cambios nuevos. La [guía de despliegue](CI_Y_DESPLIEGUE.md) explica cómo verificar la rama y el commit que realmente se desplegó.

## Flujo de trabajo

`feature/<área>/<tema> → desarrollo → produccion`

1. Crear la rama desde `desarrollo`. Ejemplos: `feature/ci/mejorar-checks`, `feature/ui/tarjetas-proyectos`. Si se necesita preparar una versión, usar `feature/release/v1.2.0` (sustituir la versión) y pasar también por `desarrollo`.
2. Abrir un PR a `desarrollo` con el motivo, los archivos afectados, la prueba ejecutada y cualquier paso de recuperación. Esperar **Ruff, mypy y pytest** y **Nombre de rama de integración** en verde. Para una feature autocontenida se puede usar *squash merge*.
3. Si cambia el comportamiento de la app, confirmar en el servicio de desarrollo el SHA exacto que se probó. Revisar `/ping`, portada y la funcionalidad afectada. No tomar un CI verde como evidencia de que Railway ejecuta el commit nuevo.
4. Abrir un PR de `desarrollo` a `produccion`. Revisar el diff completo: el PR promociona todos los cambios incluidos en esa rama. Esperar **Ruff, mypy y pytest** y **Origen de promoción**. Usar *merge commit* entre las dos ramas permanentes para conservar su historia compartida.
5. Tras fusionar, verificar CI de tipo `push`, servicio, SHA efectivo y pruebas de humo en producción. Si Railway no inicia el despliegue, seguir el procedimiento de [CI y operación](CI_Y_DESPLIEGUE.md); no aplicar cambios de configuración pendientes como atajo.

## Qué hace cumplir GitHub

| Control | Alcance y comportamiento |
| --- | --- |
| [Link in Bio · PR y CI](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30063195) | `desarrollo` y `produccion`: PR obligatorio, **Ruff, mypy y pytest** requerido desde GitHub Actions, sin *force push* ni eliminación de las ramas protegidas. |
| [Link in Bio · Nombre de rama de integración](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30137937) | Solo `desarrollo`: exige **Nombre de rama de integración** desde GitHub Actions. |
| [Link in Bio · Origen de promoción](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30084144) | Solo `produccion`: exige **Origen de promoción** desde GitHub Actions. El origen válido es `desarrollo` del mismo repositorio; una rama directa o una rama homónima de un fork no cumple el flujo. |
| [Link in Bio · Evento de promoción](https://github.com/deivisaherreraj/link-in-bio/settings/actions/rules/37152) | Política de Actions independiente y limitada a `.github/workflows/origen-promocion.yml` y al evento `pull_request_target`. No habilita ese evento para otros workflows. |

Con [`pull_request_target`](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target), GitHub carga este workflow desde la rama predeterminada del repositorio base (`produccion`), incluso para PRs hacia `desarrollo`. Por eso un cambio al workflow presente solo en `desarrollo` se comprueba con pruebas unitarias de CI, pero no cambia lo que ejecutan los PRs reales hasta su promoción. El workflow compara únicamente metadatos del PR. Mantener `permissions: {}`; no hacer *checkout* de la rama propuesta, ejecutar su código ni añadir secretos. El check independiente **Nombre de rama de integración** valida PRs hacia `desarrollo`. Acepta exactamente tres tramos `feature/<área>/<tema>`; el área y el tema usan letras ASCII minúsculas y dígitos con guiones internos simples; solo el tema admite también puntos internos simples (por ejemplo, en una versión). No acepta mayúsculas, tildes, guiones bajos, separadores en los extremos ni subdirectorios extra. Acepta forks con nombres válidos; los controles existentes sobre el contenido no cambian.

**Evidencia:** [PR #4](https://github.com/deivisaherreraj/link-in-bio/pull/4) incorporó el workflow a producción. El [PR #5](https://github.com/deivisaherreraj/link-in-bio/pull/5) desde una feature falló el check requerido aun con CI en verde. El [PR #7](https://github.com/deivisaherreraj/link-in-bio/pull/7) desde `desarrollo` quedó habilitado para fusionar con los checks aprobados. Ambos PR de verificación se cerraron sin fusionar.

### Si falta o falla el check de origen

- **Falla:** verificar que el PR se abra desde `desarrollo` del mismo repositorio. Si salió de una feature, abrir el PR hacia `desarrollo` en lugar de saltar el control.
- **No aparece o queda en espera:** comprobar base, reglas efectivas, origen del check y el resultado de **Promoción a producción** en Actions. En un repositorio público GitHub [restringe `pull_request_target` por defecto](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target#default-policy-for-pull_request_target); revisar la política limitada a este archivo, no una excepción general.
- **Recuperación:** si una incidencia del check impide promover cambios válidos, intervenir solo con autorización. Deshabilitar temporalmente el ruleset de **Origen de promoción**, no la protección base de PR y CI. Restaurarlo tras repetir la prueba positiva y negativa.

### Si falta o falla el check de nombre

- **Nombre inválido:** crea una rama que cumpla el formato desde el mismo commit, publícala y abre un PR nuevo a `desarrollo` enlazando el anterior. No se cierra automáticamente el PR original ni se necesita forzar ningún push.
- **No aparece:** comprueba que la base sea `desarrollo`, que el workflow correspondiente esté en la rama predeterminada y que GitHub Actions sea el origen del check requerido. Revisa la excepción limitada al archivo y al evento; no amplíes permisos para resolverlo.
- **Recuperación autorizada:** si una incidencia bloquea PRs válidos, deshabilita temporalmente solo la regla **Nombre de rama de integración**. Conserva la protección base de PR y CI y la regla de origen de producción. Restaura la regla tras verificar un caso válido y uno inválido, sin fusionar los PRs de prueba.

**Evidencia de integración:** el [PR #13](https://github.com/deivisaherreraj/link-in-bio/pull/13) llevó el workflow actualizado a la rama predeterminada. Con la regla activa, el [PR #14](https://github.com/deivisaherreraj/link-in-bio/pull/14) con mayúsculas quedó bloqueado por el check requerido aunque su CI aprobó. El [PR #15](https://github.com/deivisaherreraj/link-in-bio/pull/15), con nombre válido, tuvo ambos checks en verde y se pudo fusionar. Los dos se cerraron sin fusionarse.
