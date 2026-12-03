# India DVA Control Tower

Role-based platform foundation for Domestic Value Addition (DVA) workflows across manufacturers, suppliers and independent auditors.

> **Regulatory boundary:** This application is a workflow and calculation-support platform, not a legal determination engine. Scheme-specific DVA logic must be sourced from applicable official notifications, reviewed by qualified domain experts, versioned and approved before use. Analytical cost-share outputs are not statutory eligibility determinations.

## Monorepo structure

- `frontend/manufacturer-portal` — manufacturer workspace (product/BOM, supplier onboarding, evidence, calculations and remediation).
- `frontend/supplier-portal` — supplier declarations, evidence submissions and clarification workflow.
- `frontend/auditor-portal` — independent review, evidence traceability, exceptions and decisions.
- `backend/app/api` — FastAPI transport/API layer.
- `backend/app/modules` — domain services and bounded contexts.
- `backend/app/dva_engine` — deterministic DVA calculation engine.
- `backend/app/workers` — asynchronous processing.
- `backend/app/integrations` — external system adapters.
- `backend/app/models`, `schemas`, `common` — persistence, contracts and shared primitives.
- `backend/migrations`, `backend/tests` — database evolution and test suites.
- `configuration` — rule sets, product categories, evidence types and import templates.
- `deployment` — Docker, Nginx and monitoring assets.
- `documentation` — architecture, API, database, regulatory and user guides.

The original application sources remain under `apps/`, `services/`, `docs/` and `infra/` as a compatibility snapshot during the migration. The new paths are the target layout for further development.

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
- PostgreSQL: localhost:5432

Set `POSTGRES_PASSWORD` before using a shared environment. The default is for local development only.

## Current implementation boundary

The manufacturer portal retains the existing end-to-end workflow UI. Supplier and auditor portals are initial role-specific application shells; their full API workflows and authentication are not yet implemented. The backend routes and models are preserved from the first implementation and are being progressively decomposed into the target module structure.

Not production-ready: OIDC/RBAC, tenant isolation, secure object storage and malware scanning, Alembic migrations, tamper-evident audit storage, complete integrations, and scheme-specific validated statutory calculations. Do not use confidential production data.

See `documentation/` and `docs/` for architecture, regulatory model and workflow runbook.
