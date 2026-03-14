# API Contract: Image Proxy Endpoint

**Feature**: Image Display and Navigation Support  
**Contract Type**: REST API Endpoint  
**Endpoint**: `GET /proxy/{encoded_url:path}`  
**Status**: Existing - Enhanced for Image Support  
**Version**: 1.0.0  

## Overview

The image proxy endpoint fetches and serves image resources from remote servers while preserving content-type headers and enforcing security policies. This endpoint extends the existing `/proxy/{encoded_url}` endpoint with enhanced image handling capabilities.

## Request Specification

### HTTP Method

```
GET /proxy/{encoded_url:path}
```

### URL Parameters

| Parameter | Type | Required | Description | Validation |
|-----------|------|----------|-------------|-------------|
| `encoded_url` | string | Yes | URL-encoded target resource URL | Must be URL-encoded, max length 2048 characters |

### Query Parameters

None supported (all parameters included in encoded URL)

### Request Headers

| Header | Required | Description |
|--------|----------|-------------|
| `User-Agent` | No | Client user agent (logged for audit) |
| `Referer` | No | Referring page URL (logged for navigation context) |

### Example Request

```http
GET /proxy/https%3A%2F%2Fexample.com%2Fimage.png HTTP/1.1
Host: localhost:8000
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0
Referer: http://localhost:8000/?url=https://example.com/page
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
| `Content-Type` | `{image_mime_type}` | Original image content-type (e.g., image/png, image/svg+xml) |
| `Content-Length` | `{image_size}` | Size of image data in bytes |
| `X-Proxy-URL` | `{decoded_url}` | Original URL being proxied (for debugging) |
| `X-Response-Time` | `{duration_ms}` | Request processing time in milliseconds |

**Response Body**: Binary image data (exact bytes from original server)

**Example Response**:

```http
HTTP/1.1 200 OK
Content-Type: image/png
Content-Length: 12345
X-Proxy-URL: https://example.com/image.png
X-Response-Time: 523

[Binary PNG image data]
```

### Error Response (400 Bad Request)

Status Code: `400 Bad Request`

**Trigger Conditions**:
- Empty or missing URL parameter
- Invalid URL format
- URL length exceeds 2048 characters
- Non-HTTPS URL (HTTP scheme detected)

**Response Body**: JSON error object

```json
{
  "error_code": "HTTP_REJECTED" | "MALFORMED_URL" | "URL_EMPTY" | "URL_TOO_LONG",
  "user_message": "User-friendly error message",
  "technical_details": "Additional technical information",
  "target_url": "https://example.com/image.png",
  "timestamp": "2026-03-14T10:30:00.000Z"
}
```

**Example Response**:

```json
{
  "error_code": "HTTP_REJECTED",
  "user_message": "HTTP URL rejected (HTTPS-only required for security)",
  "technical_details": "URL scheme must be https, not http",
  "target_url": "http://example.com/image.png",
  "timestamp": "2026-03-14T10:30:00.000Z"
}
```

### Error Response (502 Bad Gateway)

Status Code: `502 Bad Gateway`

**Trigger Conditions**:
- Original server returned HTTP error (404, 500, etc.)
- Network connection failure
- SSL/TLS certificate validation failed
- Request timeout (>10 seconds)
- DNS resolution failure

**Response Body**: JSON error object

```json
{
  "error_code": "HTTP_404" | "HTTP_500" | "TIMEOUT_10S" | "NETWORK_ERROR" | "DNS_ERROR" | "CERT_INVALID" | "CERT_EXPIRED" | "CERT_MISMATCH",
  "user_message": "User-friendly error message",
  "technical_details": "Additional technical information",
  "target_url": "https://example.com/image.png",
  "timestamp": "2026-03-14T10:30:00.000Z"
}
```

**Example Response**:

```json
{
  "error_code": "HTTP_404",
  "user_message": "Target URL returned 404 Not Found",
  "technical_details": "Original server returned 404 for https://example.com/image.png",
  "target_url": "https://example.com/image.png",
  "timestamp": "2026-03-14T10:30:00.000Z"
}
```

### Error Response (403 Forbidden)

Status Code: `403 Forbidden`

**Trigger Conditions**:
- URL points to local network address (localhost, 127.0.0.1, private IP ranges)
- Security policy violation detected

**Response Body**: JSON error object

```json
{
  "error_code": "LOCAL_NETWORK_BLOCKED",
  "user_message": "Local network access blocked (127.0.0.1, localhost, private IPs)",
  "technical_details": "URL hostname resolved to blocked local network address",
  "target_url": "https://127.0.0.1/image.png",
  "timestamp": "2026-03-14T10:30:00.000Z"
}
```

---

## Security Requirements

### HTTPS-Only Enforcement

- **Requirement**: All target URLs must use HTTPS scheme
- **Validation**: URL scheme validated before fetching
- **Error Code**: `HTTP_REJECTED`
- **Status Code**: 400 Bad Request

### Local Network Blocking

- **Requirement**: No access to local network addresses
- **Blocked Addresses**:
  - `localhost`
  - `127.0.0.1`
  - `::1`
  - `0.0.0.0`
  - Private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
- **Validation**: Hostname resolved and checked against blocked ranges
- **Error Code**: `LOCAL_NETWORK_BLOCKED`
- **Status Code**: 403 Forbidden

### TLS 1.2+ Enforcement

- **Requirement**: All external connections must use TLS 1.2 or higher
- **Implementation**: Enforced by httpx client
- **Certificate Validation**: Mandatory for all target hosts
- **Error Codes**: `CERT_INVALID`, `CERT_EXPIRED`, `CERT_MISMATCH`
- **Status Code**: 502 Bad Gateway

### Timeout Enforcement

- **Requirement**: All requests must complete within 10 seconds
- **Validation**: Timeout enforced at HTTP client level
- **Error Code**: `TIMEOUT_10S`
- **Status Code**: 502 Bad Gateway

---

## Performance Requirements

### Response Time Targets

- **Target**: <2 seconds per resource (per constitution)
- **Measurement**: Time from request received to response sent
- **Monitoring**: Response time logged as metric

### Content Size Limits

- **Maximum Image Size**: 10MB (same as page content limit)
- **Validation**: Content-Length checked before serving
- **Error**: Return 502 Bad Gateway if exceeded

### Connection Pooling

- **Maximum Connections**: 10 per target server
- **Keep-Alive Connections**: 5 per target server
- **Purpose**: Reuse TCP connections for multiple resource requests

---

## Content-Type Handling

### Supported Image Formats

| Format | MIME Type | Content-Type Header |
|---------|-----------|---------------------|
| JPEG | `image/jpeg` | Preserved from original |
| PNG | `image/png` | Preserved from original |
| GIF | `image/gif` | Preserved from original |
| SVG | `image/svg+xml` | Preserved from original |
| WebP | `image/webp` | Preserved from original |
| ICO | `image/x-icon` | Preserved from original |

### Content-Type Preservation

- **Requirement**: Preserve original Content-Type header
- **Fallback**: If missing, detect from file extension
- **Default**: `application/octet-stream` if cannot determine

---

## Mobile Compatibility

### Mobile Browser Support

- **Supported Browsers**: iOS Safari, Chrome Mobile, Samsung Internet, Firefox Mobile
- **Viewport Handling**: Viewport meta tag included in HTML responses (not image responses)
- **Touch Events**: No specific handling required (GET requests only)
- **Network Optimization**: Connection pooling benefits mobile networks

### Mobile Performance

- **Target Load Time**: <5 seconds on 3G networks (per constitution)
- **Responsive Images**: Support srcset selection (all resolution variants proxied)
- **Data Usage**: Efficient connection pooling reduces mobile data usage

---

## Error Handling

### Graceful Degradation

- **Broken Images**: Return HTTP 502 with user-friendly error message
- **Invalid Images**: Return HTTP 502 with technical details
- **Malformed Images**: Return HTTP 502 with error code
- **Missing Images**: Return HTTP 404 from original server (proxied)

### Error Logging

- **All Errors Logged**: Yes (structured logging with context)
- **Log Information**:
  - Request URL
  - Error code
  - Client IP
  - Timestamp
  - Stack trace (for debugging)

---

## Testing Requirements

### Contract Tests

1. **Happy Path**:
   - Request valid image URL
   - Verify 200 OK response
   - Verify Content-Type header preserved
   - Verify image data correct

2. **HTTPS Enforcement**:
   - Request HTTP URL
   - Verify 400 Bad Request
   - Verify error_code = HTTP_REJECTED

3. **Local Network Blocking**:
   - Request localhost URL
   - Verify 403 Forbidden
   - Verify error_code = LOCAL_NETWORK_BLOCKED

4. **Timeout Handling**:
   - Mock slow server (>10s timeout)
   - Verify 502 Bad Gateway
   - Verify error_code = TIMEOUT_10S

5. **Content-Type Preservation**:
   - Request image with specific Content-Type
   - Verify Content-Type header preserved
   - Test all supported formats (JPEG, PNG, GIF, SVG, WebP, ICO)

6. **Mobile Compatibility**:
   - Request image from mobile user agent
   - Verify response headers compatible with mobile browsers
   - Verify connection pooling works efficiently

### Integration Tests

1. **Multi-Image Pages**:
   - Request page with multiple images
   - Verify all images load correctly
   - Verify parallel requests work efficiently

2. **Cross-Domain Images**:
   - Request page with cross-domain images
   - Verify all images load correctly
   - Verify no CORS errors

3. **Responsive Images**:
   - Request page with srcset images
   - Verify all resolution variants proxied
   - Verify browser can select appropriate resolution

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
- Consider CDN integration for image delivery

---

## Monitoring & Observability

### Metrics Tracked

- **Request Count**: Total proxy requests to this endpoint
- **Success Rate**: Percentage of successful requests
- **Response Time**: Average and p95 response times
- **Error Rate**: Percentage of failed requests by error code
- **Connection Pool**: Active connections, pool utilization

### Logging

- **Request Logging**: All requests logged with timestamp
- **Error Logging**: All errors logged with stack traces
- **Performance Logging**: Response times logged for monitoring
- **Security Logging**: Security violations logged for audit

---

## Compliance & Governance

### Constitution Compliance

- **Performance First**: ✅ Response time <2s per resource
- **Security & Privacy**: ✅ HTTPS-only, TLS 1.2+, no local network access
- **Simplicity & Maintainability**: ✅ Extends existing endpoint, no new infrastructure
- **Observability**: ✅ Structured logging and metrics
- **Mobile Compatibility**: ✅ Works on all mobile browsers

### Regulatory Compliance

- **No Data Collection**: No user data stored
- **Privacy by Design**: No tracking or profiling
- **GDPR Compliance**: No personal data processed
- **Security Standards**: TLS 1.2+ with certificate validation

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-03-14 | Initial version - Image proxy endpoint with enhanced support |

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
curl -v -o output.png \
  'http://localhost:8000/proxy/https%3A%2F%2Fexample.com%2Fimage.png'
```

### Error Request (HTTP Rejected)

```bash
curl -v \
  'http://localhost:8000/proxy/http%3A%2F%2Fexample.com%2Fimage.png'
```

### Error Request (Local Network Blocked)

```bash
curl -v \
  'http://localhost:8000/proxy/https%3A%2F%2F127.0.0.1%2Fimage.png'
```

---

## Summary

The Image Proxy Endpoint contract defines the interface for proxying image resources through the Web Page Proxy service. The endpoint extends existing functionality with enhanced image handling, security enforcement, and mobile compatibility. All design decisions align with the Web Page Proxy constitution and prioritize simplicity, security, and performance.

**Key Features**:
- ✅ Comprehensive image format support (JPEG, PNG, GIF, SVG, WebP, ICO)
- ✅ Content-type preservation for proper rendering
- ✅ Security enforcement (HTTPS-only, TLS 1.2+, no local network access)
- ✅ Mobile browser compatibility
- ✅ Graceful error handling with user-friendly messages
- ✅ Performance optimization through connection pooling
- ✅ Observability through structured logging and metrics
