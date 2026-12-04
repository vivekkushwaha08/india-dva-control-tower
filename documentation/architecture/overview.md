# Architecture overview

The platform has three independently deployable role portals backed by a modular FastAPI API and a deterministic DVA calculation engine.

- Manufacturer portal: product/BOM management, supplier onboarding, evidence review, calculation orchestration and remediation.
- Supplier portal: supplier-specific assigned BOM inbox, declaration submission and declaration history.
- Auditor portal: review queue, immutable calculation input/output snapshots, exception inspection and independent decisions.
- Backend API: transport layer, validation and orchestration. Role-specific routers are under `backend/app/api`.
- Domain modules: supplier and auditor workflow services are under `backend/app/modules`; extend this layer for organisation, product/BOM, evidence, rules, calculation, exceptions and audit.
- DVA engine: scheme/category-specific effective-dated calculations and reproducible snapshots.
- Workers/integrations: asynchronous scanning, imports, notifications and external adapters.

Portals communicate through API contracts only and must never connect directly to PostgreSQL. Supplier and auditor services apply domain checks, but route-supplied IDs are not a substitute for authenticated principal/tenant context.
