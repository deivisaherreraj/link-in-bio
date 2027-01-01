---
id: "LIB-2026-12-23-REFLEX-POST1"
title: "Compatibilidad controlada de Reflex 0.12.1.post1"
kind: radar
status: proposed
created_at: "2026-12-23"
updated_at: "2026-12-31"
reviewed_by: null
reviewed_at: null
base_commit: "ca7aa43d13812c52746f4799095b691da7c321ed"
implementation_pr: null
implementation_commit: null
verification: null
---

# Compatibilidad controlada de Reflex 0.12.1.post1

## Contexto y versión

Radar Developer del 23 de diciembre de 2026: Reflex 0.12.1.post1 (publicada el 21 de diciembre) corrige análisis de dependencias de variables computadas, `ComputedVar._deps()`. El proyecto mantiene 0.12.1 con puerto único. Se recomendó probar el parche antes de promover, sin urgencia ni atribuir un fallo de la aplicación al framework sin evidencia.

Base histórica: [ca7aa43d13812c52746f4799095b691da7c321ed](https://github.com/deivisaherreraj/link-in-bio/commit/ca7aa43d13812c52746f4799095b691da7c321ed), último commit de desarrollo anterior al reporte del 23 de diciembre, confirmado consultando su historial y su pyproject. 

**Importación documental: 31 de diciembre de 2026.** El informe original permanece como referencia fechada; los hallazgos se contrastaron estáticamente con [desarrollo be4970a](https://github.com/deivisaherreraj/link-in-bio/commit/be4970adee1b20e1f31c3a9b3744d0493691b22c) y [produccion ee3bb93](https://github.com/deivisaherreraj/link-in-bio/commit/ee3bb93592dd63e73f1a0107ebc4474f3b44ab69). No se ejecutaron nuevas pruebas, no se verificó el SHA desplegado y no se autoriza la implementación. Los estados del cuerpo describen evidencias históricas, no cambian automáticamente el estado YAML ni acreditan verificación de una propuesta completa.

## Evidencia y fuentes

- [Release oficial Reflex 0.12.1.post1](https://github.com/reflex-dev/reflex/releases/tag/v0.12.1.post1) · [PyPI](https://pypi.org/project/reflex/0.12.1.post1/).
- [Pin histórico](https://github.com/deivisaherreraj/link-in-bio/blob/ca7aa43d13812c52746f4799095b691da7c321ed/website_frontend/pyproject.toml#L6-L15) y [pin vigente](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/pyproject.toml#L6-L15), ambos `reflex==0.12.1`.
- [BlogIndexState](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/website_frontend/views/blog.py#L29-L49) usa vars computadas y evento de categoría. [PageState](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/website_frontend/state/page_state.py#L44-L62) también usa vars reactivas.
- [Contrato de puerto único](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/docs/REFLEX_PUERTO_UNICO.md), [start.sh](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/start.sh) y [pruebas HTTP](https://github.com/deivisaherreraj/link-in-bio/blob/be4970adee1b20e1f31c3a9b3744d0493691b22c/website_frontend/tests/test_http_status.py).

## Justificación y alcance

Validar el parche pequeño manteniendo arquitectura full-stack Reflex y los contratos ya operativos. No reintroducir Caddy, no combinar con Bun 1.4.5/1.5.0 (propuesta [separada](2026-12-30-bun-runtime-security.es.md)), ni cambiar Python/uv, infraestructura o BD. Antes de ejecutar, verificar versiones oficiales vigentes y si la corrección realmente aplica.

## Plan propuesto

1. Nueva rama autorizada `feature/release/reflex-0.12.1.post1` desde desarrollo vigente. Verificar dependencias, preparar cambio enfocado al pin y uv.lock con versiones exactas, documentar la resolución y revisar lock frontend si Reflex lo modifica.
2. Ejecutar lint, tipos, pruebas y un build aislado de contenedor con proveedores ficticios. Verificar que el filtro BlogIndexState actualiza categorías, contador y reset, y que PageState conserva su comportamiento reactivo. Añadir fixtures de regresión si faltan; no asumir que 0.12.1 tiene un fallo en esta aplicación.
3. Smoke de puerto único utilizando start.sh, /ping, homepage, artículo directo conocido, 404 GET/HEAD para ruta no existente, WebSocket, HTTPS/cookie y apagado SIGTERM. Pruebas exclusivamente en entorno aislado y desarrollo si se autoriza. Mantener CI separado del despliegue.

## Verificación propuesta (no ejecutada)

```bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy
uv run --locked pytest
```

El CI Python no acredita por sí solo el build o runtime real. Registrar SHA, logs de pruebas, resultado de filtros y WebSocket, 404 y salud del servicio. Ninguna credencial real ni escritura Supabase. No promover a producción hasta una autorización y verificación separadas.

## Riesgos y rollback

Cambios transitivos o regresiones en compilación/estado; revisar lock y detener si no reproducible. Revertir pin, lock, tests y docs por PR, conservar último despliegue sano con evidencia. No modificar cron, proveedor ni configuración de Railway.

## Prompt para CLI

Actúa como revisor Python/Reflex. Lee esta propuesta y actualiza el dictamen de viabilidad con evidencia de las ramas, estado actual de dependencias, fuentes oficiales, tests y docs operativas. Evalúa ComputedVar, puerto único y aislamiento; entrega cambios propuestos, aceptación y rollback. No implementes ni alteres cuentas/datos y espera aprobación expresa.

## Historial

| Fecha | Estado | Decisión |
| --- | --- | --- |
| 2026-12-23 | proposed | Recomendada prueba de post1 en desarrollo, no urgente. |
| 2026-12-31 | proposed | Importación documental y revalidación estática del pin. |
