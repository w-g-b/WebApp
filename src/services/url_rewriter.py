from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from typing import List, Optional
from src.models.resource_reference import ResourceReference, ResourceType


class UrlRewriter:
    def __init__(self):
        self.resource_patterns = {
            ResourceType.IMAGE: re.compile(
                r"\.(png|jpg|jpeg|gif|webp|svg|ico)$", re.IGNORECASE
            ),
            ResourceType.STYLESHEET: re.compile(r"\.(css)$", re.IGNORECASE),
            ResourceType.SCRIPT: re.compile(r"\.(js|mjs)$", re.IGNORECASE),
            ResourceType.FONT: re.compile(
                r"\.(woff|woff2|ttf|otf|eot)$", re.IGNORECASE
            ),
        }

    def get_resource_type(self, url: str) -> ResourceType:
        if url.startswith("data:"):
            return ResourceType.OTHER

        parsed = urlparse(url)
        path = parsed.path.lower()

        for resource_type, pattern in self.resource_patterns.items():
            if pattern.search(path):
                return resource_type

        return ResourceType.OTHER

    def extract_references(self, html: str, base_url: str) -> List[ResourceReference]:
        soup = BeautifulSoup(html, "html.parser")
        references = []

        for tag in soup.find_all(["img", "link", "script", "source", "a"]):
            url = None
            resource_type = None

            if tag.name == "img":
                url = tag.get("src") or tag.get("data-src")
            elif tag.name == "link":
                href = tag.get("href")
                rel = str(tag.get("rel", "")).lower()
                if "stylesheet" in rel or "icon" in rel:
                    url = href
            elif tag.name == "script":
                url = tag.get("src")
            elif tag.name == "source":
                url = tag.get("src")
            elif tag.name == "a":
                url = tag.get("href")

            if url and not url.startswith("data:") and not url.startswith("#"):
                resource_type = self.get_resource_type(url)
                rewritten_url = self.rewrite_url(url, base_url)

                ref = ResourceReference(
                    original_url=url,
                    rewritten_url=rewritten_url,
                    resource_type=resource_type,
                    base_url=base_url,
                )
                references.append(ref)

        return references

    def rewrite_html(
        self, html: str, references: List[ResourceReference], base_url: str
    ) -> str:
        soup = BeautifulSoup(html, "html.parser")

        for ref in references:
            if ref.is_data_url or ref.is_anchor_link:
                continue

            for tag in soup.find_all(["img", "link", "script", "source"]):
                url = None

                if tag.name == "img":
                    url = tag.get("src") or tag.get("data-src")
                    if url == ref.original_url:
                        if tag.has_attr("src"):
                            tag["src"] = ref.rewritten_url
                        if tag.has_attr("data-src"):
                            tag["data-src"] = ref.rewritten_url
                elif tag.name == "link":
                    href = tag.get("href")
                    if href == ref.original_url:
                        tag["href"] = ref.rewritten_url
                elif tag.name == "script":
                    src = tag.get("src")
                    if src == ref.original_url:
                        tag["src"] = ref.rewritten_url
                elif tag.name == "source":
                    src = tag.get("src")
                    if src == ref.original_url:
                        tag["src"] = ref.rewritten_url

        return str(soup)

    def rewrite_url(self, url: str, base_url: str) -> str:
        if url.startswith("data:"):
            return url

        if "#" in url:
            base, fragment = url.split("#", 1)
            rewritten = self._rewrite_base_url(base, base_url)
            return f"{rewritten}#{fragment}" if fragment else rewritten

        return self._rewrite_base_url(url, base_url)

    def _rewrite_base_url(self, url: str, base_url: str) -> str:
        if url.startswith("data:"):
            return url

        absolute_url = urljoin(base_url, url)
        return f"/proxy/{absolute_url}"
