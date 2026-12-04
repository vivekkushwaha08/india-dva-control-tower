const metrics = [
  { label: "Products tracked", value: "—", note: "Connect product data to populate" },
  { label: "Supplier declarations", value: "—", note: "Live declaration status" },
  { label: "Evidence records", value: "—", note: "Registered supporting records" },
  { label: "Open review items", value: "—", note: "Auditor and compliance queue" },
];
const work = [
  { code: "01", name: "Product & BOM revisions", detail: "Maintain controlled product structures, component assignments and revision history.", state: "Foundation", href: "#products" },
  { code: "02", name: "Supplier declarations", detail: "Collect declared origin, value, validity periods and supporting evidence references.", state: "Foundation", href: "#suppliers" },
  { code: "03", name: "Evidence register", detail: "Track provenance, ownership, checksums and review status for supporting records.", state: "Model ready", href: "#evidence" },
  { code: "04", name: "DVA rule governance", detail: "Manage scheme-specific rule sets, effective dates and approval history.", state: "Model ready", href: "#rules" },
];
const priorities = [
  { title: "Complete product data", detail: "Confirm product revisions and BOM lines before running a DVA calculation.", tag: "PRODUCT DATA" },
  { title: "Collect supplier declarations", detail: "Assign BOM lines to suppliers and monitor declaration validity.", tag: "SUPPLIER INPUT" },
  { title: "Prepare an auditable run", detail: "Link evidence and resolve calculation exceptions before independent review.", tag: "ASSURANCE" },
];
export default function Home() {
  return <div className="app-shell">
    <aside className="sidebar">
      <a className="brand" href="/"><span className="brand-mark">D</span><span>INDIA DVA<small>CONTROL TOWER</small></span></a>
      <div className="workspace-switch"><span className="workspace-dot" /> Manufacturer workspace <span className="chevron">⌄</span></div>
      <div className="nav-caption">WORKSPACE</div>
      <nav className="nav">
        <a className="active" href="/"> <span className="nav-icon">OV</span> Overview</a>
        <a href="/workflow"><span className="nav-icon">FL</span> Operational workflow</a>
        <a href="#products"><span className="nav-icon">PR</span> Products & BOM</a>
        <a href="#suppliers"><span className="nav-icon">SU</span> Suppliers</a>
        <a href="#evidence"><span className="nav-icon">EV</span> Evidence register</a>
        <a href="#rules"><span className="nav-icon">DV</span> DVA rule sets</a>
        <a href="#reviews"><span className="nav-icon">AR</span> Auditor reviews</a>
      </nav>
      <div className="sidebar-bottom"><div className="help-card"><strong>Need help?</strong><span>Review the implementation guide and API reference.</span><a href="http://localhost:8000/docs">Open API docs ↗</a></div><div className="env-label"><span className="live-dot" /> DEVELOPMENT ENVIRONMENT</div></div>
    </aside>
    <main className="main-area">
      <header className="topbar"><div className="breadcrumb">Workspace <span>/</span> Overview</div><div className="topbar-right"><span className="environment">FOUNDATION RELEASE</span><div className="avatar">M</div></div></header>
      <div className="page-content">
        <section className="welcome-row"><div><div className="eyebrow">MANUFACTURER CONSOLE</div><h1>Domestic Value Addition</h1><p>Manage product data, supplier declarations and evidence across your value chain.</p></div><a className="primary-button" href="/workflow">Open operational workflow <span>↗</span></a></section>
        <section className="notice"><span className="notice-mark">i</span><div><strong>Workspace foundation</strong><p>Live metrics will appear when the manufacturer product, supplier and calculation APIs are connected. The figures below intentionally remain unpopulated rather than showing sample operational data.</p></div></section>
        <section className="metric-grid">{metrics.map((m,i)=><article className="metric-card" key={m.label}><div className="metric-top"><span className="metric-symbol">{["P","S","E","R"][i]}</span><span className="metric-period">LIVE DATA</span></div><div className="metric-value">{m.value}</div><div className="metric-label">{m.label}</div><div className="metric-note">{m.note}</div></article>)}</section>
        <section className="content-grid">
          <div className="primary-column">
            <div className="section-heading"><div><div className="eyebrow">YOUR WORKSPACE</div><h2>Operational modules</h2></div><span className="section-meta">4 MODULES</span></div>
            <div className="module-list">{work.map(w=><a className="module-row" href={w.href} key={w.name}><span className="module-code">{w.code}</span><span className="module-copy"><strong>{w.name}</strong><small>{w.detail}</small></span><span className="module-state">{w.state}</span><span className="module-arrow">↗</span></a>)}</div>
            <div className="section-heading lower-heading"><div><div className="eyebrow">ASSURANCE LIFECYCLE</div><h2>Recommended next steps</h2></div></div>
            <div className="priority-grid">{priorities.map((p,i)=><article className="priority-card" key={p.title}><span className="priority-number">0{i+1}</span><span className="priority-tag">{p.tag}</span><strong>{p.title}</strong><p>{p.detail}</p></article>)}</div>
          </div>
          <aside className="right-column">
            <article className="side-card"><div className="side-card-heading"><span className="eyebrow">CALCULATION INTEGRITY</span><span className="integrity-icon">✓</span></div><h3>Evidence before qualification</h3><p>The starter engine reports declared domestic cost share while keeping imported and unknown-origin amounts separate.</p><div className="qualification"><span>Qualification status</span><strong>NOT ASSESSED</strong></div><small className="side-footnote">No scheme qualification is implied by this workspace.</small></article>
            <article className="side-card roadmap"><span className="eyebrow">PLATFORM ROADMAP</span><h3>Production readiness</h3><ul><li><span className="roadmap-dot complete"/> Core DVA calculation foundation</li><li><span className="roadmap-dot complete"/> Supplier and auditor workflows</li><li><span className="roadmap-dot pending"/> OIDC and organisation-level RBAC</li><li><span className="roadmap-dot pending"/> Secure evidence object storage</li><li><span className="roadmap-dot pending"/> Tamper-evident audit anchoring</li></ul></article>
          </aside>
        </section>
        <footer className="page-footer">DVA methodology is scheme- and notification-specific. This workspace is a technical foundation, not legal or statutory certification. Rule sets require authoritative source references and domain approval before operational use.</footer>
      </div>
    </main>
  </div>;
}
