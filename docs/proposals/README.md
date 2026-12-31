# Propuestas técnicas

Esta carpeta registra recomendaciones y decisiones antes, durante y después de
su evaluación e implementación. No sustituye la documentación operativa.

- Usar `YYYY-MM-DD-tema.es.md` y un ID estable, con la [plantilla](TEMPLATE.es.md).
- Cada propuesta tiene un único archivo vigente; añadir evidencias al mismo archivo
  y conservar el historial Git. Los informes del Radar que no sean viables no
  generan propuestas vacías.
- Mantener textos en español para las propuestas `.es.md`; no publicar secretos,
  rutas personales, credenciales, ni información de repositorios privados.
- Abrir un PR exclusivamente documental hacia `desarrollo` con nombre válido
  (por ejemplo `feature/docs/radar-2026-12-30`). La [política de ramas](../BRANCHING.md)
  aplica también a los informes. Aprobación del documento no implica aprobación
  de implementar o publicar.
- Mantener contexto, versiones y enlaces oficiales, evidencia del repo con SHA,
  alcance, alternativas, archivos, pruebas, riesgos, reversión e historial.
- Si la propuesta se beneficia de un ejemplo visual, usar la sección opcional de
  la plantilla: boceto ASCII, diagrama o imagen autorizada con ruta relativa y
  texto alternativo. Identificar los datos ficticios y separar el diseño propuesto
  del comportamiento verificado. Omitir la sección cuando no aporte valor y no
  añadir claves a los metadatos.

## Metadatos

El bloque YAML inicial contiene exactamente las siguientes 12 claves, una vez
cada una y sin claves adicionales. Usar escalares de una línea: cadenas entre
comillas dobles, `null` para datos todavía desconocidos y los valores de
`kind` y `status` como enumeraciones.

- `id` (único, estable), `title`, `kind` (`radar`, `improvement`, `test`, `architecture`), `status`.
- `created_at`, `updated_at`, `reviewed_by`, `reviewed_at`: usar fechas ISO
  `YYYY-MM-DD` entre comillas dobles; la fecha inicial coincide con el nombre del
  archivo y `created_at <= updated_at`. Registrar revisor y fecha juntos;
  `reviewed_at` debe estar entre ambas fechas. Los estados `reviewed`,
  `accepted`, `in_progress`, `implemented` y `verified` exigen estos datos.
- `base_commit`: SHA completo de 40 caracteres hexadecimales en minúsculas del
  commit analizado; obligatorio en propuestas reales (`null` solo en la plantilla).
- `implementation_pr`, `implementation_commit`: enlace del PR de
  implementación y SHA completo del commit de implementación cuando exista;
  no utilizar el PR exclusivamente documental como evidencia de implementación.
- `verification`: `null` si todavía no se ejecutaron comprobaciones; de lo
  contrario, una cadena de una línea entre comillas dobles, con uno de los
  prefijos `passed:`, `failed:` o `blocked:` y una referencia de evidencia
  no vacía. No usar mapas YAML ni listas. Ejemplo de formato:
  `verification: "passed: <referencia de evidencia>"` (sustituir el marcador
  por evidencia real). Registrar comandos, fecha, resultado y evidencia
  detallada en el cuerpo o historial del documento.

Para marcar `verified` se requiere el SHA completo real integrado en desarrollo
en `implementation_commit` y evidencia de pruebas de aceptación con
`verification` de prefijo `passed:`; un PR por sí solo no basta. Si el
SHA de integración aún no se conoce (p. ej., antes de un squash merge), mantener
`implemented` y registrar `verified` posteriormente mediante un PR documental.
No confundir verificación de desarrollo con publicación en producción.

| Estado | Evidencia requerida |
| --- | --- |
| proposed | Propuesta pendiente de análisis. |
| reviewed | Evaluación contra código vigente, con agente/revisor, fecha y conclusión; leer no basta. |
| accepted | Aprobación explícita del propietario para implementar, registrada en el historial. |
| in_progress | Trabajo iniciado con referencia a rama o PR. |
| implemented | Código implementado; enlace de PR o commit verificable. |
| verified | Integración y pruebas de aceptación aprobadas; SHA integrado completo en `implementation_commit` y `verification` con prefijo `passed:`. |
| deferred | Aplazamiento justificado. |
| rejected | Descarte justificado. |
| superseded | Propuesta sustituida con referencia a la nueva. |

Registrar cada transición en el historial con fecha, decisión, responsable y
evidencia. `reviewed` no autoriza pasar a `accepted`: eso corresponde al propietario.
No afirmar ejecución de pruebas ni integración sin evidencia. No confundir
`verified` en desarrollo con publicación en producción. Si se retoma una
propuesta aplazada, documentar la decisión y volver al estado apropiado.

## Uso por agentes CLI

Antes de operar sobre esta carpeta, cargar la skill local
[`proposal-workflow`](../../.agents/skills/proposal-workflow/SKILL.md)
y comprobar la [política de ramas](../BRANCHING.md). Si el agente no descubre
skills, abrir ese archivo explícitamente.

- Inventariar o priorizar propuestas es una consulta de solo lectura por defecto.
- Registrar una evaluación requiere autorización de escritura documental y
  evidencia del código vigente. No equivale a autorizar la implementación.
- Implementar únicamente el alcance seleccionado y aprobado por el propietario;
  verificar las pruebas pertinentes y actualizar la misma propuesta con evidencia.
- No fusionar, promover, cambiar cuentas ni desplegar sin autorización explícita.
- Validar el contrato de metadatos y el índice desde `website_frontend` con
  `uv run --locked pytest tests/test_proposal_metadata.py`. Es una comprobación
  estructural; no prueba por sí sola que una referencia represente evidencia real.

## Índice

| ID | Propuesta |
| --- | --- |
| LIB-2026-12-23-REFLEX-POST1 | [Compatibilidad controlada de Reflex 0.12.1.post1](2026-12-23-reflex-post1-compatibility.es.md) |
| LIB-2026-12-26-ARCHITECTURE-SOLID | [Arquitectura, SOLID y buenas prácticas](2026-12-26-architecture-solid.es.md) |
| LIB-2026-12-28-BLOG-CATALOG | [Unicidad de slugs y cobertura de rutas del blog](2026-12-28-blog-catalog-route-coverage.es.md) |
| LIB-2026-12-30-BUN-RUNTIME | [Seguridad y compatibilidad Bun con Reflex](2026-12-30-bun-runtime-security.es.md) |
| LIB-2026-12-31-MALFORMED-URL | [Aislar las URL malformadas durante la normalización de datos](2026-12-31-malformed-url-row-isolation.es.md) |

El índice es una ayuda de navegación con ID, título y enlace; el estado oficial
reside únicamente en el YAML de cada propuesta. Incorporar o actualizar la fila
cuando cambie la propuesta, sin copiar su estado ni eliminar el historial.
