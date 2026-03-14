import ipaddress
from urllib.parse import urlparse


class Validator:
    def validate_url(self, url: str) -> tuple[bool, str]:
        if not url or not url.strip():
            return False, "URL_EMPTY"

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

            if hostname in ["localhost", "127.0.0.1", "::1", "0.0.0.0"]:
                return False, "LOCAL_NETWORK_BLOCKED"

            try:
                ip = ipaddress.ip_address(parsed.hostname)
            except ValueError:
                pass
            else:
                if ip.is_loopback or ip.is_private:
                    return False, "LOCAL_NETWORK_BLOCKED"

        if len(url) > 2048:
            return False, "URL_TOO_LONG"

        return True, ""
