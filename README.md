# India DVA Control Tower

An evidence-led workspace for managing Domestic Value Addition (DVA) data, supplier declarations, product bills of material, calculation runs and audit reviews for Indian electronics and IT hardware value chains.

> **Regulatory disclaimer:** This project is a workflow and calculation-support platform, not a legal determination engine. DVA rules vary by scheme, product category, notification and effective date. A configured percentage must never be presented as proof of scheme eligibility. Production use requires the applicable Gazette/notification, exclusions, caps, mandatory activities, attribution rules and cost methodology to be reviewed and approved by qualified domain experts.

## Project status

The repository contains an early end-to-end workflow foundation for organisation, product/BOM, supplier declaration, evidence review, DVA calculation, exception handling and auditor decision. Authentication, binary evidence storage, migrations, integrations and production hardening remain follow-on work.

## Product scope

- Organisation, facility and user workspace foundations
- Product catalogue and immutable product/BOM revisions
- Supplier declarations and supporting evidence
- Evidence register with provenance and review status
- Versioned, effective-dated DVA rule sets
- Reproducible calculation runs with input/output snapshots
- Exceptions, auditor review and append-only audit events
- Exportable review-ready reports (planned)

## Architecture

| Layer | Technology |
|---|---|
| Web application | Next.js 16.4.6, React 19.3.1, TypeScript |
| API | FastAPI, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy, Alembic |
| Background jobs | Redis + Celery (planned) |
| Evidence storage | S3-compatible storage / MinIO (planned) |
| Identity | OIDC / Keycloak (planned) |
| Local development | Docker Compose |

## Repository layout (target)

```
apps/
  web/                 Next.js workspace
services/
  api/                 FastAPI service
  calculation/         Versioned DVA calculation domain
infra/
  docker-compose.yml
docs/
  architecture.md
  regulatory-model.md
```

## Core design principles

1. **Traceability:** every declaration, evidence item, rule set and calculation run has a stable identity and provenance.
2. **Versioning:** product/BOM revisions and rule sets are immutable once used in a calculation.
3. **Reproducibility:** each run records the exact rule version and a snapshot of the inputs and outputs.
4. **Human review:** exceptions and unsupported data are surfaced; the system does not silently infer missing values.
5. **Separation of facts and decisions:** domestic sourcing evidence, cost attribution and scheme eligibility are distinct concepts.
6. **Security by default:** tenant isolation, least privilege, protected evidence and auditable access are required before production deployment.

## DVA calculation boundary

A simple domestic-cost-share ratio may be useful as an analytical indicator, but it is not a universal regulatory DVA formula. The engine must be configured per applicable scheme and product category. It must support, where applicable:

- eligible and ineligible cost components;
- domestic value-chain attribution and imported content treatment;
- exclusions, caps, thresholds and mandatory activities;
- effective dates and transition provisions;
- R&D, design, IPR and other scheme-specific treatment;
- evidence requirements and reviewer overrides with reasons.

No production rule set should be enabled without a source citation, effective period, methodology note and approval record.

## Getting started

The initial repository scaffold is being added incrementally. See the service-specific READMEs as they appear. The intended local workflow is Docker Compose with PostgreSQL and the API/web services.

## Contributing

Issues and pull requests are welcome. Please include tests for calculation changes and cite the governing scheme/notification when changing regulatory logic.

## License

License to be selected before the first public release.

## Run locally

Prerequisites: Docker Engine and Docker Compose. The web image uses Node.js 22.

```bash
git clone https://github.com/vivekkushwaha08/india-dva-control-tower.git
cd india-dva-control-tower
docker compose -f infra/docker-compose.yml up --build
```

- Web dashboard: http://localhost:3000
- API health: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432 (database/user: dva_control_tower / dva)

The default database password is intended only for local development. Set POSTGRES_PASSWORD to a strong secret before using the stack in any shared environment. Do not expose the development API or database publicly.

## Current implementation status

Implemented in this foundation release:
- FastAPI application, SQLAlchemy domain models and starter CRUD endpoints for organisations, products, suppliers and rule sets.
- Product revision creation with BOM line items.
- Standalone declared-cost-share calculation module and unit tests.
- Next.js dashboard shell and local Docker Compose stack.

Not yet implemented:
- OIDC login, RBAC and organisation-level tenant isolation;
- supplier-facing declaration submission and approval workflows;
- secure evidence upload/download and object storage;
- calculation-run API with immutable snapshots and rule-set validation;
- auditor review, exception management and report exports;
- Alembic migration workflow, CI, integration tests and production deployment hardening.

This is an initial development scaffold, not a production-ready compliance system.
\n\nSee [the end-to-end workflow runbook](docs/workflow-runbook.md) for the complete API sequence and sample requests. The workflow UI is available at `/workflow` after starting the Docker Compose stack.\n