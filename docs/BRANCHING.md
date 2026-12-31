# Política de ramas

El repositorio utiliza un modelo de integración y promoción controlada:

```text
feature/<área>/<tema> → desarrollo → produccion
```

La política de este documento se aplica a los cambios de código, CI y documentación.
La guía de [ambientes y operación](../website_frontend/docs/AMBIENTES_Y_RAMAS.md)
describe los servicios Railway y las comprobaciones de despliegue.

## `produccion`

Rama estable y predeterminada; representa los cambios aprobados para publicar.

- Recibe cambios solo mediante un PR desde `desarrollo` del mismo repositorio.
- No recibe features ni ramas homónimas de forks directamente.
- Exige **Ruff, mypy y pytest** y **Origen de promoción**.
- Prohibidos el push directo, el force push y la eliminación; la regla de PR aplica también a administradores sin bypass.
- Revisar el diff completo de la promoción y las pruebas de desarrollo antes de fusionar. CI verde no demuestra que Railway haya desplegado el commit.
- Usar *merge commit* entre las dos ramas permanentes para conservar sus ancestros.

## `desarrollo`

Rama de integración y pruebas, origen de las nuevas features.

- Recibe cambios mediante PRs de ramas con el formato descrito a continuación (incluidas contribuciones con nombre válido desde forks).
- Exige **Ruff, mypy y pytest** y **Nombre de rama de integración**.
- Prohibidos el push directo, el force push y la eliminación; conservar la protección base.
- Validar comportamiento y SHA en el servicio de desarrollo antes de promover cambios funcionales.

## `feature/<área>/<tema>`

Ramas temporales de cambios autocontenidos, creadas desde la versión más reciente de `desarrollo`.

El área y el tema usan letras ASCII minúsculas y dígitos. En el área se aceptan guiones internos simples; en el tema se aceptan guiones y puntos internos simples. No se aceptan separadores consecutivos, en los extremos, mayúsculas, tildes, guiones bajos o un nivel adicional.

Ejemplos válidos:

```text
feature/ci/branch-governance
feature/ui/tarjetas-proyectos
feature/release/v1.2.0
```

Ejemplos inválidos: `feature/ci`, `feature/UI/tema`, `feature/ui/tema--nuevo`, `feature/ui/tema/subtema`, `feature/ui/tema_`.

- Abrir el PR a `desarrollo` con motivo, alcance, archivos afectados, pruebas y recuperación.
- Mantener los comentarios pertinentes y actualizar el documento operativo cuando cambie el comportamiento.
- Preferir squash merge para una feature autocontenida. Eliminar una rama temporal solo después de confirmar su integración y verificar que no contiene trabajo pendiente; nunca borrar ramas permanentes.
- Si el nombre es inválido, crear una rama válida desde el commit correspondiente, abrir un PR nuevo, enlazar el anterior y decidir su cierre sin reescribir el historial.

## Controles efectivos

| Ruleset activo | Alcance |
| --- | --- |
| [PR y CI](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30063195) | Ambas ramas: PR obligatorio, **Ruff, mypy y pytest**, bloqueo de eliminación y force push. |
| [Nombre de rama de integración](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30137937) | Solo `desarrollo`: exige **Nombre de rama de integración**. |
| [Origen de promoción](https://github.com/deivisaherreraj/link-in-bio/settings/rules/30084144) | Solo `produccion`: exige **Origen de promoción**; solo `desarrollo` del mismo repositorio. |

Las reglas requieren checks de GitHub Actions y no actores de bypass. Actualmente
no exigen aprobación de otro mantenedor ni que la rama esté estrictamente
actualizada; revisar PR y diff igualmente. Revalidar la configuración efectiva
antes de modificar los rulesets. No afirmar que un check de CI por sí solo
impide un push: esa protección la aporta el ruleset.

### Workflow de política

`.github/workflows/branch-policy.yml` (antes `origen-promocion.yml`) conserva los dos nombres
exactos de los checks requeridos. Usa
[`pull_request_target`](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
para obtener el workflow confiable de la rama predeterminada del repositorio
base, aunque el PR tenga como destino `desarrollo`.

Una única tarea con nombre dependiente de la base evita que una tarea omitida
satisfaga por error el check de la otra rama. El workflow solo consume metadatos
del evento, usa `permissions: {}` y no descarga, ejecuta ni compila contenido de
un PR; tampoco lee secretos. No agregar acciones de terceros ni checkout
en este workflow. CI normal conserva su evento y permisos de solo lectura.

Comprobar la implementación real sin depender de Railway desde `website_frontend`:

```bash
uv run --locked pytest tests/test_promotion_origin.py
```

### Transición del nombre del workflow (requiere aprobación separada)

Mientras el cambio solo esté en una feature o en `desarrollo`, los PRs reales
siguen ejecutando el archivo autorizado en `produccion`, actualmente
`.github/workflows/origen-promocion.yml`. La prueba local del nuevo YAML no
demuestra que GitHub lo haya activado.

1. Antes de promover el cambio a producción, inspeccionar la
   [política de Actions](https://github.com/deivisaherreraj/link-in-bio/settings/actions/rules/37152)
   que autoriza específicamente el archivo anterior y el evento `pull_request_target`.
2. Con autorización expresa, preautorizar únicamente
   `.github/workflows/branch-policy.yml` para ese evento, conservando la excepción
   anterior durante la transición. Si la configuración no permite esta coexistencia,
   detener la promoción y acordar un procedimiento controlado, sin debilitar reglas.
3. Mantener los tres rulesets y sus nombres de checks. Promover solo tras revisar
   todo el diff entre las ramas permanentes, incluida cualquier feature pendiente.
4. Desde la rama predeterminada ya actualizada, verificar que un PR válido hacia
   desarrollo y uno inválido publiquen el check correcto; comprobar también el
   origen válido y directo inválido hacia producción. No fusionar los PRs de prueba.
5. Solo tras verificar las cuatro comprobaciones, retirar la excepción anterior
   con aprobación y documentar los resultados. Si un check no aparece o falla,
   conservar la protección base; investigar archivo, autorización, evento y
   fuente del check. No relajar la seguridad ni usar un check alternativo como atajo.

Si se necesita revertir, conservar/restaurar primero la autorización del archivo
anterior y preparar una reversión por PR con los mismos controles. No hacer
force push ni deshabilitar los checks para desbloquear una promoción.

## Flujo operativo

1. Actualizar la rama local `desarrollo`; crear una feature.
2. Preparar cambios y pruebas; abrir PR de integración.
3. Esperar los checks requeridos y revisar el diff; fusionar solo con aprobación.
4. Para cambios funcionales, validar el SHA desplegado en desarrollo y las pruebas de humo descritas en [ambientes](../website_frontend/docs/AMBIENTES_Y_RAMAS.md).
5. Revisar todos los cambios pendientes y abrir PR `desarrollo → produccion` solo con aprobación de promoción.
6. Confirmar CI, merge commit, SHA desplegado y pruebas de humo en producción. Si las ramas divergen, revisar el contenido y acordar una sincronización protegida; no hacer push directo ni force push.

## Evidencia histórica

- [PR #4](https://github.com/deivisaherreraj/link-in-bio/pull/4) incorporó el workflow original a producción. [PR #5](https://github.com/deivisaherreraj/link-in-bio/pull/5) rechazó un origen directo aun con CI verde; [PR #7](https://github.com/deivisaherreraj/link-in-bio/pull/7) validó una promoción desde desarrollo.
- [PR #13](https://github.com/deivisaherreraj/link-in-bio/pull/13) llevó la validación del nombre a la rama predeterminada. [PR #14](https://github.com/deivisaherreraj/link-in-bio/pull/14) bloqueó una feature inválida con mayúsculas; [PR #15](https://github.com/deivisaherreraj/link-in-bio/pull/15) validó una feature correcta. Los PRs de prueba se cerraron sin fusionarse.
- Esa evidencia corresponde al workflow anterior; no equivale a verificar la activación del archivo renombrado.

## Propuestas y documentación

La documentación operativa describe lo implementado. Las evaluaciones, mejoras,
propuestas de pruebas y sus decisiones se registran en
[`docs/proposals/`](proposals/README.md); no autorizan por sí solas una implementación.
