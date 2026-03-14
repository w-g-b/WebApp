import pytest
from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_resource_endpoint_with_image():
    response = client.get("/proxy/https://example.com/image.png")
    assert response.status_code in [200, 400, 502]


def test_resource_endpoint_with_css_content_type():
    response = client.get("/proxy/https://example.com/style.css")
    assert response.status_code in [200, 400, 502]


def test_resource_endpoint_preseres_content_type():
    encoded_url = "https://example.com/image.png".replace("://", "%3A%2F%2F")
    response = client.get(f"/proxy/{encoded_url}")

    assert response.status_code in [200, 400, 502]

    if response.status_code == 200:
        assert "content-type" in response.headers


def test_resource_endpoint_with_invalid_url():
    response = client.get("/proxy/http://example.com/image.png")
    assert response.status_code == 400


def test_resource_endpoint_with_local_network():
    response = client.get("/proxy/https://127.0.0.1/image.png")
    assert response.status_code == 400


def test_health_check_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200

    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data
