---
id: "LIB-2026-12-28-BLOG-CATALOG"
title: "Unicidad de slugs y cobertura de rutas del blog"
kind: test
status: proposed
created_at: "2026-12-28"
updated_at: "2026-12-31"
reviewed_by: null
reviewed_at: null
base_commit: "ca7aa43d13812c52746f4799095b691da7c321ed"
implementation_pr: null
implementation_commit: null
verification: null
---

# Validar automáticamente el catálogo y rutas del blog

## Contexto y versión analizada

Mejora técnica pequeña del 28 de diciembre de 2026, base desarrollo [ca7aa43d13812c52746f4799095b691da7c321ed](https://github.com/deivisaherreraj/link-in-bio/commit/ca7aa43d13812c52746f4799095b691da7c321ed). Cuatro artículos y slugs únicos por inspección original; el test HTTP solo comprueba una ruta de artículo conocida. Un slug repetido podría ocultar contenido sin que CI lo detecte. 

**Importación documental: 31 de diciembre de 2026.** El informe original permanece como referencia fechada; los hallazgos se contrastaron estáticamente con [desarrollo be4970a](https://github.com/deivisaherreraj/link-in-bio/commit/be4970adee1b20e1f31c3a9b3744d0493691b22c) y [produccion ee3bb93](https://github.com/deivisaherreraj/link-in-bio/commit/ee3bb93592dd63e73f1a0107ebc4474f3b44ab69). No se ejecutaron nuevas pruebas, no se verificó el SHA desplegado y no se autoriza la implementación. Los estados del cuerpo describen evidencias históricas, no cambian automáticamente el estado YAML ni acreditan verificación de una propuesta completa.

## Evidencia

- [Catálogo de artículos](https://github.com/deivisaherreraj/link-in-bio/blob/ca7aa43d13812c52746f4799095b691da7c321ed/website_frontend/website_frontend/content/blog_articles.py#L259-L270): `BLOG_ARTICLES`.
- [Pruebas del blog actuales](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/tests/views/test_blog_pages.py): no comprueban unicidad y ausencia de slugs vacíos.
- [Pruebas HTTP actuales](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/tests/test_http_status.py#L34-L55): una sola ruta positiva de artículo con GET; conservar las pruebas negativas GET/HEAD.
- [Parametrización pytest](https://docs.pytest.org/en/stable/how-to/parametrize.html).

## Alcance y pasos de implementación propuestos

1. Agregar a `tests/views/test_blog_pages.py` una prueba que valide que todos los slugs sean no vacíos y únicos, mostrando el slug duplicado al fallar.
2. Parametrizar `tests/test_http_status.py` con todas las rutas generadas desde `BLOG_ARTICLES` usando el TestClient existente; verificar HTTP 200 tanto para GET como HEAD de cada artículo.
3. Conservar pruebas de rutas inexistentes 404, rutas no públicas, assets, redirecciones, WebSocket y otros contratos del middleware. No cambiar código de producción ni crear redirecciones.

```text
Catálogo (datos ficticios) -> slugs únicos/no vacíos
                            -> /blog/articulo-a GET + HEAD 200
                            -> /blog/articulo-b GET + HEAD 200
Ruta ausente                -> GET + HEAD 404
```

Boceto ilustrativo. El ASGI simulado no reemplaza un smoke real de despliegue.

## Verificación propuesta

Desde website_frontend:

```bash
uv run --locked pytest tests/views/test_blog_pages.py tests/test_http_status.py
```

Resultado esperado: todos los artículos pasan; si una fixture introduce un slug duplicado, CI falla identificándolo. Mantener todas las pruebas existentes y verificar Ruff/mypy/pytest. No ejecutadas.

## Riesgo y rollback

Bajo: solo se amplían pruebas, sin dependencias ni cambios de Railway, Reflex o Supabase. Revertir los cambios de tests si fueran necesarios. No tocar producción. No modificar el catálogo real para simular duplicados.

## Prompt de evaluación CLI

Lee esta propuesta, las reglas del repositorio y la evidencia actual de desarrollo. Contrasta las pruebas existentes, identifica rutas/fixtures y propone un cambio mínimo con criterios de aceptación y rollback. Solo lectura, sin modificar repositorio, sistemas, cuentas ni datos; espera aprobación expresa.

## Historial

| Fecha | Estado | Decisión |
| --- | --- | --- |
| 2026-12-28 | proposed | Mejora pequeña comunicada. |
| 2026-12-31 | proposed | Importación documental y contraste estático; sigue vigente. |
