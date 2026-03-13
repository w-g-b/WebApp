import ipaddress
from urllib.parse import urlparse


class Validator:
    def validate_url(self, url: str) -> tuple[bool, str]:
        parsed = urlparse(url)

        if not parsed.scheme or parsed.scheme.lower() != "https":
            return False, "HTTP_REJECTED"

        if not parsed.netloc:
            return False, "MALFORMED_URL"

        if parsed.hostname:
            try:
                ip = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                pass
            else:
                if ip.is_loopback or ip.is_private:
                    return False, "LOCAL_NETWORK_BLOCKED"

        if len(url) > 2048:
            return False, "MALFORMED_URL"

        return True, ""
