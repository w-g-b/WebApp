from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional
from datetime import datetime
import ipaddress
from urllib.parse import urlparse


class ProxyRequest(BaseModel):
    url: str
    timestamp: Optional[datetime] = None
    client_ip: Optional[str] = None

    @field_validator("url")
    @classmethod
    def validate_https_only(cls, v: str) -> str:
        parsed = urlparse(v)

        if not parsed.scheme or parsed.scheme.lower() != "https":
            raise ValueError("HTTP_REJECTED")

        if not parsed.netloc:
            raise ValueError("MALFORMED_URL")

        if parsed.hostname:
            try:
                ip = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                pass
            else:
                if ip.is_loopback or ip.is_private:
                    raise ValueError("LOCAL_NETWORK_BLOCKED")

        if len(v) > 2048:
            raise ValueError("MALFORMED_URL")

        return v

    model_config = {"json_schema_extra": {"examples": [{"url": "https://example.com"}]}}
