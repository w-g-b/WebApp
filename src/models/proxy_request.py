from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional
from datetime import datetime


class ProxyRequest(BaseModel):
    url: str
    timestamp: Optional[datetime] = None
    client_ip: Optional[str] = None

    @field_validator("url")
    @classmethod
    def validate_https_only(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("URL_EMPTY")

        from urllib.parse import urlparse
        import ipaddress

        try:
            parsed = urlparse(v)
        except Exception:
            raise ValueError("MALFORMED_URL")

        if not parsed.scheme or parsed.scheme.lower() != "https":
            raise ValueError("HTTP_REJECTED")

        if not parsed.netloc:
            raise ValueError("MALFORMED_URL")

        if parsed.hostname:
            hostname = parsed.hostname.lower()

            if hostname in ["localhost", "127.0.0.1", "::1", "0.0.0.0"]:
                raise ValueError("LOCAL_NETWORK_BLOCKED")

            try:
                ip = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                pass
            else:
                if ip.is_loopback or ip.is_private:
                    raise ValueError("LOCAL_NETWORK_BLOCKED")

        if len(v) > 2048:
            raise ValueError("URL_TOO_LONG")

        return v

    model_config = {"json_schema_extra": {"examples": [{"url": "https://example.com"}]}}
