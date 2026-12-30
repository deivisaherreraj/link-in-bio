---
id: "LIB-YYYY-MM-DD-TEMA"
title: "Título de la propuesta"
kind: improvement
status: proposed
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
reviewed_by: null
reviewed_at: null
base_commit: null
implementation_pr: null
implementation_commit: null
verification: null
---

# Título de la propuesta

> Plantilla: completar ID, título, fechas ISO entre comillas dobles, SHA base completo de 40 hexadecimales y campos aplicables antes de abrir el PR documental. No registrar aprobaciones ni resultados sin evidencia. Registrar `reviewed_at` entre `created_at` y `updated_at`; el revisor y su fecha se registran juntos.

## Contexto y versión analizada

Qué problema u oportunidad existe, versión y rama examinadas.

## Evidencia y fuentes

Archivos, líneas o referencias al SHA revisado y documentación oficial.
Distinguir hechos verificados de hipótesis. No registrar datos sensibles.

## Justificación, alcance y alternativas

Beneficio, alcance, no objetivos y alternativas con razones.

## Plan de implementación

Pasos pequeños, archivos relevantes, cambios y dependencias.

## Verificación y criterios de aceptación

Comandos, escenarios, resultado esperado y evidencia real tras ejecutar;
no marcar como ejecutado lo que solo se propone. Mantener `verification: null`
si no se ejecutaron comprobaciones; en otro caso, usar un escalar entre comillas
dobles de una línea: `"passed: <referencia de evidencia>"`,
`"failed: <referencia de evidencia>"` o `"blocked: <referencia de evidencia>"`.
Registrar comandos, fechas, resultados y evidencia real en este apartado o el
historial. `verified` exige el SHA completo del commit integrado en
`implementation_commit` y evidencia `passed:`; si aún falta el SHA antes de
un squash, completar el estado mediante un PR documental posterior.

## Riesgos y reversión

Riesgos, controles, compatibilidad y procedimiento de rollback.

## Historial de decisiones

| Fecha | Estado | Responsable | Decisión / evidencia |
| --- | --- | --- | --- |
| YYYY-MM-DD | proposed | Autor | Propuesta inicial |
