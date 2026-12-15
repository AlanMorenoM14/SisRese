# Reporte de Validación QA — Issue #<NÚMERO>

> Copia o completa esta plantilla en la descripción del Pull Request (o como archivo de evidencia temporal durante la revisión) antes de fusionar hacia `develop` o `main`, siguiendo los criterios de [`docs/QA_STANDARD.md`](../QA_STANDARD.md).

---

## 1. Metadatos de la Validación

| Campo | Valor |
| :--- | :--- |
| **Issue** | `#<NÚMERO> — <Título exacto de la Issue>` |
| **Rama evaluada** | `feature/issue-<NÚMERO>-<descripcion-corta>` |
| **Rama destino** | `develop` / `main` |
| **Commit SHA evaluado** | `<hash_corto>` |
| **Responsable QA / Revisor** | `<Nombre>` |
| **Fecha** | `YYYY-MM-DD` |
| **Entorno de ejecución** | Local (`docker compose` / venv) \| GitHub Actions CI |

---

## 2. Gate 1 — Calidad Estática, Formato y Tipado

### Backend (`backend/`)
- [ ] `ruff check .` $\rightarrow$ `0` errores
- [ ] `ruff format --check .` $\rightarrow$ `0` archivos por formatear
- [ ] `mypy src` $\rightarrow$ `0` errores en modo `strict`
- [ ] N/A (esta Issue no modifica `backend/`)

### Frontend (`frontend/`)
- [ ] `npm run lint` (`eslint .`) $\rightarrow$ `0` errores
- [ ] `npm run typecheck` (`tsc --noEmit`) $\rightarrow$ `0` errores
- [ ] N/A (esta Issue no modifica `frontend/`)

---

## 3. Gate 2 — Ejecución de Pruebas Automatizadas

| Suite / Comando | Total | Passed | Failed | Skipped | Cobertura | Evidencia / Archivo |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `pytest` (Backend) | - | - | - | - | `__%` (>= 85%) | `backend/tests/...` |
| `npm run test` (Frontend) | - | - | - | - | N/A | `frontend/tests/...` |

### Detalle de Casos de Prueba Ejecutados (según `docs/QA_STANDARD.md`)

| ID Caso | Descripción corta | Tipo | Resultado (`PASS` / `FAIL` / `N/A`) | Notas / Evidencia |
| :--- | :--- | :--- | :---: | :--- |
| `TC-<N>.1` | `<Descripción>` | Unit / Integration / Component / E2E | `PASS` | |
| `TC-<N>.2` | `<Descripción>` | | `PASS` | |
| `TC-<N>.3` | `<Descripción>` | | `PASS` | |

---

## 4. Gate 3 — Reglas de Dominio e Integridad Técnica

- [ ] **Estándar UTC:** Todas las fechas se reciben con zona horaria ISO 8601 y se persisten en `TIMESTAMPTZ` (UTC). *(o N/A)*
- [ ] **Soft Lock Redis (300s):** Bloqueo con mutex + TTL 300s + índice por recurso. *(o N/A)*
- [ ] **Restricción GiST en PostgreSQL:** Sin solapamientos posibles en `bookings` (`CONFIRMED`). *(o N/A)*
- [ ] **Inmutabilidad Histórica:** Cancelaciones usan `status = 'CANCELLED'`, sin `DELETE` físico. *(o N/A)*
- [ ] **UI Linear / Modern SaaS:** `tabular-nums`, bordes `1px`, manejo explícito de `loading`, `error` y `409 Conflict`. *(o N/A)*
- [ ] **Seguridad:** Sin credenciales, tokens ni `.env` reales commiteados.

---

## 5. Gate 4 — Pipelines CI/CD

- [ ] `.github/workflows/backend-ci.yml` en **verde** (o N/A)
- [ ] `.github/workflows/frontend-ci.yml` en **verde** (o N/A)

---

## 6. Hallazgos y Defectos Encontrados

| ID | Severidad (`Blocker` / `Major` / `Minor`) | Descripción del hallazgo | Estado (`Abierto` / `Corregido`) |
| :--- | :---: | :--- | :---: |
| `BUG-1` | - | Ninguno | - |

---

## 7. Dictamen Final de Merge

- [ ] **APTA PARA MERGE** — Cumple todos los *Quality Gates* (`0` Blockers, `0` Majors, cobertura $\ge$ 85%, CI en verde).
- [ ] **NO APTA PARA MERGE** — Bloqueada por hallazgos `Blocker`/`Major` o fallos en pruebas/CI.

**Observaciones finales:**
`<Resumen breve de aprobación o acciones requeridas antes de re-evaluar>`
