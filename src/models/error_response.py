from pydantic import BaseModel
from typing import Optional


ERROR_CODES: dict[str, str] = {
    "TIMEOUT_10S": "Request timed out after 10 seconds",
    "CERT_INVALID": "SSL/TLS certificate validation failed",
    "CERT_EXPIRED": "SSL/TLS certificate has expired",
    "CERT_MISMATCH": "Certificate name mismatch",
    "HTTP_REJECTED": "HTTP URL rejected (HTTPS-only required for security)",
    "LOCAL_NETWORK_BLOCKED": "Local network access blocked (127.0.0.1, localhost, private IPs)",
    "MALFORMED_URL": "URL format is invalid",
    "PAGE_TOO_LARGE": "Page content exceeds 10MB limit",
    "REDIRECT_LOOP": "Redirect chain exceeds 10 hops (potential loop)",
    "NETWORK_ERROR": "General network connectivity error",
    "DNS_ERROR": "DNS resolution failed",
    "TARGET_UNREACHABLE": "Target server is unreachable",
    "HTTP_404": "Target URL returned 404 Not Found",
    "HTTP_500": "Target server returned 500 Internal Server Error",
}


class ErrorResponse(BaseModel):
    error_code: str
    user_message: str
    technical_details: Optional[str] = None
    target_url: Optional[str] = None
    timestamp: Optional[str] = None

    @classmethod
    def create(
        cls, error_code: str, target_url: Optional[str] = None
    ) -> "ErrorResponse":
        user_message = ERROR_CODES.get(error_code, "An unknown error occurred")
        return cls(
            error_code=error_code, user_message=user_message, target_url=target_url
        )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error_code": "TIMEOUT_10S",
                    "user_message": "Request timed out after 10 seconds",
                    "target_url": "https://example.com",
                }
            ]
        }
    }

    @classmethod
    def create(
        cls, error_code: str, target_url: Optional[str] = None
    ) -> "ErrorResponse":
        user_message = cls.ERROR_CODES.get(error_code, "An unknown error occurred")
        return cls(
            error_code=error_code, user_message=user_message, target_url=target_url
        )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error_code": "TIMEOUT_10S",
                    "user_message": "Request timed out after 10 seconds",
                    "target_url": "https://example.com",
                }
            ]
        }
    }
