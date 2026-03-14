import logging
import time
from fastapi import FastAPI, Request, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import uvicorn
import datetime
import traceback

from src.models.proxy_request import ProxyRequest
from src.models.fetched_page import FetchedPage
from src.models.error_response import ErrorResponse
from src.services.http_client import HttpClient
from src.services.validator import Validator
from src.services.url_rewriter import UrlRewriter


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Web Page Proxy", version="1.0.0")

http_client = HttpClient(
    timeout=10.0, max_connections=10, max_keepalive_connections=5, max_redirects=10
)
validator = Validator()
url_rewriter = UrlRewriter()

metrics = {
    "page_fetch_time": [],
    "resource_load_time": [],
    "redirect_handling": 0,
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
}

CORS_PROXIES = {
    "allow_origins": ["*"],
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
}

app.add_middleware(CORSMiddleware, **CORS_PROXIES)


@app.get("/")
async def proxy_page(request: Request, url: str = Query(None)):
    start_time = time.time()
    client_ip = request.client.host if request.client else "unknown"
    referer = request.headers.get("referer", "")
    user_agent = request.headers.get("user-agent", "")

    metrics["total_requests"] += 1

    if not url:
        logger.info(f"Landing page accessed from {client_ip}")
        return HTMLResponse(content=generate_landing_page())

    try:
        proxy_request = ProxyRequest(url=url, client_ip=client_ip)
        logger.info(f"Navigation: URL access to {proxy_request.url} from {client_ip}")
        logger.info(
            f"Navigation context - Referer: {referer}, User-Agent: {user_agent}"
        )

        is_valid, error_code = validator.validate_url(url)
        if not is_valid:
            error_response = ErrorResponse.create(error_code, url)
            logger.warning(
                f"Navigation failed: Validation failed: {error_code} for {url}"
            )
            logger.error(
                f"Technical details: {error_code} for {url} | Stack trace: {traceback.format_exc()}"
            )
            metrics["failed_requests"] += 1
            return HTMLResponse(content=generate_error_page(error_response))

        response, error_code = await http_client.fetch(url)
        if error_code:
            error_response = ErrorResponse.create(error_code, url)
            logger.error(f"Navigation failed: Fetch failed: {error_code} for {url}")
            logger.error(
                f"Technical details: {error_code} for {url} | Stack trace: {traceback.format_exc()}"
            )
            metrics["failed_requests"] += 1
            return HTMLResponse(content=generate_error_page(error_response))

        content = response.content
        content_type = response.headers.get("content-type", "text/html")

        if "html" in content_type:
            html_content = content.decode("utf-8", errors="ignore")
            references = url_rewriter.extract_references(html_content, url)
            rewritten_html = url_rewriter.rewrite_html(html_content, references, url)

            logger.info(f"Navigation success: Page loaded for {url}")
            metrics["successful_requests"] += 1
            return HTMLResponse(content=rewritten_html, headers={"X-Proxy-URL": url})
        else:
            metrics["successful_requests"] += 1
            return HTMLResponse(content=content)

    except ValueError as e:
        error_response = ErrorResponse.create(str(e), url)
        logger.warning(f"Navigation error: {str(e)} for {url}")
        logger.error(
            f"Technical details: ValueError for {url} | Stack trace: {traceback.format_exc()}"
        )
        metrics["failed_requests"] += 1
        return HTMLResponse(content=generate_error_page(error_response))
    except Exception as e:
        error_response = ErrorResponse.create("NETWORK_ERROR", url)
        logger.error(f"Navigation error: Unexpected error: {str(e)} for {url}")
        logger.error(
            f"Technical details: Exception for {url} | Stack trace: {traceback.format_exc()}"
        )
        metrics["failed_requests"] += 1
        return HTMLResponse(content=generate_error_page(error_response))
    finally:
        elapsed = time.time() - start_time
        metrics["page_fetch_time"].append(elapsed)
        logger.info(f"Navigation request completed in {elapsed:.2f}s for {url}")


@app.get("/proxy/{encoded_url:path}")
async def proxy_resource(encoded_url: str, request: Request):
    start_time = time.time()
    decoded_url = ""

    try:
        decoded_url = encoded_url.replace("%3A%2F%2F", "://")

        is_valid, error_code = validator.validate_url(decoded_url)
        if not is_valid:
            error_response = ErrorResponse.create(error_code, decoded_url)
            logger.warning(
                f"Resource validation failed: {error_code} for {decoded_url}"
            )
            logger.error(
                f"Technical details: Validation failed for {decoded_url} | Stack trace: {traceback.format_exc()}"
            )
            metrics["failed_requests"] += 1
            return JSONResponse(content=error_response.dict(), status_code=400)

        response, error_code = await http_client.fetch(decoded_url)
        if error_code:
            error_response = ErrorResponse.create(error_code, decoded_url)
            logger.error(f"Resource fetch failed: {error_code} for {decoded_url}")
            logger.error(
                f"Technical details: Fetch failed for {decoded_url} | Stack trace: {traceback.format_exc()}"
            )
            metrics["failed_requests"] += 1
            return JSONResponse(content=error_response.dict(), status_code=502)

        content_type = response.headers.get("content-type", "application/octet-stream")
        metrics["successful_requests"] += 1

        return HTMLResponse(
            content=response.content,
            media_type=content_type,
            headers=dict(response.headers),
        )

    except Exception as e:
        error_response = ErrorResponse.create("NETWORK_ERROR", decoded_url)
        logger.error(f"Resource proxy error: {str(e)} for {decoded_url}")
        logger.error(
            f"Technical details: Exception for {decoded_url} | Stack trace: {traceback.format_exc()}"
        )
        metrics["failed_requests"] += 1
        return JSONResponse(content=error_response.dict(), status_code=502)
    finally:
        elapsed = time.time() - start_time
        metrics["resource_load_time"].append(elapsed)
        logger.info(f"Resource request completed in {elapsed:.2f}s for {decoded_url}")


@app.get("/api/v1/health")
async def health_check():
    return JSONResponse(
        content={
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "metrics": {
                "total_requests": metrics["total_requests"],
                "successful_requests": metrics["successful_requests"],
                "failed_requests": metrics["failed_requests"],
                "redirect_handling": metrics["redirect_handling"],
                "avg_page_fetch_time": (
                    sum(metrics["page_fetch_time"]) / len(metrics["page_fetch_time"])
                    if metrics["page_fetch_time"]
                    else 0
                ),
                "avg_resource_load_time": (
                    sum(metrics["resource_load_time"])
                    / len(metrics["resource_load_time"])
                    if metrics["resource_load_time"]
                    else 0
                ),
            },
        }
    )


def generate_landing_page() -> str:
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=0">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="mobile-web-app-capable" content="yes">
        <title>Web Page Proxy</title>
        <style>
            * {
                box-sizing: border-box;
            }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                min-height: 100vh;
            }
            h1 { 
                color: #333; 
                font-size: 24px;
                margin-bottom: 10px;
            }
            p { 
                color: #666; 
                margin-bottom: 20px;
                font-size: 16px;
            }
            .form-group { 
                margin: 20px 0; 
            }
            label { 
                display: block; 
                margin-bottom: 8px; 
                font-weight: bold;
                font-size: 14px;
            }
            input[type="text"] {
                width: 100%;
                padding: 15px;
                font-size: 16px;
                border: 1px solid #ddd;
                border-radius: 8px;
                -webkit-appearance: none;
                -moz-appearance: none;
                appearance: none;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #007bff;
                box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
           
            
            button {
                width: 100%;
                padding: 15px 20px;
                font-size: 16px;
                font-weight: bold;
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                margin-top: 10px;
                -webkit-appearance: none;
                -moz-appearance: none;
                appearance: none;
            }
            button:hover { 
                background-color: #0056b3; 
            }
            button:active {
                background-color: #004085;
                transform: scale(0.98);
            }
            @media (max-width: 600px) {
                body {
                    padding: 15px;
                }
                h1 {
                    font-size: 20px;
                }
                input[type="text"] {
                    font-size: 14px;
                    padding: 12px;
                }
                button {
                    font-size: 14px;
                }
            }
        </style>
    </head>
    <body>
        <h1>Web Page Proxy</h1>
        <p>Enter a URL to proxy (HTTPS only):</p>
        <form method="GET">
            <div class="form-group">
                <label for="url">URL:</label>
                <input type="text" id="url" name="url" placeholder="https://example.com" required autocomplete="off">
            </div>
            <button type="submit">Proxy</button>
        </form>
    </body>
    </html>
    """


def generate_error_page(error: ErrorResponse) -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=0">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="mobile-web-app-capable" content="yes">
        <title>Error - Web Page Proxy</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                color: #333;
            }}
            h1 {{ color: #d9534f; }}
            .error-code {{ font-family: monospace; background: #f8d7da; padding: 2px 6px; border-radius: 3px; }}
            .error-message {{ margin-top: 20px; font-size: 18px; }}
            .navigation-options {{
                margin-top: 30px;
            }}
            .navigation-options a {{
                display: inline-block;
                margin-right: 15px;
                padding: 10px 20px;
                background: #007bff;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                min-width: 44px;
                min-height: 44px;
            }}
            .navigation-options a:hover {{
                background: #0056b3;
            }}
        </style>
    </head>
    <body>
        <h1>Proxy Error</h1>
        <p><span class="error-code">{error.error_code}</span></p>
        <p class="error-message">{error.user_message}</p>
        <div class="navigation-options">
            <a href="/">Return to Home</a>
            <a href="javascript:history.back()">Go Back</a>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
