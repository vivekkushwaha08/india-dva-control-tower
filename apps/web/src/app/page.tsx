const metrics = [
  { label: "Products tracked", value: "—", note: "Connect API to load live data" },
  { label: "Supplier declarations", value: "—", note: "Declarations awaiting validation" },
  { label: "Evidence records", value: "—", note: "Evidence register" },
  { label: "Open review items", value: "—", note: "Auditor and compliance queue" },
];
const work = [
  { name: "Product & BOM revisions", detail: "Maintain controlled product structures and revision history", state: "API scaffold" },
  { name: "Supplier declarations", detail: "Capture declared origin, value, validity and evidence references", state: "API scaffold" },
  { name: "Evidence register", detail: "Track provenance, checksum and review status", state: "Model ready" },
  { name: "DVA rule governance", detail: "Versioned scheme rules with effective dates and approvals", state: "Model ready" },
];
export default function Home() {
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand">DVA CONTROL TOWER<small>INDIA · VALUE CHAIN ASSURANCE</small></div>
      <div className="navlabel">WORKSPACE</div>
      <nav className="nav">
        <a className="active" href="/">Overview</a><a href="/workflow">Operational workflow</a><a href="#products">Products & BOM</a><a href="#suppliers">Suppliers</a><a href="#evidence">Evidence register</a><a href="#rules">DVA rule sets</a><a href="#reviews">Auditor reviews</a>
      </nav>
      <div className="sidefoot">Development workspace · v0.1.0</div>
    </aside>
    <main className="main">
      <header className="top"><div><div className="eyebrow">Compliance workspace / Overview</div><h1 className="h1">Domestic Value Addition</h1><div className="sub">A traceable view of product data, supplier declarations and supporting evidence.</div></div><span className="pill">FOUNDATION RELEASE</span></header>
      <section className="grid">{metrics.map((m)=><article className="card" key={m.label}><div className="metric-label">{m.label}</div><div className="metric">{m.value}</div><div className="metric-note">{m.note}</div></article>)}</section>
      <section className="section"><div className="sectionhead"><div className="sectiontitle">Workspace modules</div><span className="sub">Implementation status</span></div><div className="card"><table className="table"><thead><tr><th>Module</th><th>Purpose</th><th>Status</th></tr></thead><tbody>{work.map((w)=><tr key={w.name}><td><strong>{w.name}</strong></td><td>{w.detail}</td><td><span className="status neutral">{w.state}</span></td></tr>)}</tbody></table></div></section>
      <section className="section twocol">
        <article className="card"><div className="sectiontitle">Calculation integrity</div><p className="sub">The starter engine reports declared domestic cost share only. It keeps imported and unknown-origin amounts separate and never marks a product as scheme-qualified.</p><span className="status good">Qualification: NOT ASSESSED</span></article>
        <article className="card"><div className="sectiontitle">Next implementation priorities</div><p className="sub">OIDC authentication, organisation-level access control, supplier declaration workflows, evidence upload/storage, immutable calculation snapshots and auditor review queue.</p></article>
      </section>
      <p className="footnote">Important: DVA methodology is scheme- and notification-specific. This workspace is a technical foundation, not legal or statutory certification. Rule sets require authoritative source references and domain approval before operational use.</p>
    </main>
  </div>;
}
