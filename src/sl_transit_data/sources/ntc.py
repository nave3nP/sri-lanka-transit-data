from dataclasses import asdict, dataclass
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


@dataclass(frozen=True)
class SourceLink:
    page: str
    label: str
    url: str
    kind: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def _kind(url: str) -> str:
    path = urlparse(url).path.lower()
    if path.endswith(".pdf"):
        return "pdf"
    if "time" in path:
        return "timetable"
    if "fare" in path:
        return "fare"
    if "permit" in path:
        return "permit"
    return "web"


def discover_ntc_links(timeout: float = 20.0) -> list[SourceLink]:
    """Discover links from official NTC transit pages.

    This function only discovers public resources. It does not fetch or persist
    permit-holder personal data.
    """
    links: list[SourceLink] = []
    headers = {"User-Agent": "sri-lanka-transit-data/0.1 (+public-data research)"}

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
                if urlparse(absolute).netloc not in {"ntc.gov.lk", "www.ntc.gov.lk", "mail.ntc.gov.lk"}:
                    continue

                label = " ".join(anchor.stripped_strings) or absolute.rsplit("/", 1)[-1]
                links.append(
                    SourceLink(
                        page=page_name,
                        label=label,
                        url=absolute,
                        kind=_kind(absolute),
                    )
                )

    unique = {(item.page, item.url): item for item in links}
    return sorted(unique.values(), key=lambda item: (item.page, item.url))
