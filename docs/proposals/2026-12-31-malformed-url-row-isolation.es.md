---
id: "LIB-2026-12-31-MALFORMED-URL"
title: "Aislar las URL malformadas durante la normalización de datos"
kind: improvement
status: proposed
created_at: "2026-12-31"
updated_at: "2026-12-31"
reviewed_by: null
reviewed_at: null
base_commit: "baa26f42d850ceaf7c46df429afe14716bc97ddb"
implementation_pr: null
implementation_commit: null
verification: null
---

# Aislar las URL malformadas durante la normalización de datos

## Contexto y versión analizada

Propuesta técnica independiente del Radar Developer del 31 de diciembre de 2026.
Se analizó en solo lectura la rama `desarrollo` en el SHA indicado en los metadatos,
con Python 3.12 y Reflex 0.12.1. No se ejecutaron pruebas ni se efectuaron cambios
en la aplicación o los proveedores.

## Evidencia y fuentes

- [Validadores URL](https://github.com/deivisaherreraj/link-in-bio/blob/baa26f42d850ceaf7c46df429afe14716bc97ddb/website_frontend/website_frontend/shared/urls.py#L12-L30):
  ambos predicados llaman a `urlparse` sin capturar `ValueError`.
- [Normalización y captura de errores de destacados](https://github.com/deivisaherreraj/link-in-bio/blob/baa26f42d850ceaf7c46df429afe14716bc97ddb/website_frontend/website_frontend/integrations/supabase.py#L275-L337):
  una excepción al normalizar una fila puede hacer que `featured()` devuelva una lista vacía.
- [Prueba existente de URL opcional inválida](https://github.com/deivisaherreraj/link-in-bio/blob/baa26f42d850ceaf7c46df429afe14716bc97ddb/website_frontend/tests/integrations/test_supabase.py#L296-L314).
- [Documentación oficial de Python 3.12](https://docs.python.org/3.12/library/urllib.parse.html#urllib.parse.urlparse):
  una autoridad con corchetes sin pareja puede causar `ValueError`.

## Justificación, alcance y alternativas

Un único dato malformado podría impedir que se presenten otros destacados válidos.
Se recomienda aislar el fallo en el predicado que interpreta la URL, en vez de
capturar indiscriminadamente las excepciones de toda la integración. Esto mantiene
el tratamiento de errores del proveedor, las reglas actuales de enlaces, y los
fallbacks. No es una nueva política de sanitización de URLs, ni requiere migrar
datos, modificar Supabase o Railway, alterar las dependencias o despliegues.

## Ejemplo visual (opcional)

Flujo ilustrativo con datos ficticios, no describe una implementación verificada.

```text
Fila A (URL malformada) → enlace inválido → descartar / fallback
Fila B (URL válida)    → enlace válido  → conservar destacado
```

## Plan de implementación

1. En `website_frontend/website_frontend/shared/urls.py`, capturar solo
   `ValueError` en los predicados de URL externa y ruta interna y devolver
   `False`. Preservar las reglas de protocolos, rutas válidas y placeholders;
   conservar también el tratamiento existente de `mailto:` y los fallbacks.
2. En `website_frontend/tests/shared/test_urls.py`, añadir casos de entradas
   con autoridades malformadas y comprobar que no se propaga la excepción.
3. En `website_frontend/tests/integrations/test_supabase.py`, usar un proveedor
   simulado que devuelva una fila sin enlaces accionables por malformación junto
   a otra válida; verificar que el destacado válido permanece. Mantener las
   pruebas de enlaces opcionales inválidos y fallo real del proveedor.

## Verificación y criterios de aceptación

Prueba propuesta desde `website_frontend` (no ejecutada):

```bash
uv run --locked pytest tests/shared/test_urls.py tests/integrations/test_supabase.py
```

Esperado: el predicado devuelve `False` ante `ValueError`; las filas inválidas
se descartan o utilizan la alternativa prevista, las filas válidas permanecen y
las pruebas anteriores siguen aprobadas. Ejecutar Ruff, mypy y pytest en el PR
de implementación. No consultar ni escribir datos reales para esta prueba.

## Riesgos y reversión

Riesgo bajo, acotado a la interpretación errónea de URLs. Comprobar que el
cambio no altera la aceptación de rutas y enlaces legítimos. Si se detecta
una regresión, revertir los cambios del validador y las dos pruebas mediante PR.

## Historial de decisiones

| Fecha | Estado | Responsable | Decisión / evidencia |
| --- | --- | --- | --- |
| 2026-12-31 | proposed | Radar Developer | Evaluación estática; pendiente de revisión y autorización de implementación. |
