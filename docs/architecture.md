# Architecture overview

## Context

India DVA Control Tower is a multi-organisation evidence and workflow platform. Manufacturers maintain products and BOM revisions; suppliers submit origin declarations and evidence; reviewers inspect evidence and calculation runs.

## Logical components

- Web portal: manufacturer, supplier and auditor workspaces (frontend scaffold planned).
- API: FastAPI service exposing organisation, product, supplier, revision and rule-set resources.
- Relational store: PostgreSQL stores business entities and traceable relationships.
- Calculation domain: deterministic Python module; calculations consume explicit cost/origin inputs and return a snapshot.
- Evidence storage: S3-compatible object storage is planned; the current data model stores a storage key and optional SHA-256 checksum.
- Identity: OIDC integration and tenant-aware authorization are required before deployment beyond local development.

## Trust boundaries and production requirements

The current API is a development scaffold. It does not yet implement authentication, authorization, tenant isolation, malware scanning, upload validation, rate limiting, encryption policy, production migrations, or a full immutable audit trail. Do not expose it publicly or load real personal, supplier-confidential or commercially sensitive data.

Before production: add OIDC, enforce organisation scope in every query, use Alembic migrations, use a secret manager, configure TLS and private networking, implement immutable audit-event writes, object-level access controls, backup/restore tests, observability and security testing.

## Calculation integrity

Each calculation run must pin a product revision and a specific approved rule-set version. Persist immutable input and output snapshots, engine version, timestamp, actor and source evidence. A rule-set must include source reference, effective dates, methodology, approval and change history. Never update a rule-set version that has already been used; publish a new version instead.
