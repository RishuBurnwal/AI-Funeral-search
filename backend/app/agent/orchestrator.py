from app.agent.fallback.openai_search import openai_web_search
from app.agent.scrapers.dignity import DignityScraper
from app.agent.scrapers.findagrave import FindAGraveScraper
from app.agent.scrapers.legacy import LegacyScraper
from app.db.models import Order


class SearchOrchestrator:
    def __init__(self) -> None:
        self.scrapers = [
            LegacyScraper(),
            DignityScraper(),
            FindAGraveScraper(),
        ]

    def search_funeral_event(self, order: Order) -> dict:
        partial_candidates: list[dict] = []

        for scraper in self.scrapers:
            try:
                result = scraper.search(order)
            except Exception as exc:
                partial_candidates.append(
                    self._partial_result(
                        order,
                        notes=f"{scraper.source_name} lookup failed: {exc}",
                    )
                )
                continue

            if not result:
                continue

            normalized = self._normalize_result(order, result)
            if self._is_actionable(normalized):
                return {"found": True, "data": normalized}
            partial_candidates.append(normalized)

        fallback = openai_web_search(order)
        if fallback:
            normalized = self._normalize_result(order, fallback)
            if self._is_actionable(normalized):
                return {"found": True, "data": normalized}
            partial_candidates.append(normalized)

        if partial_candidates:
            best_effort = partial_candidates[0]
            best_effort["notes"] = (
                (best_effort.get("notes") or "")
                + " Partial or ambiguous match only; manual review required."
            ).strip()
            return {"found": False, "data": best_effort}

        return {"found": False, "data": None}

    def _is_actionable(self, result: dict) -> bool:
        has_schedule = bool(result.get("funeral_memorial_service") or result.get("date_time"))
        has_location = bool(result.get("address") and result.get("city") and result.get("state"))
        return has_schedule or has_location

    def _normalize_result(self, order: Order, data: dict) -> dict:
        return {
            "name": data.get("name") or f"{order.first_name} {order.last_name}",
            "source_link": data.get("source_link"),
            "viewing_visitation": data.get("viewing_visitation"),
            "funeral_memorial_service": data.get("funeral_memorial_service"),
            "graveside_burial": data.get("graveside_burial"),
            "funeral_home_name": data.get("funeral_home_name") or order.funeral_home_name,
            "address": data.get("address"),
            "city": data.get("city") or order.city,
            "state": data.get("state") or order.state,
            "date_time": data.get("date_time"),
            "notes": data.get("notes"),
        }

    def _partial_result(self, order: Order, notes: str) -> dict:
        return {
            "name": f"{order.first_name} {order.last_name}",
            "source_link": None,
            "viewing_visitation": None,
            "funeral_memorial_service": None,
            "graveside_burial": None,
            "funeral_home_name": order.funeral_home_name,
            "address": None,
            "city": order.city,
            "state": order.state,
            "date_time": None,
            "notes": notes,
        }
