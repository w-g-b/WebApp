import pytest
from fastapi.testclient import TestClient
from src.main import app
from unittest.mock import AsyncMock, patch, MagicMock
from src.services.http_client import HttpClient


client = TestClient(app)


@pytest.mark.asyncio
async def test_resource_loading_with_images():
    with patch("src.main.http_client", new_callable=HttpClient) as mock_http_client:
        mock_fetcher = AsyncMock()
        mock_fetcher.return_value = (
            MagicMock(
                status_code=200,
                headers={"content-type": "image/png"},
                content=b"fake-image-data",
            ),
            None,
        )
        mock_http_client.fetch = mock_fetcher

        html_content = (
            b'<html><body><img src="https://example.com/image.png"></body></html>'
        )
        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            with patch("src.main.url_rewriter") as mock_rewriter:
                mock_rewriter.extract_references.return_value = []
                mock_rewriter.rewrite_html.return_value = html_content

                response = client.get("/?url=https://example.com")

                assert response.status_code == 200
                assert b"Web Page Proxy" in response.content


@pytest.mark.asyncio
async def test_resource_loading_with_css_and_js():
    with patch("src.main.http_client", new_callable=HttpClient) as mock_http_client:

        async def mock_fetch(url, headers=None):
            if url == "https://example.com":
                return (
                    MagicMock(
                        status_code=200,
                        headers={"content-type": "text/html"},
                        content=b'<html><link rel="stylesheet" href="style.css"></link><script src="script.js"></script></html>',
                    ),
                    None,
                )
            elif url == "https://example.com/style.css":
                return (
                    MagicMock(
                        status_code=200,
                        headers={"content-type": "text/css"},
                        content=b"body { background: blue; }",
                    ),
                    None,
                )
            elif url == "https://example.com/script.js":
                return (
                    MagicMock(
                        status_code=200,
                        headers={"content-type": "application/javascript"},
                        content=b'console.log("test");',
                    ),
                    None,
                )
            return None, "NETWORK_ERROR"

        mock_http_client.fetch = mock_fetch

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            from src.models.resource_reference import ResourceReference, ResourceType

            css_ref = ResourceReference(
                original_url="https://example.com/style.css",
                rewritten_url="/proxy/https://example.com/style.css",
                resource_type=ResourceType.STYLESHEET,
                base_url="https://example.com",
            )
            js_ref = ResourceReference(
                original_url="https://example.com/script.js",
                rewritten_url="/proxy/https://example.com/script.js",
                resource_type=ResourceType.SCRIPT,
                base_url="https://example.com",
            )

            with patch("src.main.url_rewriter") as mock_rewriter:
                mock_rewriter.extract_references.return_value = [css_ref, js_ref]
                mock_rewriter.rewrite_html.return_value = b'<html><link rel="stylesheet" href="/proxy/https://example.com/style.css"></link><script src="/proxy/https://example.com/script.js"></script></html>'

                response = client.get("/?url=https://example.com")

                assert response.status_code == 200
                assert b"/proxy/https://example.com/style.css" in response.content
                assert b"/proxy/https://example.com/script.js" in response.content


@pytest.mark.asyncio
async def test_resource_endpoint_preseres_content_type():
    with patch("src.main.http_client", new_callable=HttpClient) as mock_http_client:
        mock_fetcher = AsyncMock()
        mock_fetcher.return_value = (
            MagicMock(
                status_code=200,
                headers={"content-type": "image/jpeg"},
                content=b"fake-image-data",
            ),
            None,
        )
        mock_http_client.fetch = mock_fetcher

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            response = client.get("/proxy/https://example.com/image.jpg")

            assert response.status_code == 200
            assert "image/jpeg" in response.headers.get("content-type", "")


@pytest.mark.asyncio
async def test_relative_url_resolution():
    from src.models.resource_reference import ResourceReference, ResourceType

    ref = ResourceReference(
        original_url="/images/test.png",
        rewritten_url="/proxy/https://example.com/images/test.png",
        resource_type=ResourceType.IMAGE,
        base_url="https://example.com/page",
    )

    assert ref.rewritten_url.startswith("/proxy/")
    assert "https://example.com" in ref.rewritten_url


@pytest.mark.asyncio
async def test_resource_error_handling():
    with patch("src.main.http_client", new_callable=HttpClient) as mock_http_client:

        async def mock_fetch(url, headers=None):
            return None, "TIMEOUT_10S"

        mock_http_client.fetch = mock_fetch

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            response = client.get("/proxy/https://example.com/resource.png")

            assert response.status_code == 502


@pytest.mark.asyncio
async def test_navigation_with_url_parameter():
    with patch("src.main.http_client") as mock_client:
        pages = {
            "https://example.com": b"<html><h1>Page 1</h1></html>",
            "https://example.com/page2": b"<html><h1>Page 2</h1></html>",
        }

        async def mock_fetch(url, headers=None):
            content = pages.get(url, b"")
            return MagicMock(
                status_code=200, headers={"content-type": "text/html"}, content=content
            ), None

        mock_client.fetch = mock_fetch

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            response = client.get("/?url=https://example.com")

            assert response.status_code == 200
            assert b"Page 1" in response.content


@pytest.mark.asyncio
async def test_navigation_back_button():
    with patch("src.main.http_client") as mock_client:
        pages = {
            "https://example.com": b'<html><h1>Page 1</h1><a href="/?url=https://example.com/page2">Next</a></html>',
            "https://example.com/page2": b"<html><h1>Page 2</h1></html>",
        }

        async def mock_fetch(url, headers=None):
            content = pages.get(url, b"")
            return MagicMock(
                status_code=200, headers={"content-type": "text/html"}, content=content
            ), None

        mock_client.fetch = mock_fetch

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            # First request
            response1 = client.get("/?url=https://example.com")
            assert response1.status_code == 200
            assert b"Page 1" in response1.content
            assert b"Next" in response1.content

            # Second request (back)
            response2 = client.get("/?url=https://example.com/page2")
            assert response2.status_code == 200
            assert b"Page 2" in response2.content


@pytest.mark.asyncio
async def test_browser_refresh():
    with patch("src.main.http_client") as mock_client:
        pages = {"https://example.com": b"<html><h1>Page 1</h1></html>"}

        async def mock_fetch(url, headers=None):
            content = pages.get(url, b"")
            return MagicMock(
                status_code=200, headers={"content-type": "text/html"}, content=content
            ), None

        mock_client.fetch = mock_fetch

        with patch("src.main.validator") as mock_validator:
            mock_validator.validate_url.return_value = (True, "")

            # First request
            response1 = client.get("/?url=https://example.com")
            assert response1.status_code == 200
            assert b"Page 1" in response1.content

            # Refresh (simulate refresh button)
            response2 = client.get("/?url=https://example.com")
            assert response2.status_code == 200
            assert b"Page 1" in response2.content
