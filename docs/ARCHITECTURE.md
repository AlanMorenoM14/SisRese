# Especificación Técnica y Plan de Proyecto: Sistema de Reservas de Alta Concurrencia (Full-Stack)

> **Contexto para el Agente de Desarrollo:** Este documento contiene la arquitectura completa, reglas de negocio, contratos de API, sistema de diseño UI, estándares de calidad y el backlog de *Issues* para construir una plataforma Full-Stack empresarial (FastAPI + React). Úsalo como fuente única de verdad (*Single Source of Truth*) para inicializar el repositorio base, configurar los entornos/CI y crear las *Issues* en GitHub.

---

## 1. Visión General y Reglas de Negocio

El sistema es una aplicación Full-Stack para gestionar reservas de recursos compartidos (salas de reuniones, consultorios o espacios de trabajo) diseñada para soportar alta concurrencia sin permitir reservas duplicadas o solapadas (*double-booking*), acompañada de una interfaz rápida y minimalista estilo **Linear / Modern SaaS**.

### Reglas de Dominio Inmutables

1. **Estándar Horario UTC:** Todas las fechas y horas se reciben con zona horaria explícita (ISO 8601), se convierten y almacenan estrictamente en **UTC** (`TIMESTAMPTZ`) en la base de datos, y se transforman a la zona horaria seleccionada por el cliente únicamente en la capa de presentación.
2. **Flujo de Reserva en Dos Fases (Soft Lock + Confirmación):**
   * **Fase A — Pre-reserva temporal (*Soft Lock*):** Cuando un usuario selecciona una franja horaria disponible, el sistema bloquea ese intervalo en **Redis** por **300 segundos (5 minutos)** y devuelve un `lock_token` único. Durante ese tiempo, ningún otro usuario puede bloquear ni reservar un rango que se cruce con esa franja. Si el usuario no confirma antes de los 5 minutos, Redis expira la llave automáticamente y el cupo se libera.
   * **Fase B — Confirmación definitiva (*Hard Booking*):** El usuario envía el `lock_token` para confirmar. Dentro de una transacción atómica en **PostgreSQL**, el sistema valida que el bloqueo siga activo en Redis, inserta la reserva confirmada en base de datos y elimina el bloqueo temporal en Redis.
3. **Integridad a Nivel de Motor de Base de Datos:** Además de las validaciones en la capa de servicio, PostgreSQL debe impedir físicamente cualquier solapamiento de horarios confirmados para un mismo recurso mediante restricciones de exclusión (`EXCLUDE USING gist`).
4. **Inmutabilidad Histórica:** Las reservas canceladas no se eliminan físicamente (`DELETE`); cambian su estado a `CANCELLED` para conservar trazabilidad y liberar inmediatamente la franja horaria.

---

## 2. Stack Tecnológico y Herramientas

### 2.1. Backend (`backend/`)
* **Lenguaje:** Python 3.12+ (uso estricto de *Type Hints* modernos).
* **Framework Web:** FastAPI + Uvicorn (ejecución asíncrona + CORS configurado).
* **Validación y Configuración:** Pydantic v2 + `pydantic-settings`.
* **Base de Datos Relacional:** PostgreSQL 16 + SQLAlchemy 2.0 (`asyncpg`) + Alembic.
* **Caché y Bloqueos Temporales:** Redis 7 (`redis.asyncio`).
* **Calidad y Testing:** `Ruff`, `mypy`, `pytest`, `pytest-asyncio`, `httpx`, `pytest-cov`.

### 2.2. Frontend (`frontend/`)
* **Framework y Build:** React 19 + TypeScript (modo `strict`) + Vite.
* **Estilos y Primitivas UI:** Tailwind CSS v4 + **shadcn/ui** (Radix UI primitives) + Lucide Icons.
* **Estado Remoto y HTTP:** TanStack Query (`@tanstack/react-query`) + `axios` (o `fetch` tipado) para manejo de caché, reintentos e invalidación automática de disponibilidad.
* **Formularios y Validación:** React Hook Form + Zod.
* **Fechas y Zonas Horarias:** `date-fns` + `@date-fns/tz` (o `Intl.DateTimeFormat`) para conversión limpia UTC $\leftrightarrow$ Local.
* **Calidad y Testing:** ESLint + Prettier, **Vitest** + **React Testing Library** + **MSW (Mock Service Worker)**.

### 2.3. Infraestructura y CI/CD
* **Contenedores:** Docker y Docker Compose (`backend`, `frontend`, `postgres`, `redis`).
* **CI/CD:** GitHub Actions con workflows independientes por ruta (`backend-ci.yml` y `frontend-ci.yml`).

---

## 3. Sistema de Diseño UI: Linear / Modern SaaS

La interfaz debe seguir estrictamente los principios de diseño de herramientas modernas B2B (Linear, Raycast, Vercel):

1. **Cromo Silencioso (*Quiet Chrome*) y Bordes de `1px`:**
   * Eliminar sombras pesadas y degradados decorativos.
   * Jerarquía visual basada en superficies monocromáticas y bordes sutiles de `1px` (`border-zinc-800` en dark mode / `border-zinc-200` en light mode).
   * Soporte nativo para **Dark Mode** (predeterminado) y **Light Mode** con contraste WCAG AA.
2. **Tipografía y Números Tabulares:**
   * Fuente principal: `Inter` o `Geist Sans`; fuente monoespaciada (`Geist Mono` / `JetBrains Mono`) para tokens, IDs y códigos de estado.
   * Uso obligatorio de la clase `tabular-nums` en todas las franjas horarias y en el **temporizador de cuenta regresiva (05:00 $\rightarrow$ 00:00)** del *Soft Lock* para evitar saltos horizontales cada segundo.
3. **Semántica Estricta de Estados en la Grilla Horaria:**
   * **Disponible:** Fondo sutil neutro, borde `1px`, hover reactivo con indicador `+ Reservar`.
   * **Soft Lock Activo (Propio):** Borde ámbar (`amber-500/50`), badge pulsante y cuenta regresiva en vivo del TTL.
   * **Ocupado / Bloqueado por terceros:** Superficie atenuada con patrón sutil rayado o texto deshabilitado (`cursor-not-allowed`).
4. **Flujo de Interacción sin Fricción:**
   * **Selector global de Zona Horaria** visible en la cabecera (ej. `UTC`, `America/Bogota`, `America/Mexico_City`, `Europe/Madrid`) que recalcula toda la grilla al instante.
   * **Slide-over Drawer (Panel Lateral Derecho):** Al hacer clic en una franja libre, se dispara `POST /bookings/lock` y se abre un drawer lateral con los datos de la reserva, el correo del usuario, el contador del `lock_token` y el botón de confirmación (`POST /bookings/confirm`).
   * **Paleta de Comandos (`Cmd+K` / `Ctrl+K`):** Modal ligero para cambiar rápidamente entre salas o saltar a una fecha específica.

---

## 4. Arquitectura y Estructura de Carpetas (Monorepo)

```text
booking-system-platform/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   └── feature_task.md
│   └── workflows/
│       ├── backend-ci.yml          # Ruff + Mypy + Pytest (PostgreSQL & Redis)
│       └── frontend-ci.yml         # ESLint + TypeScript check + Vitest
├── docs/
│   └── ARCHITECTURE.md             # Este documento
├── backend/
│   ├── alembic/
│   │   ├── versions/
│   │   └── env.py
│   ├── src/
│   │   └── app/
│   │       ├── __init__.py
│   │       ├── main.py             # FastAPI app, lifespan, CORS y exception handlers
│   │       ├── core/
│   │       │   ├── config.py
│   │       │   ├── database.py
│   │       │   ├── redis.py
│   │       │   ├── exceptions.py
│   │       │   └── logging.py
│   │       ├── models/
│   │       │   ├── resource.py
│   │       │   └── booking.py
│   │       ├── schemas/
│   │       │   ├── resource.py
│   │       │   └── booking.py
│   │       ├── repositories/
│   │       │   ├── resource_repo.py
│   │       │   └── booking_repo.py
│   │       ├── services/
│   │       │   ├── availability_service.py
│   │       │   ├── lock_service.py
│   │       │   └── booking_service.py
│   │       └── api/
│   │           └── v1/
│   │               ├── router.py
│   │               └── endpoints/
│   │                   ├── health.py
│   │                   ├── resources.py
│   │                   └── bookings.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── unit/
│   │   ├── integration/
│   │   └── e2e/
│   ├── .env.example
│   ├── alembic.ini
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts           # Instancia HTTP base e interceptores de error
│   │   │   ├── resources.ts        # Llamadas a /resources y /availability
│   │   │   └── bookings.ts         # Llamadas a /lock, /confirm y /cancel
│   │   ├── components/
│   │   │   ├── ui/                 # Primitivas shadcn/ui (Button, Drawer, Command, Badge)
│   │   │   ├── layout/
│   │   │   │   ├── Sidebar.tsx     # Navegación de salas y estado del sistema
│   │   │   │   ├── Topbar.tsx      # Selector de fecha, selector TZ y trigger Cmd+K
│   │   │   │   └── CommandMenu.tsx # Paleta rápida Cmd+K
│   │   │   └── booking/
│   │   │       ├── AvailabilityGrid.tsx  # Grilla horaria con estados semánticos
│   │   │       ├── BookingDrawer.tsx     # Drawer lateral de Soft Lock + Countdown
│   │   │       └── ActiveBookingsList.tsx# Listado y cancelación de reservas
│   │   ├── hooks/
│   │   │   ├── useAvailability.ts  # Queries TanStack con auto-refetch
│   │   │   ├── useBookingFlow.ts   # Mutaciones lock -> confirm -> cancel
│   │   │   └── useCountdown.ts     # Hook de cuenta regresiva con tabular-nums
│   │   ├── types/
│   │   │   └── api.ts              # Interfaces TypeScript alineadas con Pydantic
│   │   ├── lib/
│   │   │   └── utils.ts            # Helpers de clases Tailwind y formateo de fechas
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── tests/
│   │   ├── setup.ts
│   │   ├── mocks/                  # Handlers MSW simulando el backend
│   │   └── components/             # Tests unitarios y de integración UI
│   ├── .env.example
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── .gitignore
├── docker-compose.yml              # Levanta postgres, redis, backend y frontend
└── README.md
```

---

## 5. Diseño de Datos (PostgreSQL y Redis)

### 5.1. Esquema Relacional (PostgreSQL)

Requiere habilitar la extensión `btree_gist` en la primera migración de Alembic (`CREATE EXTENSION IF NOT EXISTS btree_gist;`).

**Tabla: `resources`**
| Columna | Tipo | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Identificador único del recurso. |
| `name` | `VARCHAR(120)` | `NOT NULL`, `UNIQUE` | Nombre de la sala o espacio. |
| `description` | `TEXT` | `NULL` | Detalles o equipamiento. |
| `capacity` | `INTEGER` | `NOT NULL`, `CHECK (capacity > 0)` | Capacidad máxima de personas. |
| `is_active` | `BOOLEAN` | `NOT NULL`, default `TRUE` | Habilitado para recibir reservas. |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Fecha de creación en UTC. |

**Tabla: `bookings`**
| Columna | Tipo | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Identificador único de la reserva. |
| `resource_id` | `UUID` | `FK -> resources.id`, `NOT NULL` | Recurso reservado. |
| `user_email` | `VARCHAR(255)` | `NOT NULL`, `INDEX` | Correo del usuario que reserva. |
| `start_time` | `TIMESTAMPTZ` | `NOT NULL` | Inicio de la reserva (UTC). |
| `end_time` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (end_time > start_time)` | Fin de la reserva (UTC). |
| `status` | `VARCHAR(20)` | `NOT NULL`, default `'CONFIRMED'` | Valores: `CONFIRMED`, `CANCELLED`. |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Timestamp de confirmación en UTC. |

**Restricción de Exclusión Anti-Solapamiento en `bookings`:**
```sql
ALTER TABLE bookings
ADD CONSTRAINT no_overlapping_confirmed_bookings
EXCLUDE USING gist (
    resource_id WITH =,
    tstzrange(start_time, end_time, '[)') WITH &&
)
WHERE (status = 'CONFIRMED');
```

### 5.2. Diseño de Llaves en Redis (Soft Locks)

1. **Mutex corto por recurso:** Al evaluar o crear un bloqueo sobre un `resource_id`, se adquiere `mutex:resource:{resource_id}` (`SET NX PX 2000`) para serializar la verificación de cruces.
2. **Llave de Pre-reserva:**
   * **Clave:** `soft_lock:{lock_token}` (`UUIDv4`).
   * **Valor (JSON):** `{"resource_id": "...", "user_email": "...", "start_time": "...", "end_time": "..."}`.
   * **Expiración:** `EX 300` (5 minutos).
3. **Índice de bloqueos activos por recurso:**
   * **Clave:** `resource_locks:{resource_id}` (Redis `SET` con los `lock_token` activos). Limpia tokens expirados al consultarse y rechaza cruces vigentes con `409 Conflict`.

---

## 6. Contratos de la API (Endpoints v1)

| Método | Endpoint | Descripción | Códigos de Respuesta |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Verifica estado de la API, conexión a PostgreSQL y Redis. | `200 OK`, `503 Service Unavailable` |
| `POST` | `/api/v1/resources` | Crea un nuevo recurso reservable. | `201 Created`, `409 Conflict`, `422 Unprocessable Entity` |
| `GET` | `/api/v1/resources` | Lista todos los recursos activos. | `200 OK` |
| `GET` | `/api/v1/resources/{id}/availability` | Query params: `date` (`YYYY-MM-DD`), `tz` (default `UTC`). Devuelve bloques disponibles y ocupados/bloqueados. | `200 OK`, `404 Not Found`, `422 Unprocessable Entity` |
| `GET` | `/api/v1/bookings` | Lista reservas filtradas por `resource_id` o `user_email`. | `200 OK` |
| `POST` | `/api/v1/bookings/lock` | Body: `{resource_id, user_email, start_time, end_time}`. Crea el *Soft Lock* de 5 minutos en Redis. | `201 Created` (`{lock_token, expires_at}`), `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity` |
| `POST` | `/api/v1/bookings/confirm` | Body: `{lock_token}`. Valida el lock en Redis, persiste la reserva en PostgreSQL y borra el lock. | `201 Created`, `410 Gone` (lock expirado), `409 Conflict` |
| `PATCH` | `/api/v1/bookings/{id}/cancel` | Cambia el estado de la reserva a `CANCELLED`. | `200 OK`, `404 Not Found`, `409 Conflict` |

---

## 7. Estándares de Ingeniería, CI/CD y Definition of Done (DoD)

### Flujo de Trabajo Git
* Rama principal estable: `main` | Rama de integración: `develop`.
* Ramas por *Issue*: `feature/issue-{numero}-{descripcion-corta}`.
* **Regla de QA por Issue:** Ninguna rama puede fusionarse sin incluir su propia suite de pruebas automatizadas (`pytest` en backend, `Vitest` en frontend) y aprobar los workflows de CI.

### Definition of Done (DoD)
* **Backend:** Tipado estático (`mypy src`), linter/formato (`ruff`), pruebas en `pytest` y cobertura $\ge$ **85%**.
* **Frontend:** Compilación TypeScript sin errores (`tsc --noEmit`), ESLint limpio, manejo explícito de estados `loading / error / conflict (409)` y pruebas de componentes/flujos en `Vitest + Testing Library`.

---

## 8. Backlog Completo de GitHub Issues

### Issue #1: [Backend] Infraestructura base, modelado en UTC y cálculo de disponibilidad
* **Objetivo:** Configurar el entorno contenedorizado, conexiones asíncronas a PostgreSQL/Redis, migraciones iniciales y endpoints de gestión de recursos y disponibilidad.
* **Tareas Técnicas:**
  * Configurar `docker-compose.yml` (PostgreSQL 16, Redis 7, Backend, Frontend) y `backend/pyproject.toml`.
  * Implementar `core/config.py`, `core/database.py`, `core/redis.py`, CORS y `GET /api/v1/health`.
  * Crear modelos SQLAlchemy (`Resource`, `Booking`) y migración inicial con Alembic habilitando `btree_gist` y restricción de exclusión en `bookings`.
  * Implementar `POST /api/v1/resources`, `GET /api/v1/resources` y `GET /api/v1/resources/{id}/availability` usando `zoneinfo`.
* **Criterios de Aceptación:**
  * `docker compose up` levanta los servicios y aplica migraciones limpiamente.
  * El endpoint de disponibilidad devuelve franjas precisas en `UTC` y zonas horarias locales (`America/Bogota`).
* **Suite de Pruebas Requerida (QA Gate):**
  * `backend/tests/integration/test_health.py`
  * `backend/tests/unit/test_availability_service.py` (cruce de medianoche UTC vs local).
  * `backend/tests/integration/test_resources_api.py`.

---

### Issue #2: [Backend] Motor de Pre-reserva Temporal (Soft Lock) con Redis y TTL
* **Objetivo:** Implementar el bloqueo temporal de horarios en Redis durante 5 minutos antes de la confirmación definitiva.
* **Tareas Técnicas:**
  * Crear `services/lock_service.py` con mutex por recurso y llaves con expiración (`TTL = 300s`).
  * Validar que el rango no se cruce ni con reservas `CONFIRMED` en PostgreSQL ni con otros `soft_locks` activos.
  * Implementar `POST /api/v1/bookings/lock` con validaciones Pydantic (`start_time < end_time`, fechas futuras).
* **Criterios de Aceptación:**
  * Retorna HTTP `201` con `lock_token` y `expires_at` en ISO 8601 UTC.
  * Rechaza solapamientos totales o parciales con HTTP `409 Conflict`.
  * Libera automáticamente el horario al expirar el TTL en Redis.
* **Suite de Pruebas Requerida (QA Gate):**
  * `backend/tests/integration/test_soft_lock.py`: creación exitosa, rechazo `409` por solapamiento con lock o reserva confirmada, expiración automática del TTL y validación `422`.

---

### Issue #3: [Backend] Confirmación Transaccional, Prevención de Solapamientos y Cancelación
* **Objetivo:** Completar el ciclo de vida de la reserva con confirmación transaccional y cancelación.
* **Tareas Técnicas:**
  * Implementar `POST /api/v1/bookings/confirm`: valida `lock_token` en Redis, inserta en PostgreSQL dentro de transacción, captura `IntegrityError` (GiST) como `409 Conflict` y elimina el lock en Redis.
  * Implementar `GET /api/v1/bookings` y `PATCH /api/v1/bookings/{id}/cancel`.
* **Criterios de Aceptación:**
  * Confirmar un token válido persiste la reserva en PostgreSQL y borra el lock en Redis.
  * Confirmar un token expirado o ya utilizado responde con HTTP `410 Gone`.
  * Cancelar una reserva cambia su estado a `CANCELLED` y libera el horario de inmediato.
* **Suite de Pruebas Requerida (QA Gate):**
  * `backend/tests/integration/test_booking_confirmation.py`: flujo lock $\rightarrow$ confirm $\rightarrow$ verificación DB/Redis, token expirado (`410`), intento directo de solapamiento en repositorio (error GiST) y cancelación.

---

### Issue #4: [Frontend] Shell Linear/Modern SaaS, Selector de Zona Horaria y Grilla de Disponibilidad
* **Objetivo:** Construir la aplicación base en React + TypeScript con diseño minimalista estilo Linear y visualización interactiva de disponibilidad por sala y fecha.
* **Tareas Técnicas:**
  * Configurar Vite, Tailwind CSS, shadcn/ui, modo oscuro/claro, tipografía `Inter` + `Geist Mono` (`tabular-nums`) y TanStack Query.
  * Construir `Sidebar.tsx` (listado de salas y creación rápida de sala), `Topbar.tsx` (navegación de fechas y selector de zona horaria global) y `CommandMenu.tsx` (`Cmd+K`).
  * Construir `AvailabilityGrid.tsx` mostrando bloques horarios con estados semánticos claros (Disponible, Bloqueado temporalmente, Ocupado).
* **Criterios de Aceptación:**
  * Cambiar la zona horaria en la barra superior actualiza las horas mostradas en la grilla sin perder sincronía con el backend en UTC.
  * El atajo `Cmd+K` / `Ctrl+K` permite cambiar de sala desde el teclado.
* **Suite de Pruebas Requerida (QA Gate):**
  * `frontend/tests/components/AvailabilityGrid.test.tsx`: renderizado correcto de estados (libre, locked, ocupado), conversión de zona horaria y manejo de errores de red con MSW.

---

### Issue #5: [Frontend] Flujo Interactivo de Soft Lock, Countdown en Vivo y Confirmación
* **Objetivo:** Implementar el panel lateral (*Slide-over Drawer*) que ejecuta el bloqueo temporal en Redis, muestra la cuenta regresiva en vivo y confirma o cancela reservas.
* **Tareas Técnicas:**
  * Crear `useCountdown.ts` con actualización cada segundo y formato `MM:SS` en `tabular-nums`.
  * Construir `BookingDrawer.tsx`: al seleccionar una franja libre solicita el `lock_token` (`POST /bookings/lock`), inicia el temporizador de 5 minutos, valida el email con Zod y permite confirmar (`POST /bookings/confirm`).
  * Manejar conflictos `409 Conflict` (cuando otro usuario bloqueó el cupo milisegundos antes) mostrando una notificación clara y refrescando la grilla automáticamente.
  * Construir `ActiveBookingsList.tsx` con opción de cancelar reservas (`PATCH /bookings/{id}/cancel`).
* **Criterios de Aceptación:**
  * El temporizador descuenta segundo a segundo sin saltos visuales; al llegar a `00:00` deshabilita el botón de confirmar e indica expiración.
  * Tras confirmar o cancelar, la grilla de disponibilidad se invalida y actualiza automáticamente vía TanStack Query.
* **Suite de Pruebas Requerida (QA Gate):**
  * `frontend/tests/components/BookingFlow.test.tsx`: flujo completo clic en horario $\rightarrow$ lock $\rightarrow$ avance de reloj (`vi.useFakeTimers()`) $\rightarrow$ confirmación exitosa, y prueba de manejo de error `409 Conflict` y expiración de tiempo.

---

### Issue #6: [Full-Stack QA] Pruebas E2E, Simulación de Alta Concurrencia y Documentación Final
* **Objetivo:** Validar el sistema completo bajo estrés de concurrencia y dejar el repositorio documentado para portafolio profesional.
* **Tareas Técnicas:**
  * Implementar `backend/tests/e2e/test_concurrency_stress.py` lanzando 25 peticiones concurrentes (`asyncio.gather`) sobre el mismo recurso y horario.
  * Implementar `backend/tests/e2e/test_full_user_journey.py` recorriendo todo el ciclo de vida.
  * Verificar cobertura $\ge$ 85% en backend y pipelines de GitHub Actions (`backend-ci.yml` y `frontend-ci.yml`) en verde.
  * Redactar `README.md` raíz con arquitectura, capturas/descripción UI, guía de inicio rápido con `docker compose up` y explicación técnica (UTC, Redis TTL, PostgreSQL GiST).
* **Criterios de Aceptación:**
  * De 25 clientes compitiendo simultáneamente por el mismo horario, **exactamente 1** obtiene `201 Created` y **24** reciben `409 Conflict` sin errores `500`.
  * Todo el stack (`postgres`, `redis`, `backend`, `frontend`) funciona integrado mediante `docker compose up --build`.
* **Suite de Pruebas Requerida (QA Gate):**
  * `backend/tests/e2e/test_full_user_journey.py`
  * `backend/tests/e2e/test_concurrency_stress.py`

---

## 9. Instrucciones de Inicialización para el Agente

Ejecuta los siguientes pasos iniciales en orden y detente antes de implementar la lógica de negocio de la Issue #1 para permitir una revisión inicial:

1. **Scaffolding del Monorepo:** Crea la estructura exacta de directorios definida en la **Sección 4** (`backend/`, `frontend/`, `docs/`, `.github/`).
2. **Configuración de Infraestructura y CI:**
   * Genera `backend/pyproject.toml` con todas las dependencias y reglas de `ruff`, `mypy` y `pytest` (`asyncio_mode = "auto"`).
   * Genera `frontend/package.json` con React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui dependencies, TanStack Query, Lucide React, Vitest, Testing Library y MSW.
   * Genera `docker-compose.yml` en la raíz levantando `postgres`, `redis`, `backend` y `frontend` con *healthchecks*.
   * Genera `.github/workflows/backend-ci.yml` y `.github/workflows/frontend-ci.yml`.
   * Guarda este documento como `docs/ARCHITECTURE.md`.
3. **Creación de Issues en GitHub:** Si tienes acceso a herramientas de GitHub/CLI (`gh issue create`), crea las **6 Issues** detalladas en la **Sección 8** exactamente con sus títulos, criterios de aceptación y pruebas requeridas; de lo contrario, genera `docs/BACKLOG.md` con las 6 plantillas listas para copiar.
4. **Confirmación:** Presenta un resumen de los archivos creados y espera confirmación para crear la rama `feature/issue-1-base-availability` y comenzar con la **Issue #1**.
