"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { OrdersTable } from "@/components/dashboard/OrdersTable";
import { getOrders, triggerQueue } from "@/lib/api";
import { Order } from "@/types/order";

export default function DashboardPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [triggerMessage, setTriggerMessage] = useState<string | null>(null);

  const loadOrders = async () => {
    try {
      const fetched = await getOrders();
      setOrders(fetched);
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Failed to load orders");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadOrders();
    const id = setInterval(() => {
      void loadOrders();
    }, 30000);
    return () => clearInterval(id);
  }, []);

  const metrics = useMemo(() => {
    return {
      total: orders.length,
      found: orders.filter((order) => order.status === "FOUND").length,
      searching: orders.filter((order) => order.status === "SEARCHING" || order.status === "QUEUED")
        .length,
      notFound: orders.filter((order) => order.status === "NOT_FOUND").length,
    };
  }, [orders]);

  const handleTrigger = async () => {
    try {
      const summary = await triggerQueue();
      setTriggerMessage(
        `Processed ${summary.processed_tasks} tasks | Found: ${summary.found} | Not Found: ${summary.not_found} | Deferred: ${summary.deferred_for_retry}`,
      );
      await loadOrders();
    } catch (triggerError) {
      setTriggerMessage(
        triggerError instanceof Error ? triggerError.message : "Failed to trigger queue run",
      );
    }
  };

  return (
    <main>
      <nav className="top-nav">
        <div className="logo">Funeral AI Workflow</div>
        <div className="nav-links">
          <Link className="nav-pill" href="/checkout">
            Checkout
          </Link>
          <Link className="nav-pill active" href="/dashboard">
            Dashboard
          </Link>
        </div>
      </nav>

      <section className="page-header">
        <h2>Operator Dashboard</h2>
        <p>Queue tracking, status monitoring, and manual scheduler trigger for testing.</p>
      </section>

      <section className="metrics">
        <article className="metric">
          <h3>Total Orders</h3>
          <p>{metrics.total}</p>
        </article>
        <article className="metric">
          <h3>Found</h3>
          <p>{metrics.found}</p>
        </article>
        <article className="metric">
          <h3>Queued / Searching</h3>
          <p>{metrics.searching}</p>
        </article>
        <article className="metric">
          <h3>Not Found</h3>
          <p>{metrics.notFound}</p>
        </article>
      </section>

      <section className="toolbar">
        <button className="btn primary" onClick={handleTrigger}>
          Trigger Queue Run
        </button>
        <span className="small-text">Scheduler auto-runs every 30 minutes.</span>
      </section>

      {triggerMessage && <div className="alert success">{triggerMessage}</div>}
      {error && <div className="alert error">{error}</div>}

      {loading ? <div className="panel">Loading orders...</div> : <OrdersTable orders={orders} />}
    </main>
  );
}
