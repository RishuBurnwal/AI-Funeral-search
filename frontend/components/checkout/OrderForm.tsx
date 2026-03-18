"use client";

import { FormEvent, useMemo, useState } from "react";

import { createOrder } from "@/lib/api";
import {
  isFuneralLocation as isFuneralLocationType,
  toOrderPayload,
  validateDraftOrder,
} from "@/lib/checkoutValidation";
import { LocationType, OrderCreatePayload } from "@/types/order";

const LOCATION_OPTIONS: LocationType[] = [
  "Residence",
  "Business",
  "Funeral Home",
  "Hospital",
  "School",
  "Church",
  "Hotel",
];

type FormState = {
  first_name: string;
  last_name: string;
  city: string;
  state: string;
  zip: string;
  phone: string;
  location_type: LocationType | "";
  delivery_address: string;
  funeral_home_name: string;
};

const INITIAL_STATE: FormState = {
  first_name: "",
  last_name: "",
  city: "",
  state: "",
  zip: "",
  phone: "",
  location_type: "",
  delivery_address: "",
  funeral_home_name: "",
};

export function OrderForm() {
  const [form, setForm] = useState<FormState>(INITIAL_STATE);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const funeralLocationSelected = useMemo(
    () => isFuneralLocationType(form.location_type),
    [form.location_type],
  );

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setSuccess(null);

    const validationError = validateDraftOrder(form);
    if (validationError) {
      setError(validationError);
      return;
    }

    const payload: OrderCreatePayload = toOrderPayload(form);

    try {
      setSubmitting(true);
      const order = await createOrder(payload);
      setSuccess(
        `Order ${order.id} submitted. Current status: ${order.status}. ${
          funeralLocationSelected ? "AI search task has been queued." : ""
        }`,
      );
      setForm(INITIAL_STATE);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Failed to submit order.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form className="panel" onSubmit={handleSubmit}>
      <div className="form-grid">
        <div className="form-field">
          <label htmlFor="first_name">First Name *</label>
          <input
            id="first_name"
            value={form.first_name}
            onChange={(event) => setForm((prev) => ({ ...prev, first_name: event.target.value }))}
            placeholder="Deceased first name"
          />
        </div>

        <div className="form-field">
          <label htmlFor="last_name">Last Name *</label>
          <input
            id="last_name"
            value={form.last_name}
            onChange={(event) => setForm((prev) => ({ ...prev, last_name: event.target.value }))}
            placeholder="Deceased last name"
          />
        </div>

        <div className="form-field">
          <label htmlFor="city">City *</label>
          <input
            id="city"
            value={form.city}
            onChange={(event) => setForm((prev) => ({ ...prev, city: event.target.value }))}
            placeholder="City"
          />
        </div>

        <div className="form-field">
          <label htmlFor="state">State *</label>
          <input
            id="state"
            value={form.state}
            onChange={(event) => setForm((prev) => ({ ...prev, state: event.target.value }))}
            placeholder="State"
          />
        </div>

        <div className="form-field">
          <label htmlFor="zip">ZIP *</label>
          <input
            id="zip"
            value={form.zip}
            onChange={(event) => setForm((prev) => ({ ...prev, zip: event.target.value }))}
            placeholder="ZIP"
          />
        </div>

        <div className="form-field">
          <label htmlFor="phone">Phone *</label>
          <input
            id="phone"
            value={form.phone}
            onChange={(event) => setForm((prev) => ({ ...prev, phone: event.target.value }))}
            placeholder="Phone"
          />
        </div>

        <div className="form-field full">
          <label htmlFor="location_type">Location Type *</label>
          <select
            id="location_type"
            value={form.location_type}
            onChange={(event) =>
              setForm((prev) => ({
                ...prev,
                location_type: event.target.value as LocationType,
              }))
            }
          >
            <option value="">Select location type</option>
            {LOCATION_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>

        <div className="form-field full">
          <label htmlFor="delivery_address">
            Delivery Address {funeralLocationSelected ? "(optional)" : "*"}
          </label>
          <input
            id="delivery_address"
            value={form.delivery_address}
            onChange={(event) =>
              setForm((prev) => ({
                ...prev,
                delivery_address: event.target.value,
              }))
            }
            placeholder={funeralLocationSelected ? "Optional for funeral/church" : "Full address"}
          />
          {funeralLocationSelected && (
            <div className="hint">
              Address validation is disabled for this location type. AI search will discover funeral
              event location details.
            </div>
          )}
        </div>

        <div className="form-field full">
          <label htmlFor="funeral_home_name">Funeral Home Name (optional)</label>
          <input
            id="funeral_home_name"
            value={form.funeral_home_name}
            onChange={(event) =>
              setForm((prev) => ({
                ...prev,
                funeral_home_name: event.target.value,
              }))
            }
            placeholder="Optional hint for AI search"
          />
        </div>
      </div>

      {error && <div className="alert error">{error}</div>}
      {success && <div className="alert success">{success}</div>}

      <div className="actions">
        <button type="submit" className="btn primary" disabled={submitting}>
          {submitting ? "Submitting..." : "Submit Order"}
        </button>
      </div>
    </form>
  );
}
