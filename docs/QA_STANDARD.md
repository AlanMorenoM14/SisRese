# Estándar de Calidad (QA) y Catálogo de Casos de Prueba — SisRese

> **Propósito:** Definir los criterios objetivos (*Quality Gates*), el flujo de verificación y los casos de prueba obligatorios que toda *Issue* debe superar para considerarse **APTA para merge** hacia `develop` o `main`.

---

## 1. Principio Rector: Zero-Merge sin QA Gate

Ninguna rama `feature/issue-{numero}-{descripcion-corta}` puede fusionarse mediante Pull Request si no cumple simultáneamente con:
1. **Calidad estática y tipado estricto** sin advertencias ni errores.
2. **Suite de pruebas automatizadas** implementada y ejecutada al 100% sin pruebas omitidas (`skip`) ni aserciones debilitadas.
3. **Integridad de reglas de dominio inmutables** definidas en [`docs/ARCHITECTURE.md`](ARCHITECTURE.md).
4. **Evidencia de QA documentada** usando la plantilla [`docs/templates/QA_REPORT_TEMPLATE.md`](templates/QA_REPORT_TEMPLATE.md) y los checks del PR en verde.

---

## 2. Criterios de Aceptación para Merge (*Quality Gates*)

### Gate 1 — Análisis Estático, Formato y Tipado

| Área | Herramienta | Comando Exacto | Criterio de Aprobación |
| :--- | :--- | :--- | :--- |
| **Backend (Lint)** | Ruff | `ruff check .` (en `backend/`) | `0` errores |
| **Backend (Formato)** | Ruff | `ruff format --check .` (en `backend/`) | `0` archivos sin formato |
| **Backend (Tipos)** | Mypy (`strict = true`) | `mypy src` (en `backend/`) | `0` errores de tipado |
| **Frontend (Lint)** | ESLint | `npm run lint` (en `frontend/`) | `0` errores |
| **Frontend (Tipos)** | TypeScript (`strict: true`) | `npm run typecheck` (en `frontend/`) | `0` errores en `tsc --noEmit` |

---

### Gate 2 — Pruebas Automatizadas y Cobertura

| Área | Runner / Stack | Comando Exacto | Umbral Mínimo |
| :--- | :--- | :--- | :--- |
| **Backend** | `pytest`, `pytest-asyncio`, `httpx`, `pytest-cov` | `pytest` (en `backend/`) | **100% PASS** y cobertura $\ge$ **85%** sobre `src/app` |
| **Frontend** | `Vitest`, `React Testing Library`, `MSW` | `npm run test` (en `frontend/`) | **100% PASS** cubriendo estados `loading`, `error` y `409 Conflict` |

> **Nota de Integración:** Las pruebas de integración y E2E del backend deben ejecutarse contra instancias reales de **PostgreSQL 16** y **Redis 7** (como en `.github/workflows/backend-ci.yml`), nunca sustituyendo `EXCLUDE USING gist` o TTL de Redis por mocks en pruebas marcadas como `integration` o `e2e`.

---

### Gate 3 — Reglas de Dominio Inmutables (Checklist Técnico)

Toda Issue que toque persistencia, lógica de reservas o UI temporal debe validar explícitamente:
- [ ] **UTC Estricto:** Las fechas/horas se validan con zona horaria explícita (ISO 8601), se almacenan en `TIMESTAMPTZ` (UTC) y se convierten a zona local únicamente en la capa de presentación (o al calcular disponibilidad con `zoneinfo` / `@date-fns/tz`).
- [ ] **Flujo en Dos Fases (Soft Lock + Confirm):** El bloqueo temporal en Redis dura **300 segundos (5 minutos)** (`soft_lock:{lock_token}` + `resource_locks:{resource_id}` + `mutex:resource:{resource_id}`), y la confirmación valida Redis dentro de una transacción atómica en PostgreSQL antes de eliminar el lock.
- [ ] **Protección Física GiST:** La tabla `bookings` mantiene la restricción `no_overlapping_confirmed_bookings` (`EXCLUDE USING gist` sobre `tstzrange(start_time, end_time, '[)') WHERE (status = 'CONFIRMED')`).
- [ ] **Inmutabilidad Histórica:** Cancelar cambia `status` a `CANCELLED`; nunca ejecuta `DELETE` físico sobre reservas.
- [ ] **UI Linear / Modern SaaS:** Uso de `tabular-nums` en franjas horarias y en el temporizador (`05:00` $\rightarrow$ `00:00`), bordes de `1px`, sin sombras pesadas, soporte Dark/Light mode.

---

### Gate 4 — Pipelines CI/CD y Trazabilidad Git

- [ ] Rama creada desde `develop` con convención `feature/issue-{numero}-{descripcion-corta}`.
- [ ] Workflow [`.github/workflows/backend-ci.yml`](../.github/workflows/backend-ci.yml) en verde (si la Issue modifica `backend/**`).
- [ ] Workflow [`.github/workflows/frontend-ci.yml`](../.github/workflows/frontend-ci.yml) en verde (si la Issue modifica `frontend/**`).
- [ ] Reporte de QA completado y dictamen final **APTA PARA MERGE**.

---

## 3. Matriz de Severidad y Decisión Go / No-Go

| Severidad | Definición | Impacto en Merge |
| :--- | :--- | :--- |
| **Blocker / Critical** | Permite *double-booking*, fuga de zona horaria (naive datetimes), fallo de integridad GiST/Redis, error HTTP `500` no controlado, fallo en CI o cobertura `< 85%`. | **NO APTA PARA MERGE** (bloqueo inmediato) |
| **Major** | Falta validación Pydantic/Zod (`422`), falta manejo visual de `409 Conflict`, test requerido de la Issue ausente o incompleto. | **NO APTA PARA MERGE** (debe resolverse antes de aprobar PR) |
| **Minor** | Detalles cosméticos menores que no rompen contrato API, accesibilidad AA ni `tabular-nums`. | **APTA CON OBSERVACIONES** (requiere Issue de seguimiento si se aprueba) |

**Regla de Decisión:** Una Issue es **APTA PARA MERGE** únicamente cuando tiene **0 hallazgos Blocker/Critical**, **0 hallazgos Major**, todos los casos de prueba de su sección ejecutados en **PASS** y ambos checks de CI requeridos en **verde**.

---

## 4. Catálogo Oficial de Casos de Prueba por Issue

### Issue #1: `[Backend] Infraestructura base, modelado en UTC y cálculo de disponibilidad`
**Archivos de prueba requeridos:**
- `backend/tests/integration/test_health.py`
- `backend/tests/unit/test_availability_service.py`
- `backend/tests/integration/test_resources_api.py`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-1.1** | Integration | `GET /api/v1/health` con PostgreSQL y Redis activos. | HTTP `200 OK`, respuesta indica estado saludable para API, PostgreSQL y Redis. |
| **TC-1.2** | Integration | `GET /api/v1/health` con fallo simulado/desconexión de PostgreSQL o Redis. | HTTP `503 Service Unavailable` indicando el componente degradado (sin HTTP `500`). |
| **TC-1.3** | Integration | Migración Alembic (`alembic upgrade head`) sobre base de datos limpia. | Crea tablas `resources` y `bookings`, habilita extensión `btree_gist` y crea restricción `no_overlapping_confirmed_bookings`. |
| **TC-1.4** | Integration | `POST /api/v1/resources` con payload válido (`name`, `description`, `capacity > 0`). | HTTP `201 Created`, retorna `id` (UUID), `is_active = true`, `created_at` en UTC. |
| **TC-1.5** | Integration | `POST /api/v1/resources` con `name` duplicado. | HTTP `409 Conflict`. |
| **TC-1.6** | Integration | `POST /api/v1/resources` con `capacity <= 0` o `name` vacío. | HTTP `422 Unprocessable Entity`. |
| **TC-1.7** | Integration | `GET /api/v1/resources` con recursos activos e inactivos en BD. | HTTP `200 OK`, lista únicamente los recursos activos (`is_active = true`). |
| **TC-1.8** | Unit | Cálculo de disponibilidad para un día en `America/Bogota` (UTC-5) cuando existen reservas que cruzan la medianoche UTC (ej. `20:00`–`22:00` hora Bogotá = `01:00`–`03:00` UTC del día siguiente). | Las franjas se agrupan y marcan correctamente según el día local solicitado sin perder horas ni duplicar bloques en el cambio de fecha UTC. |
| **TC-1.9** | Integration | `GET /api/v1/resources/{id}/availability?date=YYYY-MM-DD&tz=America/Bogota`. | HTTP `200 OK` con bloques disponibles/ocupados consistentes; `404 Not Found` si el recurso no existe; `422` si `date` o `tz` son inválidos. |

---

### Issue #2: `[Backend] Motor de Pre-reserva Temporal (Soft Lock) con Redis y TTL`
**Archivo de prueba requerido:**
- `backend/tests/integration/test_soft_lock.py`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-2.1** | Integration | `POST /api/v1/bookings/lock` con `resource_id` existente, `user_email` válido y franja horaria futura libre. | HTTP `201 Created` con `{lock_token, expires_at}` en ISO 8601 UTC; la llave `soft_lock:{lock_token}` existe en Redis con `TTL <= 300` y está indexada en `resource_locks:{resource_id}`. |
| **TC-2.2** | Integration | `POST /api/v1/bookings/lock` con un rango que se cruza **parcial o totalmente** con otro `soft_lock` activo en Redis para el mismo `resource_id`. | HTTP `409 Conflict`; no se crea un segundo lock. |
| **TC-2.3** | Integration | `POST /api/v1/bookings/lock` con un rango que se cruza con una reserva `CONFIRMED` en PostgreSQL. | HTTP `409 Conflict`. |
| **TC-2.4** | Integration | `POST /api/v1/bookings/lock` sobre una franja donde existe una reserva en estado `CANCELLED` (y sin otros locks). | HTTP `201 Created` (las reservas canceladas no bloquean). |
| **TC-2.5** | Integration | Esperar expiración del TTL (configurado a 1–2s en test o expiración controlada en Redis) y volver a solicitar `POST /api/v1/bookings/lock` para el mismo horario. | HTTP `201 Created`; tokens expirados se depuran de `resource_locks:{resource_id}`. |
| **TC-2.6** | Integration | `POST /api/v1/bookings/lock` con `start_time >= end_time`, fechas en el pasado, fecha sin zona horaria (*naive*) o email inválido. | HTTP `422 Unprocessable Entity`. |
| **TC-2.7** | Integration | `POST /api/v1/bookings/lock` con `resource_id` inexistente o inactivo. | HTTP `404 Not Found`. |

---

### Issue #3: `[Backend] Confirmación Transaccional, Prevención de Solapamientos y Cancelación`
**Archivo de prueba requerido:**
- `backend/tests/integration/test_booking_confirmation.py`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-3.1** | Integration | Flujo completo `POST /bookings/lock` $\rightarrow$ `POST /bookings/confirm` con `lock_token` válido. | HTTP `201 Created`; reserva persistida en PostgreSQL con `status = 'CONFIRMED'` y fechas en UTC; llaves `soft_lock:{lock_token}` y referencia en `resource_locks:{id}` eliminadas de Redis. |
| **TC-3.2** | Integration | `POST /api/v1/bookings/confirm` con un `lock_token` inexistente o cuyo TTL ya expiró en Redis. | HTTP `410 Gone`; no se inserta registro en PostgreSQL. |
| **TC-3.3** | Integration | Reintentar `POST /api/v1/bookings/confirm` por segunda vez con un `lock_token` ya confirmado. | HTTP `410 Gone` (idempotencia negativa segura tras borrado del lock). |
| **TC-3.4** | Integration | Intento directo en repositorio de insertar dos reservas `CONFIRMED` solapadas para el mismo `resource_id` (saltando Redis). | PostgreSQL lanza `IntegrityError` por restricción `no_overlapping_confirmed_bookings` (GiST), y la capa de servicio/API lo traduce a HTTP `409 Conflict`. |
| **TC-3.5** | Integration | `GET /api/v1/bookings` sin filtros y con filtros `resource_id` / `user_email`. | HTTP `200 OK`, devuelve solo los registros coincidentes ordenados consistentemente. |
| **TC-3.6** | Integration | `PATCH /api/v1/bookings/{id}/cancel` sobre una reserva `CONFIRMED`, seguido de `POST /bookings/lock` sobre el mismo horario. | HTTP `200 OK`, la fila conserva su histórico con `status = 'CANCELLED'` (no se borra) y el horario queda libre inmediatamente para un nuevo lock (`201`). |
| **TC-3.7** | Integration | `PATCH /api/v1/bookings/{id}/cancel` sobre una reserva ya `CANCELLED` o con `id` inexistente. | `409 Conflict` si ya estaba cancelada; `404 Not Found` si no existe. |

---

### Issue #4: `[Frontend] Shell Linear/Modern SaaS, Selector de Zona Horaria y Grilla de Disponibilidad`
**Archivo de prueba requerido:**
- `frontend/tests/components/AvailabilityGrid.test.tsx`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-4.1** | Component | Carga inicial de `Sidebar`, `Topbar` y `AvailabilityGrid` con datos mockeados vía MSW. | Se listan las salas activas, la sala seleccionada muestra sus franjas horarias y se respeta el diseño minimalista (clases `tabular-nums`, bordes `1px`). |
| **TC-4.2** | Component | Renderizado de los 3 estados semánticos en `AvailabilityGrid`: `available`, `locked` (propio/tercero) y `booked`. | Cada estado muestra su estilo semántico distinto; los bloques ocupados/bloqueados por terceros están deshabilitados (`disabled` / `cursor-not-allowed`). |
| **TC-4.3** | Component | Cambio de zona horaria en `Topbar` (ej. de `UTC` a `America/Bogota`). | Se dispara la consulta/recalculado manteniendo sincronía UTC con el backend y actualizando las etiquetas horarias visibles en pantalla. |
| **TC-4.4** | Component | Apertura de `CommandMenu` con atajo de teclado `Cmd+K` / `Ctrl+K` y selección de otra sala. | El modal se abre por teclado, filtra salas y cambia la sala activa al presionar Enter o hacer clic. |
| **TC-4.5** | Component | Estado `loading` inicial y respuesta de error HTTP `500` / fallo de red simulado con MSW. | Muestra indicador de carga y un mensaje de error claro con opción de reintento sin romper la interfaz. |

---

### Issue #5: `[Frontend] Flujo Interactivo de Soft Lock, Countdown en Vivo y Confirmación`
**Archivo de prueba requerido:**
- `frontend/tests/components/BookingFlow.test.tsx`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-5.1** | Component | Clic en una franja disponible $\rightarrow$ `POST /api/v1/bookings/lock` exitoso (`201`). | Se abre `BookingDrawer`, muestra el `lock_token` y arranca `useCountdown` en formato `MM:SS` con `tabular-nums`. |
| **TC-5.2** | Component | Validación de formulario con Zod en `BookingDrawer` (email vacío o inválido vs email válido) y envío `POST /api/v1/bookings/confirm` (`201`). | Bloquea envío con email inválido mostrando error de validación; con email válido confirma la reserva, cierra el drawer e invalida la query de disponibilidad para refrescar la grilla. |
| **TC-5.3** | Component | Avance del reloj simulado (`vi.useFakeTimers()`) hasta completar los 300 segundos (`00:00`). | El contador decrementa segundo a segundo; al llegar a `00:00` deshabilita el botón de confirmación y muestra estado de bloqueo expirado. |
| **TC-5.4** | Component | Respuesta `409 Conflict` al intentar hacer lock (`POST /bookings/lock`) o confirmar (`POST /bookings/confirm`). | Muestra alerta/notificación clara de conflicto de horario y dispara refetch automático de la grilla de disponibilidad. |
| **TC-5.5** | Component | Cancelación de una reserva desde `ActiveBookingsList` (`PATCH /bookings/{id}/cancel`). | Actualiza el listado y refresca automáticamente la disponibilidad liberando la franja. |

---

### Issue #6: `[Full-Stack QA] Pruebas E2E, Simulación de Alta Concurrencia y Documentación Final`
**Archivos de prueba requeridos:**
- `backend/tests/e2e/test_full_user_journey.py`
- `backend/tests/e2e/test_concurrency_stress.py`

| ID | Tipo | Escenario / Entrada | Resultado Esperado |
| :--- | :--- | :--- | :--- |
| **TC-6.1** | E2E | Ciclo completo de usuario vía API real (Postgres + Redis): crear recurso $\rightarrow$ consultar disponibilidad $\rightarrow$ adquirir soft lock $\rightarrow$ confirmar reserva $\rightarrow$ verificar franja ocupada $\rightarrow$ cancelar reserva $\rightarrow$ verificar franja disponible nuevamente. | Todas las transiciones retornan códigos HTTP esperados y el estado final en PostgreSQL y Redis es consistente. |
| **TC-6.2** | E2E Concurrency | Lanzar **25 peticiones concurrentes** (`asyncio.gather`) a `POST /api/v1/bookings/lock` (y/o flujo completo) para el mismo `resource_id` y la misma franja horaria. | **Exactamente 1** petición obtiene `201 Created`, **24** reciben `409 Conflict` y **0** retornan `500 Internal Server Error`. |
| **TC-6.3** | Infra / Smoke | `docker compose up --build` levantando `postgres`, `redis`, `backend` y `frontend`. | Todos los contenedores alcanzan estado `healthy` / activo y responden correctamente en los puertos configurados (`8000` y `5173`). |
| **TC-6.4** | QA Gate Global | Ejecución completa de `backend-ci.yml` y `frontend-ci.yml` + revisión de `README.md`. | Cobertura backend $\ge$ **85%**, `ruff`/`mypy`/`eslint`/`tsc`/`vitest` limpios y `README.md` completo para portafolio. |
