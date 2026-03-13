# API Contract: Proxy Endpoints

**Feature**: Web Page Proxy  
**Date**: March 13, 2026  
**Status**: Complete

## Overview

This contract defines the API endpoints exposed by the web page proxy service. All endpoints follow RESTful conventions and return JSON responses for programmatic access, with HTML responses for browser rendering.

## Base URL

```
http://localhost:8000/api/v1
```

**Note**: The proxy itself will be accessed via root URLs for browser rendering, with API endpoints under `/api/v1` for programmatic control.

## Endpoints

### 1. Proxy Page (HTML Rendering)

**Endpoint**: `GET /` or `GET /?url={target_url}`

**Purpose**: Primary endpoint for proxying web pages. Renders fetched HTML in the browser with all resource URLs rewritten to route through the proxy.

**Request Parameters**:
- `url` (string, query param): The target URL to fetch and render. If not provided in query param, serve a landing page with URL input form.

**Request Example**:
```
GET /?url=https://example.com
```

**Response (Success)**:
- **Content-Type**: `text/html`
- **Status**: 200 OK
- **Body**: HTML content with all resource URLs rewritten to proxy URLs

**Response (Validation Error)**:
- **Content-Type**: `text/html` (with error page)
- **Status**: 400 Bad Request
- **Body**: HTML error page with user-friendly error message

**Response (Fetch Error)**:
- **Content-Type**: `text/html` (with error page)
- **Status**: 502 Bad Gateway / 504 Gateway Timeout (depends on error)
- **Body**: HTML error page with technical error code and user-friendly message

**Behavior**:
- If URL provided: Validate URL (HTTPS-only, no local network), fetch page, rewrite resources, render HTML
- If URL not provided: Render landing page with URL input form
- All resource URLs (images, CSS, JS, fonts) in HTML are rewritten to proxy URLs
- Follow HTTP redirects (301, 302, 307, 308) to final destination
- Enforce 10-second timeout on fetch
- Enforce 10MB maximum page size
- Reject HTTP URLs (HTTPS-only for security)
- Reject local network URLs (127.0.0.1, localhost, private IPs)

---

### 2. Proxy Resource (Asset Fetching)

**Endpoint**: `GET /proxy/{path:encodeURIComponent(target_url)}`

**Purpose**: Fetches and returns individual resources (images, CSS, JS, fonts) from target URLs, routing through the proxy to bypass CORS restrictions and use server's network.

**Request Parameters**:
- `path` (string, path param): The target URL to fetch, URL-encoded. The proxy decodes this URL and fetches the resource.

**Request Example**:
```
GET /proxy/https://example.com/image.png
```

**Response (Success)**:
- **Content-Type**: Preserved from the resource's Content-Type header (e.g., `image/png`, `text/css`, `application/javascript`)
- **Status**: 200 OK
- **Body**: Raw resource content (binary for images, text for CSS/JS)
- **Headers**: Cache-Control and other appropriate headers forwarded from target

**Response (Validation Error)**:
- **Content-Type**: `application/json`
- **Status**: 400 Bad Request
- **Body**: JSON error response
  ```json
  {
    "error_code": "MALFORMED_URL",
    "user_message": "The provided URL is invalid"
  }
  ```

**Response (Fetch Error)**:
- **Content-Type**: `application/json`
- **Status**: 502 Bad Gateway / 504 Gateway Timeout (depends on error)
- **Body**: JSON error response
  ```json
  {
    "error_code": "TIMEOUT_10S",
    "user_message": "Request timed out after 10 seconds"
  }
  ```

**Behavior**:
- Validate URL (HTTPS-only, no local network)
- Fetch resource from target URL using server's network
- Preserve Content-Type and appropriate response headers
- Enforce 10-second timeout
- Enforce 10MB maximum resource size
- Reject HTTP URLs (HTTPS-only for security)
- Reject local network URLs
- No caching implemented (fetch fresh every time)

---

### 3. Health Check

**Endpoint**: `GET /api/v1/health`

**Purpose**: Returns health status of the proxy service for monitoring and load balancer health checks.

**Request Example**:
```
GET /api/v1/health
```

**Response (Success)**:
- **Content-Type**: `application/json`
- **Status**: 200 OK
- **Body**:
  ```json
  {
    "status": "healthy",
    "version": "1.0.0",
    "timestamp": "2026-03-13T12:00:00Z"
  }
  ```

**Behavior**:
- Always returns 200 OK if service is running
- Does not check external connectivity (internal health only)
- Lightweight endpoint for frequent polling

---

## Error Response Format

All error responses (except HTML error pages for `/` endpoint) follow this JSON format:

```json
{
  "error_code": "TIMEOUT_10S",
  "user_message": "Request timed out after 10 seconds",
  "target_url": "https://example.com",
  "timestamp": "2026-03-13T12:00:00Z"
}
```

**Fields**:
- `error_code` (string, required): Technical error code (see data-model.md for full list)
- `user_message` (string, required): User-friendly error message
- `target_url` (string, optional): The URL that failed (sanitized to avoid information leakage)
- `timestamp` (string, required): ISO 8601 timestamp of error

**Security Note**: Technical details (stack traces, internal paths) are logged server-side but NOT returned in error responses to prevent information leakage.

## Request Headers

### Client → Proxy

- `User-Agent`: Optional, forwarded to target server
- `Accept`: Optional, forwarded to target server
- `Accept-Language`: Optional, forwarded to target server
- `Referer`: Optional, proxied to prevent information leakage
- Other headers are forwarded unless they contain sensitive information

### Proxy → Target Server

- `User-Agent`: Set to proxy's user agent or forward client's user agent
- `Accept`: Forward from client
- `Accept-Language`: Forward from client
- `Referer`: Set to original page URL (proxied)
- TLS 1.2+ enforced
- Certificate validation enabled

## Response Headers

### Proxy → Client

- `Content-Type`: Preserved from target or set appropriately
- `Content-Length`: Preserved from target
- `Cache-Control`: Set to no-cache (no caching implemented)
- `X-Proxy-Version`: Proxy version (for debugging)
- Other headers from target server are forwarded (excluding sensitive headers like Set-Cookie)

## Rate Limiting

Not implemented in initial version (per small-scale 10 concurrent user requirement). Can be added in future iterations if needed.

## CORS Considerations

The proxy itself is accessed from browsers, so CORS headers are not needed for the proxy's own endpoints. However, the proxy bypasses CORS restrictions on target servers by fetching content server-side, which is the primary purpose of the proxy.

## Versioning

API version is included in the base URL (`/api/v1/`). Future breaking changes will increment the version (v2, v3, etc.) with backward compatibility maintained for at least one version.
