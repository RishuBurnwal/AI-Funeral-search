import httpx
from bs4 import BeautifulSoup
from urllib.parse import parse_qs, unquote, urlparse
import re


DEFAULT_HEADERS = {"User-Agent": "Mozilla/5.0"}


def _decode_duckduckgo_href(href: str) -> str | None:
    if not href:
        return None

    if href.startswith("/"):
        href = f"https://duckduckgo.com{href}"

    parsed = urlparse(href)
    if "duckduckgo.com" not in parsed.netloc:
        return href

    params = parse_qs(parsed.query)
    uddg = params.get("uddg")
    if uddg:
        return unquote(uddg[0])

    return None


def _pick_first_matching_link(soup: BeautifulSoup, domain: str) -> str | None:
    # DuckDuckGo frequently wraps outbound links in redirect URLs.
    for selector in ["a.result__a", "a[data-testid='result-title-a']", "a"]:
        for link in soup.select(selector):
            href = link.get("href")
            decoded = _decode_duckduckgo_href(href or "")
            if decoded and domain in decoded:
                return decoded
    return None


def _find_line(lines: list[str], keywords: list[str]) -> str | None:
    for line in lines:
        lowered = line.lower()
        if any(keyword in lowered for keyword in keywords):
            return line
    return None


def _extract_date_time(lines: list[str]) -> str | None:
    date_time_pattern = re.compile(
        r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\s+\d{1,2}(,\s*\d{4})?(\s+at\s+\d{1,2}:?\d{0,2}\s*(am|pm))?",
        re.IGNORECASE,
    )
    time_only_pattern = re.compile(r"\b\d{1,2}:\d{2}\s*(am|pm)\b", re.IGNORECASE)

    for line in lines:
        date_match = date_time_pattern.search(line)
        if date_match:
            return date_match.group(0)
        time_match = time_only_pattern.search(line)
        if time_match and any(
            keyword in line.lower()
            for keyword in ["service", "visitation", "viewing", "burial", "graveside"]
        ):
            return line

    return None


def _extract_address(lines: list[str], city: str, state: str) -> str | None:
    city_state = f"{city}, {state}".lower()
    address_pattern = re.compile(
        r"\d{1,6}\s+[\w\s\.]+\s+(st|street|ave|avenue|rd|road|dr|drive|blvd|lane|ln|way|ct|court)\b",
        re.IGNORECASE,
    )

    for line in lines:
        lowered = line.lower()
        if address_pattern.search(line) and (city.lower() in lowered or city_state in lowered):
            return line
    return None


def extract_funeral_details(page_text: str, city: str, state: str) -> dict:
    lines = [line.strip() for line in page_text.splitlines() if line.strip()]
    lines = lines[:700]

    viewing = _find_line(lines, ["viewing", "visitation", "wake"])
    service = _find_line(lines, ["funeral service", "memorial service", "celebration of life", "service"])
    burial = _find_line(lines, ["burial", "graveside", "interment", "cemetery"])
    funeral_home = _find_line(lines, ["funeral home", "chapel", "mortuary", "church"])
    date_time = _extract_date_time(lines)
    address = _extract_address(lines, city, state)

    return {
        "viewing_visitation": viewing,
        "funeral_memorial_service": service,
        "graveside_burial": burial,
        "funeral_home_name": funeral_home,
        "address": address,
        "date_time": date_time,
    }


def fetch_page_text(url: str, timeout_seconds: int = 20) -> str | None:
    try:
        response = httpx.get(
            url,
            timeout=timeout_seconds,
            follow_redirects=True,
            headers=DEFAULT_HEADERS,
        )
        response.raise_for_status()
    except Exception:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text("\n", strip=True)
    return text or None


def search_domain(domain: str, query_text: str, timeout_seconds: int = 20) -> str | None:
    query = f"site:{domain} {query_text}"
    try:
        response = httpx.get(
            "https://duckduckgo.com/html/",
            params={"q": query},
            timeout=timeout_seconds,
            follow_redirects=True,
            headers=DEFAULT_HEADERS,
        )
        response.raise_for_status()
    except Exception:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    return _pick_first_matching_link(soup, domain)
