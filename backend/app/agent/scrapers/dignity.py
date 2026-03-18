from app.agent.scrapers.base import BaseScraper
from app.agent.scrapers.search_utils import extract_funeral_details, fetch_page_text, search_domain
from app.db.models import Order


class DignityScraper(BaseScraper):
    source_domain = "dignitymemorial.com"
    source_name = "dignitymemorial.com"

    def search(self, order: Order) -> dict | None:
        query = f"{order.first_name} {order.last_name} {order.city} {order.state} obituary"
        link = search_domain(self.source_domain, query)
        if not link:
            return None

        parsed: dict = {}
        page_text = fetch_page_text(link)
        if page_text:
            parsed = extract_funeral_details(page_text, order.city, order.state)

        notes = "Potential obituary match from dignitymemorial.com."
        if parsed.get("funeral_memorial_service") or parsed.get("address") or parsed.get("date_time"):
            notes = "Dignity Memorial match with extracted detail candidates."

        return {
            "name": f"{order.first_name} {order.last_name}",
            "source_link": link,
            "viewing_visitation": parsed.get("viewing_visitation"),
            "funeral_memorial_service": parsed.get("funeral_memorial_service"),
            "graveside_burial": parsed.get("graveside_burial"),
            "funeral_home_name": order.funeral_home_name or parsed.get("funeral_home_name"),
            "address": parsed.get("address"),
            "city": order.city,
            "state": order.state,
            "date_time": parsed.get("date_time"),
            "notes": notes,
        }
