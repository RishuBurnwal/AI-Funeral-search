import Link from "next/link";

import { OrderForm } from "@/components/checkout/OrderForm";

export default function CheckoutPage() {
  return (
    <main>
      <nav className="top-nav">
        <div className="logo">Funeral AI Workflow</div>
        <div className="nav-links">
          <Link className="nav-pill active" href="/checkout">
            Checkout
          </Link>
          <Link className="nav-pill" href="/dashboard">
            Dashboard
          </Link>
        </div>
      </nav>

      <section className="page-header">
        <h2>Occasions -&gt; Funeral Service -&gt; Checkout</h2>
        <p>
          For Funeral Home and Church location types, delivery address validation is disabled and AI
          search is queued automatically.
        </p>
      </section>

      <OrderForm />
    </main>
  );
}
