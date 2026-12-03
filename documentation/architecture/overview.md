# Architecture overview

The platform has three independently deployable role portals backed by a modular FastAPI API and a deterministic DVA calculation engine.

- Manufacturer portal: product/BOM management, supplier onboarding, evidence review, calculation orchestration and remediation.
- Supplier portal: declaration submission, evidence and clarification workflow.
- Auditor portal: independent evidence/calculation review, exception verification and decision recording.
- Backend API: authentication boundary, tenant scoping, validation and orchestration.
- Domain modules: organisation, product/BOM, supplier, evidence, rules, calculation, exceptions and audit.
- DVA engine: scheme/category-specific effective-dated calculations and reproducible snapshots.
- Workers/integrations: asynchronous scanning, imports, notifications and external adapters.

Portals communicate through API contracts only and must never connect directly to PostgreSQL.
