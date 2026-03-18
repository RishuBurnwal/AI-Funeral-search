import { Order } from "@/types/order";

import { StatusBadge } from "@/components/dashboard/StatusBadge";

export function OrdersTable({ orders }: { orders: Order[] }) {
  if (!orders.length) {
    return <div className="panel">No orders yet.</div>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Order ID</th>
            <th>Name</th>
            <th>City</th>
            <th>State</th>
            <th>Location Type</th>
            <th>Status</th>
            <th>Updated</th>
          </tr>
        </thead>
        <tbody>
          {orders.map((order) => (
            <tr key={order.id}>
              <td>{order.id}</td>
              <td>
                {order.first_name} {order.last_name}
              </td>
              <td>{order.city}</td>
              <td>{order.state}</td>
              <td>{order.location_type}</td>
              <td>
                <StatusBadge status={order.status} />
              </td>
              <td>{new Date(order.updated_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
