## Descripción del Cambio
Closes #<NÚMERO_DE_ISSUE>

Resume brevemente qué implementa o corrige este Pull Request.

---

## QA Gate Checklist (Obligatorio para Merge)
> Basado en [`docs/QA_STANDARD.md`](docs/QA_STANDARD.md) y [`docs/templates/QA_REPORT_TEMPLATE.md`](docs/templates/QA_REPORT_TEMPLATE.md).

### 1. Calidad Estática y Tipado
- [ ] Backend: `ruff check .`, `ruff format --check .` y `mypy src` sin errores *(o N/A)*
- [ ] Frontend: `npm run lint` y `npm run typecheck` (`tsc --noEmit`) sin errores *(o N/A)*

### 2. Pruebas Automatizadas y Cobertura
- [ ] Todos los casos de prueba (`TC-<N>.x`) definidos para esta Issue en `docs/QA_STANDARD.md` pasaron (`PASS`)
- [ ] Backend: `pytest` en verde con cobertura >= **85%** y sin tests omitidos *(o N/A)*
- [ ] Frontend: `npm run test` (`Vitest + Testing Library + MSW`) en verde *(o N/A)*

### 3. Integridad de Dominio y CI
- [ ] Se respetan las reglas inmutables (UTC, Redis TTL 300s, GiST `EXCLUDE`, Soft-Delete `CANCELLED`, UI `tabular-nums`)
- [ ] Workflows de GitHub Actions (`backend-ci.yml` / `frontend-ci.yml`) en verde

---

## Evidencia / Reporte QA
- **Cobertura reportada:** `__%`
- **Casos ejecutados:** `TC-x.1` ... `TC-x.n`
- **Dictamen:** `APTA PARA MERGE` / `NO APTA PARA MERGE`
