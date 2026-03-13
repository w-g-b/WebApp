# Data Model: Web Page Proxy

**Feature**: Web Page Proxy  
**Date**: March 13, 2026  
**Status**: Complete

## Overview

This data model defines the entities used in the web page proxy system. The proxy is stateless and doesn't require persistent storage, so these entities are in-memory data structures used during request processing.

## Entities

### 1. ProxyRequest

**Purpose**: Represents a user's request to access a remote URL through the proxy.

**Attributes**:
- `url` (string, required): The target URL to fetch. Must be HTTPS, not HTTP. Must be publicly accessible (not 127.0.0.1, localhost, or private IP ranges).
- `timestamp` (datetime, auto-generated): When the request was received.
- `client_ip` (string, auto-generated): The IP address of the requesting client.

**Validation Rules**:
- URL must be valid HTTPS URL (must start with https://)
- URL must not point to localhost or 127.0.0.1
- URL must not contain private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
- URL must not exceed 2048 characters
- URL must be properly formatted (scheme, netloc, path)
- URL scheme must be "https" only (HTTP rejected per constitution)

**Security Constraints**:
- Block all local network resources (127.0.0.1, localhost, private IPs)
- Reject plaintext HTTP URLs (only HTTPS allowed)
- Validate URL format to prevent injection attacks
- Log all requests (timestamp, client_ip, url) for audit purposes

**Relationships**: None (standalone entity)

---

### 2. FetchedPage

**Purpose**: Represents the content retrieved from a remote URL, including HTML, headers, and metadata.

**Attributes**:
- `url` (string, required): The original URL that was fetched.
- `status_code` (int, required): HTTP status code from the response (200, 404, 500, etc.).
- `content_type` (string, optional): Content-Type header from the response (e.g., "text/html", "application/json").
- `content` (bytes, optional): The raw response body. Limited to 10MB maximum.
- `headers` (dict, optional): All HTTP headers from the response (for debugging and proxy behavior).
- `encoding` (string, optional): Character encoding detected from headers (e.g., "utf-8").
- `redirect_chain` (list, optional): List of URLs followed during redirect handling (301, 302, 307, 308).

**Validation Rules**:
- Content size must not exceed 10MB (constitution requirement)
- Status code must be valid HTTP status code (100-599)
- Redirect chain must not exceed 10 redirects (prevent redirect loops)
- Content-Type must be supported (text/html, application/xhtml+xml recommended)
- Encoding must be valid character encoding if present

**Performance Constraints**:
- Content limited to 10MB to prevent memory exhaustion
- Redirect chain limited to 10 redirects to prevent infinite loops
- All fetching operations have 10-second timeout

**Relationships**:
- Created from: ProxyRequest (1:1)
- Contains: ResourceReference (0:many, URLs in content referencing external resources)

---

### 3. ResourceReference

**Purpose**: Represents a reference to an external resource (image, CSS, JS, font, etc.) that needs to be proxied.

**Attributes**:
- `original_url` (string, required): The original URL of the resource as found in the page.
- `rewritten_url` (string, computed): The rewritten URL that routes through the proxy.
- `resource_type` (enum, required): Type of resource (image, stylesheet, script, font, other).
- `base_url` (string, required): The base URL of the page containing this resource (used for relative URL resolution).

**Validation Rules**:
- Original URL must be valid (absolute or relative)
- Rewritten URL must be valid proxy URL format
- Resource type must be one of: image, stylesheet, script, font, other
- Base URL must be the original page URL for context

**Behavior**:
- Resolve relative URLs relative to base_url
- Rewrite absolute URLs to route through proxy
- Preserve query parameters and fragments in rewritten URLs
- Handle data URLs (data:) - don't proxy, keep as-is
- Handle anchor links (#section) - keep as-is (internal navigation)

**Relationships**:
- Part of: FetchedPage (0:many)
- Each reference can be fetched independently through the proxy

---

### 4. ErrorResponse

**Purpose**: Represents information about failed page fetch attempts.

**Attributes**:
- `error_code` (string, required): Technical error code for debugging (e.g., "TIMEOUT_10S", "CERT_INVALID", "HTTP_REJECTED").
- `user_message` (string, required): User-friendly error message (e.g., "Request timed out after 10 seconds").
- `technical_details` (string, optional): Additional technical details for debugging (stack traces, HTTP status codes).
- `target_url` (string, optional): The URL that failed to fetch.
- `timestamp` (datetime, auto-generated): When the error occurred.

**Validation Rules**:
- Error code must be one of predefined error codes
- (see Error Codes section below)
- User message must not contain sensitive information (sanitize before returning to user)
- Technical details must be logged but not returned to users (for security)

**Error Codes**:
- `TIMEOUT_10S`: Request exceeded 10-second timeout
- `CERT_INVALID`: SSL/TLS certificate validation failed
- `CERT_EXPIREDATED`: SSL/TLS certificate has expired
- `CERT_MISMATCH`: Certificate name mismatch
- `HTTP_REJECTED`: HTTP URL rejected (HTTPS-only required for security)
- `LOCAL_NETWORK_BLOCKED`: Local network access blocked (127.0.0.1, localhost, private IPs)
- `MALFORMED_URL`: URL format is invalid
- `PAGE_TOO_LARGE`: Page content exceeds 10MB limit
- `REDIRECT_LOOP`: Redirect chain exceeds 10 hops (potential loop)
- `NETWORK_ERROR`: General network connectivity error
- `DNS_ERROR`: DNS resolution failed
- `TARGET_UNREACHABLE`: Target server is unreachable
- `HTTP_404`: Target URL returned 404 Not Found
- `HTTP_500`: Target server returned 500 Internal Server Error

**Security Constraints**:
- User messages must not leak sensitive information (IPs, stack traces, internal paths)
- Technical details logged server-side only
- All errors logged for audit and monitoring

**Relationships**: None (standalone entity)

---

## Entity Relationships

```
ProxyRequest (1:1) --> Creates --> FetchedPage (1:1)
                                        |
                                        | Contains (0:many)
                                        v
                                 ResourceReference

ProxyRequest (1:1) --> May Fail With --> ErrorResponse (0:1)
FetchedPage (0:many) --> May Fail With --> ErrorResponse (0:1)  (for resources)
ResourceReference (0:1) --> May Fail With --> ErrorResponse (0:1)
```

## Data Flow

### Successful Page Fetch

1. User submits URL → ProxyRequest created
2. ProxyRequest validated (HTTPS-only, no local network)
3. Fetch URL → FetchedPage created (status_code, content, headers)
4. Parse content → Extract ResourceReferences (images, CSS, JS)
5. Rewrite URLs → Update ResourceReferences with rewritten proxy URLs
6. Return FetchedPage with rewritten content to user

### Failed Page Fetch

1. User submits URL → ProxyRequest created
2. ProxyRequest validated → Fails validation or Fetch fails
3. ErrorResponse created (error_code, user_message)
4. Log error with technical details
5. Return ErrorResponse to user (without technical details)

## Performance Considerations

- All entities are in-memory only (no persistent storage)
- FetchedPage.content limited to 10MB to prevent memory exhaustion
- ResourceReferences can be processed in parallel (async concurrent fetching)
- No caching implemented (per clarification decision)
- Async I/O used throughout for non-blocking operations

## Security Considerations

- ProxyRequest validation prevents access to local network
- HTTPS-only enforced at ProxyRequest validation layer
- ErrorResponse.user_message sanitized to prevent information leakage
- All requests logged for audit purposes
- Certificate validation enforced at FetchedPage fetch layer
