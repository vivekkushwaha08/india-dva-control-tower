"use client";
import { FormEvent, useState } from "react";

const API = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1").replace(/\/$/, "");
type Payload = Record<string, unknown>;
type SectionProps = { title: string; description: string; path: string; children: React.ReactNode; build?: (data: Record<string, FormDataEntryValue>) => Payload; method?: string };

function WorkflowForm({ title, description, path, children, build, method = "POST" }: SectionProps) {
  const [result, setResult] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true); setResult("");
    const raw = Object.fromEntries(new FormData(event.currentTarget).entries());
    try {
      const body = build ? build(raw) : raw;
      const resolvedPath = path.replace(/:([a-z_]+)/g, (_match, key: string) => encodeURIComponent(String(raw[key] || "")));
      const response = await fetch(API + resolvedPath, { method, headers: { "Content-Type": "application/json" }, body: method === "GET" ? undefined : JSON.stringify(body) });
      const data = await response.json();
      setResult(JSON.stringify(data, null, 2));
    } catch (error) {
      setResult(error instanceof Error ? error.message : "Request failed");
    } finally { setBusy(false); }
  }
  return <section className="wf-card">
    <div className="wf-head"><div><h2>{title}</h2><p>{description}</p></div><span className="wf-method">{method}</span></div>
    <form onSubmit={submit}><div className="wf-fields">{children}</div><button className="button" disabled={busy}>{busy ? "Submitting…" : "Submit"}</button></form>
    {result && <pre className="wf-result">{result}</pre>}
  </section>;
}

function Field({ label, name, type = "text", required = true, defaultValue, placeholder }: {label:string;name:string;type?:string;required?:boolean;defaultValue?:string;placeholder?:string}) {
  return <label className="wf-field"><span>{label}</span><input name={name} type={type} required={required} defaultValue={defaultValue} placeholder={placeholder}/></label>;
}
function SelectField({label,name,options}: {label:string;name:string;options:string[]}) {
  return <label className="wf-field"><span>{label}</span><select name={name} required defaultValue={options[0]}>{options.map(o=><option key={o} value={o}>{o}</option>)}</select></label>;
}
function TextAreaField({label,name,defaultValue}: {label:string;name:string;defaultValue?:string}) {
  return <label className="wf-field wf-wide"><span>{label}</span><textarea name={name} required defaultValue={defaultValue}/></label>;
}
const num = (v: FormDataEntryValue | undefined) => Number(v || 0);
const optionalNum = (v: FormDataEntryValue | undefined) => v ? Number(v) : null;

export default function WorkflowPage() {
  return <main className="wf-page">
    <header className="wf-top"><div><a href="/" className="wf-back">← Control Tower</a><div className="eyebrow">Operational workflow</div><h1>Manage DVA evidence lifecycle</h1><p>Create master data, capture supplier evidence, calculate a traceable result and record auditor review.</p></div><span className="pill">API WORKFLOW</span></header>
    <div className="wf-warning">Development interface only. API authentication and tenant isolation are not yet implemented. Do not enter real confidential supplier or commercial data. Evidence records currently store metadata and a storage key; binary upload is not enabled.</div>
    <div className="wf-grid">
      <WorkflowForm title="1. Create organisation" description="Create the manufacturer workspace." path="/organisations" build={d=>({name:d.name,legal_name:d.legal_name || null,gstin:d.gstin || null})}>
        <Field label="Organisation name" name="name"/><Field label="Legal name" name="legal_name" required={false}/><Field label="GSTIN" name="gstin" required={false}/>
      </WorkflowForm>
      <WorkflowForm title="2. Register product" description="Product category must match the applicable rule-set category." path="/products" build={d=>({organisation_id:num(d.organisation_id),sku:d.sku,name:d.name,category:d.category})}>
        <Field label="Organisation ID" name="organisation_id" type="number"/><Field label="SKU" name="sku"/><Field label="Product name" name="name"/><Field label="Product category" name="category"/>
      </WorkflowForm>
      <WorkflowForm title="3. Register supplier" description="Supplier must belong to the same organisation as the product." path="/suppliers" build={d=>({organisation_id:num(d.organisation_id),name:d.name,country_code:d.country_code,gstin:d.gstin || null})}>
        <Field label="Organisation ID" name="organisation_id" type="number"/><Field label="Supplier name" name="name"/><Field label="Country code" name="country_code" defaultValue="IN"/><Field label="GSTIN" name="gstin" required={false}/>
      </WorkflowForm>
      <WorkflowForm title="4. Create product revision and BOM" description="Adds one BOM line in this starter UI. Use the API to add multiple lines." path="/products/:product_id/revisions" build={d=>({revision:d.revision,bom_items:[{part_number:d.part_number,description:d.description,supplier_id:optionalNum(d.supplier_id),quantity:num(d.quantity),unit_cost:num(d.unit_cost),origin_status:"unknown",cost_component:d.cost_component}]})}>
        <Field label="Product ID" name="product_id" type="number" placeholder="Set path product ID below"/><Field label="Revision" name="revision" defaultValue="A"/><Field label="Part number" name="part_number"/><Field label="Description" name="description"/><Field label="Supplier ID" name="supplier_id" type="number" required={false}/><Field label="Quantity" name="quantity" type="number"/><Field label="Unit cost (INR)" name="unit_cost" type="number"/><SelectField label="Cost component" name="cost_component" options={["material","labour","overhead","service","other"]}/>
      </WorkflowForm>
      <WorkflowForm title="5. Register evidence metadata" description="Provide a storage key and SHA-256 checksum. File upload/storage integration is a later step." path="/evidence" build={d=>({organisation_id:num(d.organisation_id),evidence_type:d.evidence_type,title:d.title,storage_key:d.storage_key,checksum_sha256:d.checksum_sha256 || null})}>
        <Field label="Organisation ID" name="organisation_id" type="number"/><Field label="Evidence type" name="evidence_type" placeholder="supplier_origin_declaration"/><Field label="Evidence title" name="title"/><Field label="Storage key / URI" name="storage_key"/><Field label="SHA-256 checksum" name="checksum_sha256" required={false}/>
      </WorkflowForm>
      <WorkflowForm title="6. Review evidence" description="Evidence must be accepted before it can support a DVA calculation." path="/evidence/:evidence_id/review" build={d=>({reviewer:d.reviewer,decision:d.decision,note:d.note})}>
        <Field label="Evidence ID" name="evidence_id" type="number"/><Field label="Reviewer" name="reviewer"/><SelectField label="Decision" name="decision" options={["accepted","rejected"]}/><TextAreaField label="Review note" name="note"/>
      </WorkflowForm>
      <WorkflowForm title="7. Submit supplier declaration" description="Declaration must match the supplier assigned to the BOM line." path="/declarations" build={d=>({supplier_id:num(d.supplier_id),bom_item_id:num(d.bom_item_id),declaration_ref:d.declaration_ref,declared_origin:d.declared_origin,declared_value:num(d.declared_value),currency:"INR",valid_from:new Date(String(d.valid_from) + "T00:00:00").toISOString(),valid_to:d.valid_to ? new Date(String(d.valid_to) + "T23:59:59.999").toISOString() : null,evidence_id:optionalNum(d.evidence_id),submitted_by:d.submitted_by})}>
        <Field label="Supplier ID" name="supplier_id" type="number"/><Field label="BOM item ID" name="bom_item_id" type="number"/><Field label="Declaration reference" name="declaration_ref"/><SelectField label="Declared origin" name="declared_origin" options={["domestic","imported","unknown"]}/><Field label="Declared value (INR)" name="declared_value" type="number"/><Field label="Valid from" name="valid_from" type="date"/><Field label="Valid to" name="valid_to" type="date" required={false}/><Field label="Evidence ID" name="evidence_id" type="number" required={false}/><Field label="Submitted by" name="submitted_by" defaultValue="supplier-portal"/>
      </WorkflowForm>
      <WorkflowForm title="8. Review supplier declaration" description="Accept, reject or request clarification; only accepted and currently valid declarations feed the calculation." path="/declarations/:declaration_id/review" build={d=>({decision:d.decision,reviewer:d.reviewer,note:d.note})}>
        <Field label="Declaration ID" name="declaration_id" type="number" placeholder="Set path declaration ID below"/><Field label="Reviewer" name="reviewer"/><SelectField label="Decision" name="decision" options={["accepted","needs_clarification","rejected"]}/><TextAreaField label="Review note" name="note"/>
      </WorkflowForm>
      <WorkflowForm title="9. Create scheme rule-set" description="New rule-sets are always created unapproved. Include source citation and reviewed methodology." path="/rule-sets" build={d=>({code:d.code,version:d.version,scheme_name:d.scheme_name,category:d.category,effective_from:new Date(String(d.effective_from) + "T00:00:00").toISOString(),effective_to:d.effective_to ? new Date(String(d.effective_to) + "T23:59:59.999").toISOString() : null,source_reference:d.source_reference,methodology:JSON.parse(String(d.methodology)),approved:false})}>
        <Field label="Rule-set code" name="code"/><Field label="Version" name="version" defaultValue="1.0"/><Field label="Scheme name" name="scheme_name"/><Field label="Product category" name="category"/><Field label="Effective from" name="effective_from" type="date"/><Field label="Effective to" name="effective_to" type="date" required={false}/><Field label="Gazette / source reference" name="source_reference"/><TextAreaField label="Methodology JSON" name="methodology" defaultValue={'{"basis":"documented scheme methodology","notes":"Replace with reviewed eligible cost heads, exclusions, attribution and evidence requirements."}'}/>
      </WorkflowForm>
      <WorkflowForm title="10. Approve rule-set" description="Record the named approver and the basis for approving the methodology." path="/rule-sets/:rule_set_id/approve" build={d=>({approver:d.approver,approval_note:d.approval_note})}>
        <Field label="Rule-set ID" name="rule_set_id" type="number" placeholder="Set path rule-set ID below"/><Field label="Approver" name="approver"/><TextAreaField label="Approval note" name="approval_note"/>
      </WorkflowForm>
      <WorkflowForm title="11. Run DVA calculation" description="Uses the latest accepted, currently valid supplier declaration for each BOM line." path="/calculation-runs" build={d=>({revision_id:num(d.revision_id),rule_set_id:num(d.rule_set_id),performed_by:d.performed_by})}>
        <Field label="Product revision ID" name="revision_id" type="number"/><Field label="Approved rule-set ID" name="rule_set_id" type="number"/><Field label="Performed by" name="performed_by" defaultValue="compliance-analyst"/>
      </WorkflowForm>
      <WorkflowForm title="12. Resolve an exception" description="Resolution is recorded in the audit trail." path="/exceptions/:exception_id/resolve" build={d=>({resolution_note:d.resolution_note,resolved_by:d.resolved_by})}>
        <Field label="Exception ID" name="exception_id" type="number" placeholder="Set path exception ID below"/><Field label="Resolved by" name="resolved_by"/><TextAreaField label="Resolution note" name="resolution_note"/>
      </WorkflowForm>

      <WorkflowForm title="13. Auditor review" description="A calculation run can receive one final auditor decision. Re-review requires a new calculation run." path="/calculation-runs/:run_id/reviews" build={d=>({reviewer:d.reviewer,decision:d.decision,comments:d.comments,findings:JSON.parse(String(d.findings))})}>
        <Field label="Calculation run ID" name="run_id" type="number" placeholder="Set path run ID below"/><Field label="Auditor" name="reviewer"/><SelectField label="Decision" name="decision" options={["approved","conditional","rejected"]}/><TextAreaField label="Comments" name="comments"/><TextAreaField label="Findings JSON" name="findings" defaultValue="{}"/>
      </WorkflowForm>
    </div>
    <p className="wf-foot">All actions call the local API. Use the IDs returned by each step in the next relevant form. API reference: <a href="http://localhost:8000/docs">Swagger / OpenAPI</a>.</p>
  </main>;
}
