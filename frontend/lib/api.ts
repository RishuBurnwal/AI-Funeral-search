import { Order, OrderCreatePayload, QueueSummary, QueueTriggerResponse } from "@/types/order";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with ${response.status}`);
  }

  return (await response.json()) as T;
}

export function createOrder(payload: OrderCreatePayload): Promise<Order> {
  return request<Order>("/api/orders", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getOrders(): Promise<Order[]> {
  return request<Order[]>("/api/orders");
}

export function getQueue(): Promise<QueueSummary[]> {
  return request<QueueSummary[]>("/api/queue");
}

export function triggerQueue(): Promise<QueueTriggerResponse> {
  return request<QueueTriggerResponse>("/api/queue/trigger", {
    method: "POST",
  });
}
