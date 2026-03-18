import json
import re

from openai import OpenAI

from app.config import get_settings
from app.db.models import Order


def _extract_json_block(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def openai_web_search(order: Order) -> dict | None:
    settings = get_settings()
    if not settings.openai_api_key:
        return None

    client = OpenAI(api_key=settings.openai_api_key)

    prompt = (
        "Search funeral event details on the public web and return only JSON with these keys: "
        "name, source_link, viewing_visitation, funeral_memorial_service, graveside_burial, "
        "funeral_home_name, address, city, state, date_time, notes. "
        f"Input: name={order.first_name} {order.last_name}; city={order.city}; state={order.state}; "
        f"funeral_home_hint={order.funeral_home_name or 'none'}. "
        "If uncertain, include uncertainty in notes and keep unknown fields null."
    )

    try:
        response = client.responses.create(
            model=settings.openai_model,
            input=prompt,
            tools=[{"type": "web_search_preview"}],
            temperature=0,
        )
    except Exception:
        return None

    text = getattr(response, "output_text", "")
    payload = _extract_json_block(text)
    if not payload:
        return None

    return {
        "name": payload.get("name") or f"{order.first_name} {order.last_name}",
        "source_link": payload.get("source_link"),
        "viewing_visitation": payload.get("viewing_visitation"),
        "funeral_memorial_service": payload.get("funeral_memorial_service"),
        "graveside_burial": payload.get("graveside_burial"),
        "funeral_home_name": payload.get("funeral_home_name") or order.funeral_home_name,
        "address": payload.get("address"),
        "city": payload.get("city") or order.city,
        "state": payload.get("state") or order.state,
        "date_time": payload.get("date_time"),
        "notes": payload.get("notes"),
    }
