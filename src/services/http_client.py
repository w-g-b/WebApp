import httpx
from typing import Optional, Dict, Any, List


class HttpClient:
    def __init__(
        self,
        timeout: float = 10.0,
        max_connections: int = 10,
        max_keepalive_connections: int = 5,
    ):
        limits = httpx.Limits(
            max_connections=max_connections,
            max_keepalive_connections=max_keepalive_connections,
        )
        self.client = httpx.AsyncClient(
            verify=True,
            http2=True,
            timeout=timeout,
            limits=limits,
            follow_redirects=True,
        )

    async def fetch(
        self, url: str, headers: Optional[Dict[str, str]] = None
    ) -> tuple[Optional[Any], Optional[str]]:
        try:
            response = await self.client.get(url, headers=headers)
            return response, None
        except httpx.TimeoutException:
            return None, "TIMEOUT_10S"
        except httpx.ConnectError:
            return None, "NETWORK_ERROR"
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None, "HTTP_404"
            elif e.response.status_code == 500:
                return None, "HTTP_500"
            else:
                return None, f"HTTP_{e.response.status_code}"
        except httpx.HTTPError as e:
            if "certificate" in str(e).lower() or "ssl" in str(e).lower():
                return None, "CERT_INVALID"
            else:
                return None, "NETWORK_ERROR"
        except Exception:
            return None, "NETWORK_ERROR"

    async def close(self):
        await self.client.aclose()
