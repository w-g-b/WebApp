# Research: Image Display and Navigation Support

**Feature**: Image Display and Navigation Support  
**Branch**: 002-image-navigation-support  
**Date**: 2026-03-14  

## Research Summary

This document consolidates technical decisions and research findings for implementing comprehensive image display and navigation support in the Web Page Proxy. All decisions align with the project constitution (version 1.2.0) and leverage existing infrastructure where possible.

## Decision 1: Image Proxying Strategy

**Decision**: Extend existing `/proxy/{encoded_url}` endpoint to handle all image resource types (JPEG, PNG, GIF, SVG, WebP, ICO) with dedicated content-type preservation and error handling.

**Rationale**: 
- Existing `/proxy/{encoded_url}` endpoint already handles resource proxying with validation, error handling, and TLS security
- Extending rather than creating separate endpoints maintains simplicity and reduces code duplication
- Current implementation supports content-type header forwarding, which is critical for proper image rendering
- No additional infrastructure or storage required (stateless approach aligns with constitution)

**Alternatives Considered**:
- **Separate `/image/{encoded_url}` endpoint**: Rejected due to code duplication and maintenance overhead. Single endpoint with content-type detection is sufficient.
- **Image caching service**: Rejected per constitution (caching complexity deferred to future iterations). All content fetched fresh per current design.
- **CDN-based image delivery**: Rejected due to added complexity and external dependencies. Direct proxying is simpler and adequate for small-scale deployment.

**Implementation Notes**:
- Image proxying uses existing HTTP client with connection pooling (10 max connections, 5 max keepalive)
- Content-type preservation handled by forwarding `Content-Type` header from original response
- SVG files served with `image/svg+xml` content-type to ensure browser recognition
- Image size validation enforced through existing 10MB page content limit
- Error handling returns user-friendly placeholder for broken images with HTTP 502 status

---

## Decision 2: Navigation Link Rewriting Approach

**Decision**: Extend existing `UrlRewriter` service to handle anchor tags (`<a>`) in addition to existing resource tags, preserving query parameters and URL fragments while maintaining proxy context.

**Rationale**:
- Existing `UrlRewriter` already handles `<img>`, `<link>`, `<script>`, and `<source>` tags with proven URL rewriting logic
- Adding `<a>` tag support follows established patterns and maintains code consistency
- Current `rewrite_url()` method properly handles URL encoding and base URL resolution
- BeautifulSoup HTML parsing already integrated, no new dependencies required

**Alternatives Considered**:
- **JavaScript-based navigation interception**: Rejected due to reliability issues and requirement for client-side JavaScript. Server-side rewriting is more robust and works with all browsers.
- **Proxy-based URL rewriting only for forms**: Rejected because it would not cover anchor tags and meta refresh tags. Comprehensive tag coverage ensures better proxy experience.
- **No URL rewriting (direct links)**: Rejected because it would break proxy context and send users away from service. Maintaining proxy context is fundamental to proxy functionality.

**Implementation Notes**:
- Anchor tag rewriting preserves query parameters and URL fragments (hashes)
- Same-page anchor links (`#section`) handled without full page reload for smooth scrolling
- Relative URL resolution uses `urljoin()` for proper base URL handling
- External navigation validated against security policies (HTTPS-only, no local network access)
- Navigation links include all resource types: anchor tags, form actions, meta refresh tags

---

## Decision 3: Mobile Compatibility Strategy

**Decision**: Ensure all navigation and image display functionality works seamlessly on mobile browsers through responsive design, touch-friendly interfaces, and optimized resource loading.

**Rationale**:
- Constitution version 1.2.0 explicitly requires mobile browser support (iOS Safari, Chrome Mobile, Samsung Internet, Firefox Mobile)
- Mobile performance targets (<5s page load on 3G networks) require efficient resource handling
- Touch-friendly interactions (minimum 44x44px targets) are mandatory per constitution
- Existing infrastructure (FastAPI, HTML responses) can be extended with mobile considerations

**Alternatives Considered**:
- **Separate mobile endpoint**: Rejected due to code duplication. Single endpoint with responsive design is simpler.
- **Mobile-only optimizations**: Rejected because it would degrade desktop experience. Universal approach provides consistent UX across all platforms.
- **No mobile optimizations**: Rejected per constitution - mobile compatibility is mandatory requirement.

**Implementation Notes**:
- Viewport meta tag included in all HTML responses: `<meta name="viewport" content="width=device-width, initial-scale=1">`
- Navigation links designed with touch-friendly targets (minimum 44x44px tap areas)
- Error pages mobile-optimized with clear, readable fonts and appropriate sizing
- Image loading optimized for mobile networks through proper content-type headers
- Responsive image selection (srcset) supported by proxying all resolution variants
- Avoid hover-only interactions; all functionality works with touch input

---

## Decision 4: Error Handling for Broken Images

**Decision**: Implement graceful degradation for broken or inaccessible images by returning user-friendly placeholder graphics with alt text rather than causing layout shifts or displaying broken image icons.

**Rationale**:
- Broken images should not degrade user experience or cause layout instability
- User-friendly placeholders maintain visual consistency and provide clear feedback
- Alt text ensures accessibility for screen readers and text-only browsers
- Error handling maintains proxy context (users stay within proxy even when images fail)

**Alternatives Considered**:
- **Display browser default broken image icon**: Rejected due to poor user experience and visual inconsistency.
- **Silent failure (hide broken images)**: Rejected because it removes content without explanation.
- **Retry failed images**: Rejected due to potential infinite loops and added complexity. Single attempt per image is sufficient.

**Implementation Notes**:
- Image fetch errors return HTTP 502 status with structured error response
- Placeholder graphic uses base64-encoded SVG to avoid additional network requests
- Alt text preserved from original HTML for accessibility
- Error logging includes image URL, error type, and timestamp for debugging
- Layout stability maintained through fixed placeholder dimensions where possible

---

## Decision 5: URL Encoding Strategy for Navigation

**Decision**: Use direct URL encoding (no additional encoding beyond standard HTTP URL encoding) for navigation links, maintaining URL semantics while preserving proxy endpoint structure.

**Rationale**:
- Standard HTTP URL encoding (`urllib.parse.quote`) is sufficient for most use cases
- Excessive encoding (like double-encoding `://` as `%3A%2F%2F`) creates complexity and potential issues
- Existing implementation uses `/proxy/{encoded_url}` format with minimal encoding
- URL fragments (hashes) and query parameters must be preserved for proper navigation

**Alternatives Considered**:
- **Double-encoding protocol separator (`://` → `%3A%2F%2F`)**: Rejected due to complexity and potential routing issues. Direct encoding is simpler and follows HTTP standards.
- **No URL encoding**: Rejected because it would break paths with special characters. Standard encoding is necessary.
- **Custom encoding scheme**: Rejected due to maintenance overhead and potential security issues. Standard encoding is battle-tested.

**Implementation Notes**:
- URL encoding uses standard `urllib.parse.quote()` for special characters
- Protocol separator (`://`) preserved in encoded URLs for readability
- Query parameters (`?param=value`) preserved in full URL semantics
- URL fragments (`#section`) handled separately to support same-page navigation
- Maximum URL length of 2048 characters enforced (existing validation)

---

## Decision 6: Performance Optimization Techniques

**Decision**: Leverage existing connection pooling, parallel resource loading, and proper timeout handling to meet performance targets without premature optimization.

**Rationale**:
- Existing HTTP client implements connection pooling (10 max connections, 5 max keepalive connections)
- 10-second timeout enforced for all requests (constitution requirement)
- Performance metrics already tracked (page fetch time, resource load time, redirect handling)
- No premature optimization per constitution principle

**Alternatives Considered**:
- **Resource pre-fetching**: Rejected due to added complexity and potential unnecessary network requests. On-demand loading is sufficient.
- **Image compression/transcoding**: Rejected because it would require additional processing and could degrade image quality. Direct proxying is simpler.
- **Parallel loading optimization**: Already implemented through connection pooling. No additional optimization needed.

**Implementation Notes**:
- Connection pooling reduces TCP handshake overhead for multiple resources
- Parallel requests enabled through async httpx client
- 10-second timeout prevents hanging requests (constitution requirement)
- Performance metrics tracked continuously for monitoring and alerting
- Mobile performance optimized through responsive image selection (srcset support)

---

## Dependency Research

### Existing Dependencies (Verified Compatible)

**FastAPI**: Web framework for endpoint handling
- Version in use: Compatible with Python 3.11+
- Used for: Proxy endpoints, health check, error responses
- Mobile compatibility: Supports CORS middleware for cross-origin requests

**httpx**: Async HTTP client with TLS 1.2+ support
- Version in use: TLS 1.2+ enforced per constitution
- Used for: Fetching pages and resources from target hosts
- Connection pooling: 10 max connections, 5 max keepalive connections
- Timeout handling: 10-second timeout enforced

**beautifulsoup4**: HTML parsing for link extraction
- Version in use: Python 3.11+ compatible
- Used for: Parsing HTML to extract image, link, and resource references
- Tag support: Extends existing coverage to anchor tags

**pytest**: Testing framework with asyncio support
- Version in use: Python 3.11+ compatible
- Used for: Unit, contract, and integration tests
- Async support: Essential for testing async proxy operations

### New Dependencies (None Required)

No new dependencies required for this feature. All functionality can be implemented using existing infrastructure.

---

## Technical Constraints & Considerations

### Security Constraints

1. **HTTPS-only requirement**: All navigation targets must be HTTPS URLs (validated by existing Validator service)
2. **No local network access**: Navigation to localhost, 127.0.0.1, and private IP ranges blocked (existing validation)
3. **TLS 1.2+ mandatory**: All external connections use TLS 1.2+ with certificate validation (enforced by httpx)
4. **Input validation**: All URLs validated before processing (existing Validator service)
5. **Timeout enforcement**: 10-second timeout prevents hanging requests (existing configuration)

### Performance Constraints

1. **Page fetch timeout**: 10 seconds maximum (constitution requirement)
2. **Resource loading target**: <2 seconds per resource (constitution standard)
3. **Image loading target**: 95% of images load within 3 seconds of page load (success criteria)
4. **Concurrent connections**: 10 max connections per target (existing configuration)
5. **Memory usage**: <10MB page content limit (existing validation)

### Mobile Constraints

1. **Mobile browser support**: iOS Safari, Chrome Mobile, Samsung Internet, Firefox Mobile (constitution requirement)
2. **Touch-friendly targets**: Minimum 44x44px tap areas (constitution requirement)
3. **Viewport meta tag**: Required for proper mobile rendering (constitution requirement)
4. **Mobile page load**: <5 seconds on 3G networks (constitution performance target)
5. **Responsive images**: Support srcset for mobile-optimized image selection (success criteria)

### Edge Cases Handled

1. **Broken image links**: User-friendly placeholder with alt text (error handling)
2. **Invalid image data**: HTTP 502 response with structured error information
3. **Navigation to 404 pages**: Error page displayed within proxy context
4. **HTTP (non-HTTPS) navigation**: Blocked by security validation
5. **Local network navigation**: Blocked by security validation
6. **Circular navigation**: Handled through redirect limit (10 maximum hops)
7. **Special characters in URLs**: Standard URL encoding applied
8. **Same-page anchor links**: Handled without full page reload for smooth scrolling
9. **Hundreds of concurrent images**: Connection pooling manages parallel requests
10. **Multiple redirect chains**: Followed up to 10 hops (existing configuration)

---

## Integration with Existing Codebase

### Modified Components

1. **src/services/url_rewriter.py**: Extended to handle anchor tags (`<a>`) in addition to existing resource tags
2. **src/main.py**: Enhanced endpoint handling for image proxying and navigation
3. **tests/unit/test_url_rewriter.py**: Added tests for anchor link rewriting
4. **tests/contract/test_proxy_api.py**: Added tests for image proxying
5. **tests/integration/test_user_flows.py**: Added tests for navigation flows

### New Components

1. **src/models/page_context.py**: New model for page navigation state and context
2. **tests/unit/test_image_proxy.py**: New unit tests for image proxy service

### Existing Components Used (Unmodified)

1. **src/services/http_client.py**: Used for fetching images and navigation targets
2. **src/services/validator.py**: Used for validating navigation targets
3. **src/models/proxy_request.py**: Used for URL validation
4. **src/models/error_response.py**: Used for structured error responses

---

## Success Criteria Mapping

### Image Display Success Criteria

| Criteria | Implementation Approach | Verification Method |
|----------|----------------------|---------------------|
| SC-001: 95% of images load within 3s | Connection pooling + parallel requests | Performance testing with typical commercial pages |
| SC-002: 100% cross-domain images work | Content-type preservation + TLS security | Contract tests with external image sources |
| SC-003: Navigate 5 pages in <10s total | Connection pooling + efficient navigation | Integration testing with navigation flows |
| SC-007: 100% SVG files render correctly | `image/svg+xml` content-type header | Contract tests with SVG resources |
| SC-008: 100% data URIs display correctly | Skip proxying for data URIs | Unit tests for data URI detection |

### Navigation Success Criteria

| Criteria | Implementation Approach | Verification Method |
|----------|----------------------|---------------------|
| SC-004: 100% back/forward works | URL preservation in proxy context | Integration testing with browser navigation |
| SC-005: 100% refresh works | Re-fetch current URL content | Contract tests for refresh endpoint |
| SC-006: 100% same-page anchors work | No page reload for fragments | Unit tests for anchor handling |
| SC-009: 90% responsive images work | Proxy all srcset variants | Integration testing with responsive pages |
| SC-010: 100% forms/meta-refresh work | Comprehensive link rewriting | Contract tests for all link types |

---

## Testing Strategy

### Unit Tests

- **URL Rewriter**: Test anchor tag extraction and rewriting, including relative URLs, query parameters, and fragments
- **Image Proxy**: Test content-type preservation for different image formats, SVG handling, data URI detection
- **Validator**: Test navigation target validation (HTTPS-only, no local network)
- **Page Context**: Test navigation state management and history tracking

### Contract Tests

- **Image Proxying**: Test various image formats (JPEG, PNG, GIF, SVG, WebP, ICO) with content-type headers
- **Navigation Links**: Test anchor tag rewriting, query parameter preservation, fragment handling
- **Error Handling**: Test broken image responses, 404 navigation, validation failures
- **Mobile Compatibility**: Test viewport meta tag inclusion, touch-friendly navigation

### Integration Tests

- **User Flows**: Test complete navigation scenarios (click links, back/forward, refresh)
- **Image Loading**: Test pages with multiple image sources (same-domain, cross-domain, data URIs)
- **Mobile Browsing**: Test navigation and image display on mobile viewports
- **Performance**: Verify page load times and resource loading meet constitution standards

---

## Conclusion

All research decisions align with the Web Page Proxy constitution (version 1.2.0) and leverage existing infrastructure to implement image display and navigation support. The approach prioritizes simplicity, maintainability, security, and mobile compatibility while meeting all performance requirements. No new dependencies are required, and the implementation extends proven patterns rather than introducing unnecessary complexity.

**Next Steps**: Proceed to Phase 1 (Design & Contracts) to generate data-model.md, contracts/, and quickstart.md based on these research findings.
