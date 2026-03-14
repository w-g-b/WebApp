from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from urllib.parse import urlparse


class PageContext(BaseModel):
    current_url: str
    proxied_url: str = ""
    history_stack: List[str] = []
    forward_stack: List[str] = []
    anchor_fragment: Optional[str] = None
    resources: List[str] = []
    timestamp: Optional[datetime] = None

    def navigate_to(self, url: str) -> None:
        self.forward_stack.clear()
        if self.current_url:
            self.history_stack.append(self.current_url)
        self.current_url = url
        self.anchor_fragment = self._extract_fragment(url)
        self.timestamp = datetime.now()

    def navigate_back(self) -> Optional[str]:
        if not self.history_stack:
            return None
        self.forward_stack.append(self.current_url)
        previous_url = self.history_stack.pop()
        self.current_url = previous_url
        self.anchor_fragment = self._extract_fragment(previous_url)
        self.timestamp = datetime.now()
        return previous_url

    def navigate_forward(self) -> Optional[str]:
        if not self.forward_stack:
            return None
        self.history_stack.append(self.current_url)
        next_url = self.forward_stack.pop()
        self.current_url = next_url
        self.anchor_fragment = self._extract_fragment(next_url)
        self.timestamp = datetime.now()
        return next_url

    def validate_url(self, url: str) -> tuple[bool, Optional[str]]:
        if not url or not url.strip():
            return False, "URL_EMPTY"

        if len(url) > 2048:
            return False, "URL_TOO_LONG"

        try:
            parsed = urlparse(url)
        except Exception:
            return False, "MALFORMED_URL"

        if not parsed.scheme or parsed.scheme.lower() != "https":
            return False, "HTTP_REJECTED"

        if not parsed.netloc:
            return False, "MALFORMED_URL"

        if parsed.hostname:
            hostname = parsed.hostname.lower()
            import ipaddress

            if hostname in ["localhost", "127.0.0.1", "::1", "0.0.0.0"]:
                return False, "LOCAL_NETWORK_BLOCKED"

            try:
                ip = ipaddress.ip_address(parsed.hostname)
                if ip.is_loopback or ip.is_private:
                    return False, "LOCAL_NETWORK_BLOCKED"
            except ValueError:
                pass

        return True, None

    def update_anchor_fragment(self, fragment: Optional[str]) -> None:
        self.anchor_fragment = fragment
        if fragment and self.current_url:
            base, _ = self.current_url.split("#", 1)
            self.current_url = f"{base}{fragment}"

    def validate_stack_limits(self) -> bool:
        max_stack_size = 50
        if len(self.history_stack) > max_stack_size:
            self.history_stack = self.history_stack[-max_stack_size:]
        if len(self.forward_stack) > max_stack_size:
            self.forward_stack = self.forward_stack[-max_stack_size:]
        return (
            len(self.history_stack) <= max_stack_size
            and len(self.forward_stack) <= max_stack_size
        )

    def _extract_fragment(self, url: str) -> Optional[str]:
        if "#" in url:
            _, fragment = url.split("#", 1)
            return f"#{fragment}" if fragment else None
        return None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "current_url": "https://example.com/page#section",
                    "proxied_url": "/?url=https://example.com/page#section",
                    "history_stack": ["https://example.com/previous"],
                    "forward_stack": [],
                    "anchor_fragment": "#section",
                    "resources": [],
                    "timestamp": "2026-03-14T10:30:00.000Z",
                }
            ]
        }
    }
