import { LocationType, OrderCreatePayload } from "@/types/order";

const FUNERAL_LOCATION_TYPES = new Set<LocationType>(["Funeral Home", "Church"]);

type DraftOrder = {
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

export function isFuneralLocation(locationType: LocationType | ""): boolean {
  return Boolean(locationType) && FUNERAL_LOCATION_TYPES.has(locationType as LocationType);
}

export function validateDraftOrder(form: DraftOrder): string | null {
  const required = [
    form.first_name,
    form.last_name,
    form.city,
    form.state,
    form.zip,
    form.phone,
    form.location_type,
  ];

  if (required.some((value) => !String(value).trim())) {
    return "Please fill all required fields.";
  }

  if (!isFuneralLocation(form.location_type) && !form.delivery_address.trim()) {
    return "Delivery address is required unless location type is Funeral Home or Church.";
  }

  return null;
}

export function toOrderPayload(form: DraftOrder): OrderCreatePayload {
  const funeralLocation = isFuneralLocation(form.location_type);

  return {
    first_name: form.first_name.trim(),
    last_name: form.last_name.trim(),
    city: form.city.trim(),
    state: form.state.trim(),
    zip: form.zip.trim(),
    phone: form.phone.trim(),
    location_type: form.location_type as LocationType,
    funeral_home_name: form.funeral_home_name.trim() || null,
    delivery_address: funeralLocation ? form.delivery_address.trim() || null : form.delivery_address.trim(),
  };
}
