# Implementation checkpoint

## End-to-end workflow foundation

The current API and web workflow support this sequence:

1. Create manufacturer organisation.
2. Register product and supplier.
3. Create a product revision and BOM lines.
4. Register evidence metadata and record evidence acceptance/rejection.
5. Submit supplier declaration for a specific BOM line and record review decision.
6. Create a scheme/category-specific rule set and explicitly approve it with a named approver and rationale.
7. Run a reproducible analytical cost-share calculation against the pinned BOM revision and rule-set version.
8. Review and resolve missing declaration, unknown origin and missing/unverified evidence exceptions.
9. Record one auditor decision against the calculation run.
10. Query organisation audit events.

## Calculation guardrails

- Only accepted, currently valid supplier declarations are used.
- Declaration supplier must match the BOM line supplier.
- Evidence must be separately accepted.
- Unknown origin and unsupported lines are surfaced as high-severity exceptions.
- An approved auditor decision is blocked while exceptions remain open.
- The result is always marked `NOT_ASSESSED`; rule-set methodology JSON is stored and version-pinned but not interpreted by this starter engine.

## Release boundary

This checkpoint is a development foundation. OIDC, RBAC, tenant isolation, secure binary evidence storage, malware scanning, schema migrations, production-grade audit immutability, statutory scheme-specific calculation logic and deployment hardening remain outstanding.
