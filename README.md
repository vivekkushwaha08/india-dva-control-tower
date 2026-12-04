# India DVA Control Tower

Role-based platform foundation for Domestic Value Addition (DVA) workflows across manufacturers, suppliers and independent auditors.

> **Regulatory boundary:** This platform supports evidence-led workflow and calculation analysis; it is not a legal determination engine. Scheme-specific DVA logic must be sourced from applicable official notifications, reviewed by qualified domain experts, versioned and approved before use. Analytical cost-share outputs are not statutory eligibility determinations.

## Monorepo structure

- `frontend/manufacturer-portal` — manufacturer workspace for product/BOM, supplier onboarding, evidence, calculations and remediation.
- `frontend/supplier-portal` — supplier assignment inbox, BOM-line declaration submission and declaration history.
- `frontend/auditor-portal` — independent review queue, calculation provenance, exception review and auditor decisions.
- `backend/app/api` — FastAPI routers, including role-specific supplier and auditor APIs.
- `backend/app/modules` — domain services and bounded contexts.
- `backend/app/dva_engine` — deterministic DVA calculation engine.
- `backend/app/workers` — asynchronous processing.
- `backend/app/integrations` — external system adapters.
- `backend/app/models`, `schemas`, `common` — persistence, contracts and shared primitives.
- `backend/migrations`, `backend/tests` — database evolution and test suites.
- `configuration` — rule sets, product categories, evidence types and import templates.
- `deployment` — Docker, Nginx and monitoring assets.
- `documentation` — architecture, API, database, regulatory and user guides.

The original `apps/`, `services/`, `docs/` and `infra/` directories are retained temporarily as a compatibility snapshot during the migration.

## Run locally

Prerequisites: Docker Engine and Docker Compose.

```bash
git clone https://github.com/vivekkushwaha08/india-dva-control-tower.git
cd india-dva-control-tower
docker compose up --build
```

- Manufacturer portal: http://localhost:3000
- Supplier portal: http://localhost:3001
- Auditor portal: http://localhost:3002
- FastAPI docs: http://localhost:8000/docs
- Nginx entry point: http://localhost:8080

Set `POSTGRES_PASSWORD` before using a shared environment. The default is for local development only.

## Role workflows

### Supplier portal

1. Enter the supplier record ID and load assignments.
2. Review only BOM lines assigned to that supplier.
3. Submit declaration reference, origin, declared value and validity period.
4. Optionally associate a registered evidence record ID.
5. Track submitted/accepted/rejected/clarification status in declaration history.

Supplier API:
- `GET /api/v1/supplier-portal/{supplier_id}/assignments`
- `GET /api/v1/supplier-portal/{supplier_id}/declarations`
- `POST /api/v1/supplier-portal/{supplier_id}/declarations`
- `POST /api/v1/supplier-portal/{supplier_id}/evidence`

### Auditor portal

1. Enter the manufacturer organisation ID and load the review queue.
2. Open a calculation run and inspect its input snapshot, output snapshot and exception register.
3. Review source rule-set provenance and the declaration/evidence references.
4. Record approved, conditional or rejected decision with comments and structured findings.
5. Approval is blocked while run-level exceptions remain open.

Auditor API:
- `GET /api/v1/auditor-portal/organisations/{organisation_id}/review-queue`
- `GET /api/v1/auditor-portal/calculation-runs/{run_id}`
- `POST /api/v1/auditor-portal/calculation-runs/{run_id}/reviews`

## Current implementation boundary

The manufacturer portal retains the original end-to-end workflow UI. Supplier and auditor portals now have working API-backed declaration and review flows. Role IDs are still entered manually for development; this is not authentication.

Not production-ready: OIDC/RBAC, tenant isolation, secure object storage and malware scanning, Alembic migrations, tamper-evident audit storage, complete integrations, and scheme-specific validated statutory calculations. Evidence registration currently stores metadata/storage keys, not uploaded binary files. Do not use confidential production data.

Run backend tests locally with `PYTHONPATH=backend python -m unittest discover -s backend/tests -v`. CI builds all three portals and runs backend tests.
