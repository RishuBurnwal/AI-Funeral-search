import { OrderStatus } from "@/types/order";

export function StatusBadge({ status }: { status: OrderStatus }) {
  return <span className={`badge ${status}`}>{status}</span>;
}
