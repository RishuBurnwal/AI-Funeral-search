import Link from "next/link";

export default function HomePage() {
  return (
    <main>
      <nav className="top-nav">
        <div className="logo">Funeral AI Workflow</div>
        <div className="nav-links">
          <Link className="nav-pill" href="/checkout">
            Checkout
          </Link>
          <Link className="nav-pill" href="/dashboard">
            Dashboard
          </Link>
        </div>
      </nav>

      <section className="hero">
        <article className="hero-left">
          <h1>Automated funeral detail discovery for flower delivery operations</h1>
          <p>
            When checkout location type is Funeral Home or Church, address validation is relaxed and
            AI search is queued automatically.
          </p>
          <div className="cta-row">
            <Link href="/checkout" className="btn primary">
              Place Funeral Order
            </Link>
            <Link href="/dashboard" className="btn ghost">
              Open Operator Dashboard
            </Link>
          </div>
        </article>

        <article className="hero-right">
          <p style={{ marginTop: 0, marginBottom: "0.4rem", fontWeight: 600 }}>Flow</p>
          <p className="small-text" style={{ margin: 0 }}>
            Checkout -&gt; Queue Task -&gt; 30-min Scheduler -&gt; AI Search Priority -&gt; CRM Update
            -&gt; Operator Notification
          </p>
        </article>
      </section>
    </main>
  );
}
