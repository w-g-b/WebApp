import logging
import time
from fastapi import FastAPI, Request, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import uvicorn
import datetime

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

http_client = HttpClient()
validator = Validator()
url_rewriter = UrlRewriter()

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

    if not url:
        return HTMLResponse(content=generate_landing_page())

    try:
        proxy_request = ProxyRequest(url=url, client_ip=request.client.host)
        logger.info(
            f"Proxy request: {proxy_request.url} from {proxy_request.client_ip}"
        )

        is_valid, error_code = validator.validate_url(url)
        if not is_valid:
            error_response = ErrorResponse.create(error_code, url)
            logger.warning(f"Validation failed: {error_code} for {url}")
            return HTMLResponse(content=generate_error_page(error_response))

        response, error_code = await http_client.fetch(url)
        if error_code:
            error_response = ErrorResponse.create(error_code, url)
            logger.error(f"Fetch failed: {error_code} for {url}")
            return HTMLResponse(content=generate_error_page(error_response))

        content = response.content
        content_type = response.headers.get("content-type", "text/html")

        if "html" in content_type:
            html_content = content.decode("utf-8", errors="ignore")
            references = url_rewriter.extract_references(html_content, url)
            rewritten_html = url_rewriter.rewrite_html(html_content, references, url)

            return HTMLResponse(content=rewritten_html, headers={"X-Proxy-URL": url})
        else:
            return HTMLResponse(content=content)

    except ValueError as e:
        error_response = ErrorResponse.create(str(e), url)
        logger.warning(f"Value error: {str(e)} for {url}")
        return HTMLResponse(content=generate_error_page(error_response))
    except Exception as e:
        error_response = ErrorResponse.create("NETWORK_ERROR", url)
        logger.error(f"Unexpected error: {str(e)} for {url}")
        return HTMLResponse(content=generate_error_page(error_response))
    finally:
        elapsed = time.time() - start_time
        logger.info(f"Request completed in {elapsed:.2f}s for {url}")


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
            return JSONResponse(content=error_response.dict(), status_code=400)

        response, error_code = await http_client.fetch(decoded_url)
        if error_code:
            error_response = ErrorResponse.create(error_code, decoded_url)
            logger.error(f"Resource fetch failed: {error_code} for {decoded_url}")
            return JSONResponse(content=error_response.dict(), status_code=502)

        content_type = response.headers.get("content-type", "application/octet-stream")

        return HTMLResponse(
            content=response.content,
            media_type=content_type,
            headers=dict(response.headers),
        )

    except Exception as e:
        error_response = ErrorResponse.create("NETWORK_ERROR", decoded_url)
        logger.error(f"Resource proxy error: {str(e)} for {decoded_url}")
        return JSONResponse(content=error_response.dict(), status_code=502)
    finally:
        elapsed = time.time() - start_time
        logger.info(f"Resource request completed in {elapsed:.2f}s for {decoded_url}")


@app.get("/api/v1/health")
async def health_check():
    return JSONResponse(
        content={
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.datetime.utcnow().isoformat(),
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
        </style>
    </head>
    <body>
        <h1>Proxy Error</h1>
        <p><span class="error-code">{error.error_code}</span></p>
        <p class="error-message">{error.user_message}</p>
        <p><a href="/">← Back to Proxy</a></p>
    </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
