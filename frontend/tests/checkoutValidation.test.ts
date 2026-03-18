import { isFuneralLocation, toOrderPayload, validateDraftOrder } from "@/lib/checkoutValidation";
import { describe, expect, it } from "vitest";

const baseDraft = {
  first_name: "John",
  last_name: "Doe",
  city: "Austin",
  state: "TX",
  zip: "73301",
  phone: "555-0100",
  location_type: "Residence" as const,
  delivery_address: "12 Main St",
  funeral_home_name: "",
};

describe("checkout validation", () => {
  it("marks Church and Funeral Home as funeral locations", () => {
    expect(isFuneralLocation("Church")).toBe(true);
    expect(isFuneralLocation("Funeral Home")).toBe(true);
    expect(isFuneralLocation("Residence")).toBe(false);
  });

  it("requires delivery address for non-funeral locations", () => {
    const error = validateDraftOrder({ ...baseDraft, delivery_address: "" });
    expect(error).toContain("Delivery address is required");
  });

  it("allows empty delivery address for funeral home and church", () => {
    const church = validateDraftOrder({
      ...baseDraft,
      location_type: "Church",
      delivery_address: "",
    });
    const home = validateDraftOrder({
      ...baseDraft,
      location_type: "Funeral Home",
      delivery_address: "",
    });

    expect(church).toBeNull();
    expect(home).toBeNull();
  });

  it("maps funeral location delivery address to null", () => {
    const payload = toOrderPayload({
      ...baseDraft,
      location_type: "Church",
      delivery_address: "",
    });
    expect(payload.delivery_address).toBeNull();
  });

  it("keeps non-funeral delivery address value", () => {
    const payload = toOrderPayload({
      ...baseDraft,
      location_type: "Business",
      delivery_address: "99 Market St",
    });
    expect(payload.delivery_address).toBe("99 Market St");
  });
});
