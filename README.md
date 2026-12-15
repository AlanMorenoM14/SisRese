# SisRese — High-Concurrency Booking System Platform

Plataforma Full-Stack empresarial (**FastAPI + PostgreSQL 16 + Redis 7 + React 19 + TypeScript**) para gestionar reservas de recursos compartidos con soporte de alta concurrencia y prevención estricta de *double-booking*.

## Características Principales

- **Estándar Horario UTC:** Almacenamiento estricto en `TIMESTAMPTZ` (UTC) y conversión a zona horaria local en la capa de presentación.
- **Reserva en Dos Fases (Soft Lock + Hard Booking):** Bloqueo temporal en Redis (`TTL = 300s`) seguido de confirmación transaccional atómica en PostgreSQL.
- **Integridad en Motor de Base de Datos:** Restricción `EXCLUDE USING gist` sobre `tstzrange` para impedir solapamientos a nivel físico en PostgreSQL.
- **UI Estilo Linear / Modern SaaS:** Diseño minimalista con *quiet chrome*, bordes de `1px`, soporte Dark/Light mode, paleta de comandos (`Cmd+K` / `Ctrl+K`) y temporizador en vivo con `tabular-nums`.

## Documentación

- Consulta la especificación completa de arquitectura, contratos de API, esquema de datos y backlog en [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).
- Consulta el estándar oficial de QA, *Quality Gates* de merge y catálogo de casos de prueba por Issue en [`docs/QA_STANDARD.md`](docs/QA_STANDARD.md).
- Utiliza la plantilla de dictamen QA en [`docs/templates/QA_REPORT_TEMPLATE.md`](docs/templates/QA_REPORT_TEMPLATE.md).

## Flujo de Trabajo Git

- `main`: Rama principal estable.
- `develop`: Rama de integración.
- `feature/issue-{numero}-{descripcion-corta}`: Ramas de trabajo por Issue.

## Inicio Rápido (Docker Compose)

> **Nota:** El repositorio se encuentra actualmente en fase de *scaffolding* inicial previo a la implementación de la Issue #1.

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```
