# API Contract: Page Navigation Endpoint

**Feature**: Image Display and Navigation Support  
**Contract Type**: REST API Endpoint  
**Endpoint**: `GET /?url={target_url}`  
**Status**: Existing - Enhanced for Navigation Support  
**Version**: 1.0.0  

## Overview

The page navigation endpoint fetches and serves HTML pages from remote servers while rewriting all navigation links to maintain proxy context. This endpoint extends the existing `/` endpoint with enhanced navigation support for anchor tags, browser navigation controls, and URL fragment handling.

## Request Specification

### HTTP Method

```
GET /?url={target_url}
```

### Query Parameters

| Parameter | Type | Required | Description | Validation |
|-----------|------|----------|-------------|-------------|
| `url` | string | Yes | Target URL to navigate to | Must be HTTPS-secured, max length 2048 characters |

### Request Headers

| Header | Required | Description |
|--------|----------|-------------|
| `User-Agent` | No | Client user agent (logged for audit and mobile detection) |
| `Referer` | No | Referring page URL (used for navigation context and back button) |

### Example Request

```http
GET /?url=https://example.com/page#&section HTTP/1.1
Host: localhost:8000
User-Agent: Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15
Referer: http://localhost:8000/?url=https://example.com/previous
```

### Request Body

None (GET request)

---

## Response Specification

### Success Response (200 OK)

Status Code: `200 OK`

**Response Headers**:

| Header | Value | Description |
|--------|-------|-------------|
| `Content-Type` | `text/html; charset=utf-8` | HTML content type |
| `X-Proxy-URL` | `{target_url}` | Original URL being proxied (for debugging) |
| `X-Response-Time` | `{duration_ms}` | Request processing time in milliseconds |

**Response Body**: HTML content with all navigation links and resource URLs rewritten to use proxy

**Example HTML Response**:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Example Page</title>
    <link rel="stylesheet" href="/proxy/https://example.com/style.css">
</head>
<body>
    <h1>Example Page</h1>
    <img src="/proxy/https://example.com/image.png" alt="Example Image">
    <a href="/?url=https://example.com/next-page">Next Page</a>
    <a href="#section">Same Page Section</a>
    <script src="/proxy/https://example.com/script.js"></script>
</body>
</html>
```

### Error Response (200 OK with Error Page)

Status Code: `200 OK`

**Trigger Conditions**:
- Invalid URL format
- Non-HTTPS URL (HTTP scheme detected)
- URL points to local network address
- Target server returns error (404, 500, etc.)
- Network connection failure
- SSL/TLS certificate validation failed
- Request timeout (>10 seconds)
- DNS resolution failure

**Note**: Errors are returned as user-friendly HTML pages to maintain proxy context

**Response Body**: HTML error page with user-friendly message

**Example Error Page**:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Proxy Error</title>
    <link rel="stylesheet" href="/static/error.css">
</head>
<body>
    <div class="error-container">
        <h1>Navigation Error</h1>
        <p>Target URL returned 404 Not Found</p>
        <p>Technical details: Original server returned 404 for https://example.com/missing-page</p>
        <a href="/">Return to Home</a>
    </div>
</body>
</html>
```

---

## URL Rewriting Rules

### Anchor Tag

**Pattern**: `<a href="{url}">`

**Rewritten**: `<a href="/?url={absolute_url}">`

**Rules**:
- Relative URLs resolved using base URL
- Query parameters preserved
- URL fragments preserved
- HTTPS-only enforcement

**Examples**:

| Original HTML | Rewritten HTML |
|---------------|-----------------|
| `<a href="/page2">Next</a>` | `<a href="/?url=https://example.com/page2">Next</a>` |
| `<a href="/page2#section">Section</a>` | `<a href="/?url=https://example.com/page2#section">Section</a>` |
| `<a href="?param=value">Query</a>` | `<a href="/?url=https://example.com/page?param=value">Query</a>` |
| `<a href="#section">Same Page</a>` | `<a href="#section">Same Page</a>` |

### Same-Page Anchor Links

**Pattern**: `<a href="#{fragment}">`

**Rewritten**: `<a href="#{fragment}">` (no change)

**Behavior**: 
- Same-page anchor links are NOT rewritten
- JavaScript scrolling used for smooth navigation
- No full page reload triggered
- Maintains current URL in browser address bar

### External Links

**Pattern**: `<a href="https://other.com/page">`

**Rewritten**: `<a href="/?url=https://other.com/page">`

**Behavior**:
- External links are proxied through the same endpoint
- Maintains proxy context for all navigation
- Security validation applied to all external URLs

### Form Action Attributes

**Pattern**: `<form action="{url}" method="post">`

**Rewritten**: `<form action="/?url={absolute_url}" method="post">`

**Rules**:
- Form submissions proxied through GET endpoint
- POST requests handled separately (not covered by this contract)

### Meta Refresh Tags

**Pattern**: `<meta http-equiv="refresh" content="{delay};url={url}">`

**Rewritten**: `<meta http-equiv="refresh" content="{delay};url=/proxy/{absolute_url}">`

**Behavior**:
- Meta refresh redirects proxied through service
- Delay maintained from original tag

---

## Navigation State Management

### Browser Navigation Controls

#### Back Button

**Implementation**:
- Browser back button uses client-side history
- Previous URL maintained in browser history stack
- No server-side state required (stateless design)

**User Flow**:
1. User navigates to `https://example.com/page2`
2. User clicks browser back button
3. Browser navigates to previous URL in history
4. Previous URL fetched and rendered through proxy
5. Navigation context maintained

#### Forward Button

**Implementation**:
- Browser forward button uses client-side history
- Forward URLs maintained in browser history stack
- No server-side state required (stateless design)

**User Flow**:
1. User navigates back through history
2. User clicks browser forward button
3. Browser navigates to forward URL in history
4. Forward URL fetched and rendered through proxy
5. Navigation context maintained

#### Refresh Action

**Implementation**:
- Browser refresh resends current URL to proxy
- Page content re-fetched from original server
- Updated content displayed to user

**User Flow**:
1. User is viewing `https://example.com/page`
2. User refreshes page (F5 or refresh button)
3. Browser sends GET request to `/proxy/https://example.com/page`
4. Page content re-fetched from original server
5. Updated content rendered through proxy
6. URL in address bar unchanged

---

## Security Requirements

### HTTPS-Only Enforcement

- **Requirement**: All navigation targets must use HTTPS scheme
- **Validation**: URL scheme validated before fetching
- **Error**: User-friendly error page with explanation
- **Logging**: Security violation logged for audit

### Local Network Blocking

- **Requirement**: No navigation to local network addresses
- **Blocked Addresses**:
  - `localhost`
  - `127.0.0.1`
  - `::1`
  - `0.0.0.0`
  - Private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
- **Validation**: Hostname resolved and checked against blocked ranges
- **Error**: User-friendly error page with explanation
- **Logging**: Security violation logged for audit

### TLS 1.2+ Enforcement

- **Requirement**: All external connections must use TLS 1.2 or higher
- **Implementation**: Enforced by httpx client
- **Certificate Validation**: Mandatory for all target hosts
- **Error**: User-friendly error page with SSL/TLS explanation
- **Logging**: Security violation logged for audit

### Timeout Enforcement

- **Requirement**: All page fetches must complete within 10 seconds
- **Validation**: Timeout enforced at HTTP client level
- **Error**: User-friendly error page with timeout explanation
- **Logging**: Timeout event logged for monitoring

**Error**: User-friendly error page with timeout explanation
- **Logging**: Timeout event logged for monitoring

---

## Performance Requirements

### Response Time Targets

- **Target**: <10 seconds per page fetch (per constitution)
- **Measurement**: Time from request received to HTML response sent
- **Monitoring**: Response time logged as metric
- **Mobile Target**: <5 seconds on 3G networks (per constitution)

### Content Size Limits

- **Maximum Page Size**: 10MB
- **Validation**: Content-Length checked before processing
- **Error**: User-friendly error page if page too large

### Connection Pooling

- **Maximum Connections**: 10 per target server
- **Keep-Alive Connections**: 5 per target server
- **Purpose**: Reuse TCP connections for multiple resource requests

### Resource Loading

- **Parallel Requests**: All resources (images, stylesheets, scripts) loaded in parallel
- **Connection Reuse**: Connection pooling reduces overhead for multiple resources
- **Target**: <2 seconds per resource (per constitution)

---

## Mobile Compatibility

### Mobile Browser Support

- **Supported Browsers**: iOS Safari, Chrome Mobile, Samsung Internet, Firefox Mobile
- **Viewport Meta Tag**: Included in all HTML responses
- **Touch Events**: Navigation links optimized for touch interaction
- **Network Optimization**: Connection pooling benefits mobile networks

### Viewport Meta Tag

**Required Meta Tag**:
```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

**Purpose**: Ensures proper mobile rendering and touch scaling

### Touch-Friendly Navigation

- **Minimum Tap Targets**: 44x44px (per constitution)
- **Link Spacing**: Adequate spacing between navigation links
- **Visual Feedback**: Clear tap feedback for navigation links

### Mobile Performance

- **Target Load Time**: <5 seconds on 3G networks
- **Responsive Design**: Viewport meta tag included in all responses
- **Efficient Resource Loading**: Connection pooling reduces mobile data usage

---

## Error Handling

### Graceful Degradation

- **Broken Links**: User-friendly error page with navigation options
- **Invalid URLs**: User-friendly error page with validation explanation
- **Server Errors**: User-friendly error page with technical details
- **Timeout Errors**: User-friendly error page with timeout explanation
- **Network Errors**: User-friendly error page with retry options

### Error Pages

**Error Page Components**:
- Clear, user-friendly error message
- Technical details for debugging (optional)
- Navigation options (return to home, back to previous)
- Mobile-optimized layout

**Example Error Page**:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Proxy Error</title>
    <link rel="stylesheet" href="/static/error.css">
</head>
<body>
    <div class="error-container">
        <h1>Navigation Error</h1>
        <p>Target URL returned 404 Not Found</p>
        <p>Technical details: Original server returned 404 for https://example.com/missing-page</p>
        <div class="navigation-options">
            <a href="/">Return to Home</a>
            <a href="javascript:history.back()">Go Back</a>
        </div>
    </div>
</body>
</html>
```

---

## Testing Requirements

### Contract Tests

1. **Happy Path**:
   - Request valid HTML page URL
   - Verify 200 OK response
   - Verify HTML returned with rewritten links
   - Verify all navigation links use proxy endpoint

2. **HTTPS Enforcement**:
   - Request HTTP URL
   - Verify user-friendly error page returned
   - Verify error message explains HTTPS requirement

3. **Local Network Blocking**:
   - Request localhost URL
   - Verify user-friendly error page returned
   - Verify error message explains local network blocking

4. **Timeout Handling**:
   - Mock slow server (>10s timeout)
   - Verify user-friendly error page returned
   - Verify error message explains timeout

5. **URL Rewriting**:
   - Request page with various link types
   - Verify anchor tags rewritten correctly
   - Verify same-page anchor links not rewritten
   - Verify external links proxied through service

6. **Mobile Compatibility**:
   - Request page from mobile user agent
   - Verify viewport meta tag included
   - Verify navigation links touch-friendly
   - Verify response optimized for mobile

### Integration Tests

1. **Navigation Flow**:
   - Request page with navigation links
   - Click through multiple pages
   - Verify browser back/forward works correctly
   - Verify URL in address bar maintained

2. **Multi-Resource Pages**:
   - Request page with multiple resources
   - Verify all resources load correctly
   - Verify parallel requests work efficiently

3. **Cross-Domain Navigation**:
   - Request page with cross-domain links
   - Navigate to external domain
   - Verify external page proxied correctly
   - Verify no CORS errors

4. **Same-Page Anchors**:
   - Request page with anchor links
   - Click same-page anchor link
   - Verify smooth scrolling without page reload
   - Verify URL in address bar updated with fragment

---

## Rate Limiting

### Current Status

- **Rate Limiting**: Not implemented (small-scale deployment)
- **Concurrent Users**: Up to 10 (per constitution)
- **Connection Limits**: 10 max connections per target

### Future Considerations

- Rate limiting can be added if abuse detected
- Consider rate limiting per IP address
- Consider rate limiting per target domain

---

## Caching

### Current Status

- **Caching**: Not implemented (per constitution)
- **Policy**: All content fetched fresh
- **Rationale**: Simplicity and maintainability prioritized

### Future Considerations

- Caching can be added in future iterations
- Respect Cache-Control headers from original servers
- Consider browser caching optimizations

---

## Monitoring & Observability

### Metrics Tracked

- **Request Count**: Total navigation requests to this endpoint
- **Success Rate**: Percentage of successful page fetches
- **Response Time**: Average and p95 response times
- **Error Rate**: Percentage of failed requests by error type
- **Redirect Handling**: Number of HTTP redirects followed
- **Connection Pool**: Active connections, pool utilization

### Logging

- **Request Logging**: All requests logged with timestamp
- **Navigation Logging**: Navigation context logged (referer, user agent)
- **Error Logging**: All errors logged with stack traces
- **Performance Logging**: Response times logged for monitoring
- **Security Logging**: Security violations logged for audit

---

## Compliance & Governance

### Constitution Compliance

- **Performance First**: ✅ Response time <10s per page
- **Security & Privacy**: ✅ HTTPS-only, TLS 1.2+, no local network access
- **Simplicity & Maintainability**: ✅ Extends existing endpoint, no new infrastructure
- **Observability**: ✅ Structured logging and metrics
- **Mobile Compatibility**: ✅ Viewport meta tag, touch-friendly navigation

### Regulatory Compliance

- **No Data Collection**: No user data stored
- **Privacy by Design**: No tracking or profiling
- **GDPR Compliance**: No personal data processed
- **Security Standards**: TLS 1.2+ with certificate validation

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-03-14 | Initial version - Navigation endpoint with enhanced support |

---

## Contact & Support

- **Feature Branch**: 002-image-navigation-support
- **Documentation**: [spec.md](./spec.md) | [research.md](./research.md) | [data-model.md](./data-model.md)
- **Issues**: Report via project issue tracker
- **Support**: Contact development team for assistance

---

## Appendix: Example curl Commands

### Success Request

```bash
curl -v \
  'http://localhost:8000/?url=https://example.com/page'
```

### Error Request (HTTP Rejected)

```bash
curl -v \
  'http://localhost:8000/?url=http://example.com/page'
```

### Error Request (Local Network Blocked)

```bash
curl -v \
  'http://localhost:8000/?url=https://127.0.0.1/page'
```

### Request with URL Fragment

```bash
curl -v \
  'http://localhost:8000/?url=https://example.com/page#section'
```

---

## Summary

The Page Navigation Endpoint contract defines the interface for navigating to HTML pages through the Web Page Proxy service. The endpoint extends existing functionality with comprehensive navigation support, including anchor tag rewriting, browser navigation controls, and mobile compatibility. All design decisions align with the Web Page Proxy constitution and prioritize simplicity, security, and performance.

**Key Features**:
- ✅ Comprehensive link rewriting (anchor tags, forms, meta refresh)
- ✅ Same-page anchor link support (smooth scrolling)
- ✅ Browser navigation controls (back, forward, refresh)
- ✅ Security enforcement (HTTPS-only, TLS 1.2+, no local network access)
- ✅ Mobile browser compatibility (viewport meta tag, touch-friendly)
- ✅ Graceful error handling with user-friendly pages
- ✅ Performance optimization through connection pooling
- ✅ Observability through structured logging and metrics
