# End-to-end workflow runbook

This runbook exercises the current API from organisation setup through auditor review. Run the API locally first:

```bash
docker compose -f infra/docker-compose.yml up --build
```

API base URL: `http://localhost:8000/api/v1`. Swagger: `http://localhost:8000/docs`. Replace every uppercase placeholder such as `ORG_ID`, `PRODUCT_ID` or `RUN_ID` with the numeric ID returned by the preceding request before running the example; placeholders are not literal JSON values.

> Development-only: the API currently has no authentication, authorisation or tenant isolation. Do not use real supplier-confidential or personal data. Evidence registration stores metadata and a storage key only; it does not upload or scan files.

## 1. Create an organisation

```bash
curl -X POST http://localhost:8000/api/v1/organisations \
  -H 'Content-Type: application/json' \
  -d '{"name":"Example Electronics Pvt Ltd","legal_name":"Example Electronics Private Limited"}'
```

Record the returned `id` as `ORG_ID`.

## 2. Create a product and supplier

```bash
curl -X POST http://localhost:8000/api/v1/products \
  -H 'Content-Type: application/json' \
  -d '{"organisation_id":ORG_ID,"sku":"CTRL-001","name":"Control Module","category":"Electronics Control Module"}'

curl -X POST http://localhost:8000/api/v1/suppliers \
  -H 'Content-Type: application/json' \
  -d '{"organisation_id":ORG_ID,"name":"Example Components India","country_code":"IN"}'
```

Record `PRODUCT_ID` and `SUPPLIER_ID`.

## 3. Create a product revision and BOM

```bash
curl -X POST http://localhost:8000/api/v1/products/PRODUCT_ID/revisions \
  -H 'Content-Type: application/json' \
  -d '{"revision":"A","bom_items":[{"part_number":"PCB-100","description":"Main printed circuit board","supplier_id":SUPPLIER_ID,"quantity":1,"unit_cost":1250,"origin_status":"unknown","cost_component":"material"}]}'
```

Record `REVISION_ID`. Retrieve the BOM item ID from `GET /products/PRODUCT_ID/revisions`; record it as `BOM_ITEM_ID`.

## 4. Register evidence metadata

```bash
curl -X POST http://localhost:8000/api/v1/evidence \
  -H 'Content-Type: application/json' \
  -d '{"organisation_id":ORG_ID,"evidence_type":"supplier_origin_declaration","title":"Supplier declaration SUP-001","storage_key":"dev-only/supplier/SUP-001.pdf","checksum_sha256":null}'
```

Record `EVIDENCE_ID`. The referenced object must be managed separately in this development release.

Review the evidence record before accepting the supplier declaration:

```bash
curl -X POST http://localhost:8000/api/v1/evidence/EVIDENCE_ID/review \
  -H 'Content-Type: application/json' \
  -d '{"decision":"accepted","reviewer":"evidence-reviewer","note":"Document authenticity and supplier linkage checked."}'
```

Only evidence with status `accepted` is treated as verified support during calculation. Evidence rejected or still submitted creates a high-severity exception.

## 5. Submit and review supplier declaration

```bash
curl -X POST http://localhost:8000/api/v1/declarations \
  -H 'Content-Type: application/json' \
  -d '{"supplier_id":SUPPLIER_ID,"bom_item_id":BOM_ITEM_ID,"declaration_ref":"SUP-001","declared_origin":"domestic","declared_value":1250,"currency":"INR","valid_from":"2026-12-03T00:00:00Z","evidence_id":EVIDENCE_ID,"submitted_by":"supplier-user"}'

curl -X POST http://localhost:8000/api/v1/declarations/DECLARATION_ID/review \
  -H 'Content-Type: application/json' \
  -d '{"decision":"accepted","reviewer":"compliance-reviewer","note":"Declaration and supporting evidence reviewed."}'
```

Only accepted declarations that are currently within their validity period are considered by a calculation. A declaration must match the supplier assigned to the BOM line. Its evidence record must also have been separately accepted.

## 6. Create and approve a scheme rule-set

The category must match the product category. Replace the example methodology with a reviewed, scheme-specific methodology and cite the governing notification.

```bash
curl -X POST http://localhost:8000/api/v1/rule-sets \
  -H 'Content-Type: application/json' \
  -d '{"code":"EXAMPLE-ELECTRONICS-DVA-2026","version":"1.0","scheme_name":"Example scheme - not a real rule","category":"Electronics Control Module","effective_from":"2026-12-03T00:00:00Z","source_reference":"Replace with Gazette notification number, date and clause","methodology":{"review_status":"illustrative only","eligible_cost_heads":[],"exclusions":[]}}'

curl -X POST http://localhost:8000/api/v1/rule-sets/RULE_SET_ID/approve \
  -H 'Content-Type: application/json' \
  -d '{"approver":"scheme-methodology-owner","approval_note":"Methodology reviewed against the cited authoritative scheme source and approved for this test dataset."}'
```

Rule-sets are created unapproved; the explicit approval endpoint records approver, timestamp and rationale.

## 7. Run the calculation

```bash
curl -X POST http://localhost:8000/api/v1/calculation-runs \
  -H 'Content-Type: application/json' \
  -d '{"revision_id":REVISION_ID,"rule_set_id":RULE_SET_ID,"performed_by":"compliance-analyst"}'
```

The run stores immutable-by-API input and output snapshots, including BOM costs, declaration/evidence references, rule-set version and engine version. Missing accepted declarations, unknown declared origin or missing/unverified evidence create high-severity exceptions. The output always uses `qualification_status: NOT_ASSESSED`; the declared domestic cost-share is not a statutory eligibility decision.

## 8. Resolve exceptions and record auditor decision

Retrieve open exceptions:

```bash
curl 'http://localhost:8000/api/v1/exceptions?organisation_id=ORG_ID&status=open'
```

Resolve each exception using `POST /exceptions/EXCEPTION_ID/resolve` with `{"resolution_note":"...","resolved_by":"..." }`. An auditor cannot mark a run approved while any exception for that run remains open. Conditional and rejected decisions remain available.

```bash
curl -X POST http://localhost:8000/api/v1/calculation-runs/RUN_ID/reviews \
  -H 'Content-Type: application/json' \
  -d '{"reviewer":"independent-auditor","decision":"approved","comments":"Reviewed evidence, declarations and calculation snapshot.","findings":{}}'
```

## 9. Audit trail

`GET /audit-events?organisation_id=ORG_ID` returns the recorded workflow events for the organisation. Global rule-set approval events currently have a null organisation scope and are not returned by that organisation-filtered endpoint.

## Known implementation boundaries

- No OIDC, RBAC, organisation-level tenant enforcement or user identity verification yet.
- Evidence API stores metadata only; S3/MinIO upload, malware scanning, access-controlled download and retention policy are not yet implemented. Evidence metadata can be reviewed and accepted/rejected.
- Calculation uses BOM extended cost (quantity × unit cost) and the accepted supplier declaration's declared origin. The declared supplier value is retained in the snapshot for reconciliation; it is not substituted for BOM cost.
- Rule-set methodology is stored and version-pinned, but this starter calculation does not interpret arbitrary methodology JSON. The cost-share output is an analytical indicator only.
- API startup uses SQLAlchemy `create_all` for a fresh development database. It is not a schema migration system. Do not use it to upgrade a pre-existing production database.
