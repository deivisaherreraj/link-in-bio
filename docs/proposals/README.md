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

## Metadatos

El bloque YAML inicial contiene todas las claves de la plantilla. ID único e
inmutable; fechas ISO `YYYY-MM-DD`, preferiblemente entre comillas; usar `null`
cuando un dato aún no exista. Los valores aceptados de `kind` son `radar`,
`improvement`, `test` y `architecture`.

| Estado | Evidencia requerida |
| --- | --- |
| `proposed` | Propuesta pendiente de análisis. |
| `reviewed` | Evaluación contra código vigente, con agente/revisor, fecha y conclusión; leer no basta. |
| `accepted` | Aprobación explícita del propietario para implementar, registrada en el historial. |
| `in_progress` | Trabajo iniciado con referencia a rama o PR. |
| `implemented` | Código implementado; enlace de PR o commit verificable. |
| `verified` | Integración y pruebas de aceptación aprobadas, registradas en `verification`. |
| `deferred` | Aplazamiento justificado. |
| `rejected` | Descarte justificado. |
| `superseded` | Propuesta sustituida con referencia a la nueva. |

Registrar cada transición en el historial con fecha, decisión, responsable y
evidencia. `reviewed` no autoriza pasar a `accepted`: eso corresponde al propietario.
No afirmar ejecución de pruebas ni integración sin evidencia. No confundir
`verified` en desarrollo con publicación en producción. Si se retoma una
propuesta aplazada, documentar la decisión y volver al estado apropiado.

## Uso por agentes CLI

Leer este documento, la [política de ramas](../BRANCHING.md) y la propuesta
referenciada. Contrastar hechos con el HEAD actual y fuentes oficiales. Registrar
la evaluación y actualizar `status`, `reviewed_by`, `reviewed_at` y `updated_at`.
No implementar, cambiar cuentas ni desplegar sin aprobación explícita.

## Índice

| Propuesta | Estado |
| --- | --- |
| Aún no hay propuestas registradas. | — |

El índice es una ayuda de navegación; el estado del archivo individual es la
fuente de verdad. Actualizarlo cuando se incorpore o se revise una propuesta.
