# API documentation

FastAPI OpenAPI documentation is served at `/docs` in development. Keep versioned endpoint contracts and examples here. Client portals must call the API; they must never connect directly to PostgreSQL.

## Supplier portal

All paths use `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/supplier-portal/{supplier_id}/assignments` | Return BOM lines explicitly assigned to the supplier |
| GET | `/supplier-portal/{supplier_id}/declarations` | Return declaration history for the supplier |
| POST | `/supplier-portal/{supplier_id}/declarations` | Submit a declaration for an assigned BOM line |
| POST | `/supplier-portal/{supplier_id}/evidence` | Register evidence metadata under the supplier's manufacturer organisation |

Declaration creation verifies supplier-to-BOM assignment, organisation relationship and validity dates. Supplier ID in the payload must match the route ID. This is an application-level consistency check, not an authentication boundary.

## Auditor portal

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/auditor-portal/organisations/{organisation_id}/review-queue` | List calculation runs and open exception counts |
| GET | `/auditor-portal/calculation-runs/{run_id}` | Return run snapshots, product/revision, exceptions and prior reviews |
| POST | `/auditor-portal/calculation-runs/{run_id}/reviews` | Record one independent decision |

An approved decision is rejected while run-level exceptions remain open. A calculation run accepts one final auditor decision; create a new calculation run for re-review.

## Security note

These endpoints currently use route-supplied supplier and organisation IDs. Production deployment must derive actor and tenant scope from verified OIDC claims and enforce role-based access control server-side.
