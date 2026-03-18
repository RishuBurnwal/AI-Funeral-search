export type LocationType =
  | "Residence"
  | "Business"
  | "Funeral Home"
  | "Hospital"
  | "School"
  | "Church"
  | "Hotel";

export type OrderStatus = "PENDING" | "QUEUED" | "SEARCHING" | "FOUND" | "NOT_FOUND";

export interface OrderCreatePayload {
  first_name: string;
  last_name: string;
  city: string;
  state: string;
  zip: string;
  phone: string;
  location_type: LocationType;
  funeral_home_name?: string | null;
  delivery_address?: string | null;
}

export interface Order {
  id: string;
  first_name: string;
  last_name: string;
  city: string;
  state: string;
  zip: string;
  phone: string;
  location_type: LocationType;
  funeral_home_name: string | null;
  delivery_address: string | null;
  status: OrderStatus;
  created_at: string;
  updated_at: string;
}

export interface QueueTask {
  id: string;
  order_id: string;
  retry_count: number;
  status: "PENDING" | "PROCESSING" | "DONE" | "FAILED";
  result_json: Record<string, unknown> | null;
  last_error: string | null;
  created_at: string;
  updated_at: string;
  processed_at: string | null;
}

export interface QueueSummary {
  order: Order;
  task: QueueTask;
}

export interface QueueTriggerResponse {
  processed_tasks: number;
  found: number;
  not_found: number;
  deferred_for_retry: number;
}
