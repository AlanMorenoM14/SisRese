---
name: Feature Task
about: Plantilla para tareas técnicas alineadas al backlog de SisRese
title: "[Scope] Descripción corta de la issue"
labels: enhancement
assignees: ""
---

## Objetivo
Describe claramente el propósito técnico y funcional de esta tarea.

## Tareas Técnicas
- [ ] Tarea 1
- [ ] Tarea 2

## Criterios de Aceptación
- [ ] Criterio 1
- [ ] Criterio 2

## Suite de Pruebas Requerida (QA Gate)
- [ ] `ruta/al/test_correspondiente`

## Definition of Done (DoD)
- [ ] Backend: `ruff`, `mypy src`, `pytest` (cobertura >= 85%)
- [ ] Frontend: `tsc --noEmit`, `eslint`, `vitest`
- [ ] Workflows de CI en verde
