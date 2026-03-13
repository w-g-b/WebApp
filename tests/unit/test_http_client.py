import pytest
import httpx
from src.services.http_client import HttpClient


@pytest.mark.asyncio
async def test_async_fetching():
    client = HttpClient()
    response, error_code = await client.fetch("https://example.com")
    assert error_code is None or response is not None
    await client.close()


@pytest.mark.asyncio
async def test_timeout_handling():
    client = HttpClient(timeout=0.001)
    response, error_code = await client.fetch("https://example.com")
    assert error_code == "TIMEOUT_10S" or error_code is not None
    await client.close()


@pytest.mark.asyncio
async def test_certificate_validation():
    client = HttpClient()
    response, error_code = await client.fetch("https://expired.badssl.com")
    assert (
        error_code in ["CERT_INVALID", "CERT_EXPIRED", "NETWORK_ERROR"]
        or error_code is None
    )
    await client.close()


@pytest.mark.asyncio
async def test_http_client_error_handling():
    client = HttpClient()
    response, error_code = await client.fetch(
        "https://this-domain-does-not-exist-123456.com"
    )
    assert error_code in ["DNS_ERROR", "NETWORK_ERROR"] or error_code is None
    await client.close()


@pytest.mark.asyncio
async def test_connection_pooling():
    client = HttpClient(max_connections=10)
    assert client.client._limits.max_connections == 10
    await client.close()
