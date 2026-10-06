from dataclasses import asdict, dataclass
from datetime import date
import re
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

NTC_BASE = "https://www.ntc.gov.lk/"
SOURCE_PAGES = {
    "timetables": urljoin(NTC_BASE, "Bus_info/time_table.php"),
    "route_map": urljoin(NTC_BASE, "Bus_info/route_map.php"),
    "fares": urljoin(NTC_BASE, "Bus_info/bus_fares.php?lang=en"),
    "permit_summary": urljoin(NTC_BASE, "Bus_info/permit_Summary.php"),
}

_RELEVANT_PAGE_PATHS = {
    "/Bus_info/time_table.php",
    "/Bus_info/route_map.php",
    "/Bus_info/bus_fares.php",
    "/Bus_info/permit_Summary.php",
    "/Bus_info/ROUTE WISE PERMITS.pdf",
}
_DATE_RE = re.compile(r"(?:effect(?:ive)?\s+from|from)\s*[-:]?\s*(\d{4}-\d{2}-\d{2})", re.I)


@dataclass(frozen=True)
class SourceLink:
    page: str
    label: str
    url: str
    kind: str
    effective_from: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        return asdict(self)


def _kind(url: str) -> str:
    path = urlparse(url).path.lower()
    if path.endswith(".pdf"):
        if "fare" in path:
            return "fare_pdf"
        if "permit" in path:
            return "permit_pdf"
        return "pdf"
    if "time" in path:
        return "timetable"
    if "fare" in path:
        return "fare"
    if "permit" in path:
        return "permit"
    if "route_map" in path:
        return "route_map"
    return "web"


def _effective_date(anchor) -> str | None:
    """Read an effective date from the anchor's nearest table/list context."""
    context = anchor
    for _ in range(4):
        if context is None:
            break
        text = " ".join(context.stripped_strings)
        match = _DATE_RE.search(text)
        if match:
            try:
                return date.fromisoformat(match.group(1)).isoformat()
            except ValueError:
                pass
        context = context.parent
    return None


def _is_actionable(url: str) -> bool:
    parsed = urlparse(url)
    path = parsed.path
    lower = path.lower()

    if path in _RELEVANT_PAGE_PATHS:
        return True
    if lower.endswith(".pdf") and (
        "/bus_fare/" in lower
        or "route%20wise%20permits" in lower
        or "route wise permits" in lower
    ):
        return True
    return False


def discover_ntc_links(timeout: float = 20.0, *, include_navigation: bool = False) -> list[SourceLink]:
    """Discover public NTC transit resources.

    By default only actionable transit resources are returned. Site-wide navigation
    can be included for diagnostics with ``include_navigation=True``.
    """
    links: list[SourceLink] = []
    headers = {"User-Agent": "sri-lanka-transit-data/0.2 (+public-data research)"}

    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        for page_name, page_url in SOURCE_PAGES.items():
            response = client.get(page_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            for anchor in soup.find_all("a", href=True):
                href = anchor.get("href", "").strip()
                if not href or href.startswith(("#", "javascript:", "mailto:")):
                    continue

                absolute = urljoin(str(response.url), href)
                parsed = urlparse(absolute)
                if parsed.netloc not in {"ntc.gov.lk", "www.ntc.gov.lk", "mail.ntc.gov.lk"}:
                    continue
                if not include_navigation and not _is_actionable(absolute):
                    continue

                label = " ".join(anchor.stripped_strings) or absolute.rsplit("/", 1)[-1]
                links.append(
                    SourceLink(
                        page=page_name,
                        label=label,
                        url=absolute,
                        kind=_kind(absolute),
                        effective_from=_effective_date(anchor),
                    )
                )

    # One URL is enough even when it appears in navigation on multiple source pages.
    unique: dict[str, SourceLink] = {}
    for item in links:
        existing = unique.get(item.url)
        if existing is None or (existing.effective_from is None and item.effective_from is not None):
            unique[item.url] = item
    return sorted(unique.values(), key=lambda item: (item.kind, item.url))


def find_full_route_fare_source(links: list[SourceLink]) -> SourceLink:
    """Pick the official route-wise full-fare PDF from discovered NTC resources."""
    candidates = [
        item
        for item in links
        if item.kind == "fare_pdf"
        and (
            "full bus fare" in item.label.lower()
            or "inter provincial full bus fare" in item.url.lower()
        )
    ]
    if not candidates:
        raise LookupError("NTC full route-wise bus fare PDF was not discovered")

    candidates.sort(key=lambda item: (item.effective_from or "", item.url), reverse=True)
    return candidates[0]
