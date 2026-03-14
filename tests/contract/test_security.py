import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.services.validator import Validator


client = TestClient(app)
validator = Validator()


def test_https_only_enforcement():
    is_valid, error_code = validator.validate_url("http://example.com")
    assert not is_valid
    assert error_code == "HTTP_REJECTED"


def test_https_accepted():
    is_valid, error_code = validator.validate_url("https://example.com")
    assert is_valid
    assert error_code == ""


def test_local_network_localhost_blocked():
    is_valid, error_code = validator.validate_url("https://localhost")
    assert not is_valid
    assert error_code == "LOCAL_NETWORK_BLOCKED"


def test_local_network_127_blocked():
    is_valid, error_code = validator.validate_url("https://127.0.0.1")
    assert not is_valid
    assert error_code == "LOCAL_NETWORK_BLOCKED"


def test_private_ip_ranges_blocked():
    private_ips = ["https://10.0.0.1", "https://172.16.0.1", "https://192.168.1.1"]

    for url in private_ips:
        is_valid, error_code = validator.validate_url(url)
        assert not is_valid
        assert error_code == "LOCAL_NETWORK_BLOCKED"


def test_public_ip_accepted():
    is_valid, error_code = validator.validate_url("https://8.8.8.8")
    assert is_valid
    assert error_code == ""


def test_malformed_url_rejected():
    malformed_urls = ["not-a-url", "ftp://example.com", "file://local/file", ""]

    for url in malformed_urls:
        is_valid, error_code = validator.validate_url(url)
        assert not is_valid
        assert error_code in ["HTTP_REJECTED", "MALFORMED_URL", "URL_EMPTY"]


def test_url_length_limit():
    long_url = "https://example.com/" + "a" * 2100
    is_valid, error_code = validator.validate_url(long_url)
    assert not is_valid
    assert error_code == "URL_TOO_LONG"
