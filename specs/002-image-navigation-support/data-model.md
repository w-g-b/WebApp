# Data Model: Image Display and Navigation Support

**Feature**: Image Display and Navigation Support  
**Branch**: 002-image-navigation-support  
**Date**: 2026-03-14  

## Overview

This document defines the data entities and their relationships for implementing image display and navigation support in Web Page Proxy. The data model extends existing models and introduces new entities to support comprehensive image proxying and navigation state management while maintaining simplicity and alignment with the project constitution.

## Entity Relationship Diagram

```text
┌─────────────────┐       ┌─────────────────────┐       ┌──────────────────┐
│  PageContext     │───1──▶│  ResourceReference  │◀──N──│  NavigationLink  │
│                 │       │  (existing)        │       │                  │
│ - current_url   │       │ - original_url     │       │ - original_url   │
│ - history_stack │       │ - rewritten_url    │       │ - rewritten_url  │
│ - forward_stack │       │ - resource_type    │       │ - link_type      │
│ - anchor_frag   │       │ - base_url         │       │ - query_params    │
│ - resources     │       │ - is_data_url      │       │ - fragment        │
└─────────────────┘       │ - is_anchor_link   │       │ - target          │
                          └─────────────────────┘       │ - validation      │
                                                              │ - redirect_count  │
                                                              └──────────────────┘

ResourceReference.resource_type enum values:
- IMAGE: img tags (JPEG, PNG, GIF, SVG, WebP, ICO)
- STYLESHEET: link rel="stylesheet"
- SCRIPT: script tags
- FONT: link rel="icon", fonts
- OTHER: other resource types

NavigationLink.link_type enum values:
- ANCHOR: <a> tags
- FORM: form action attributes
- META_REFRESH: meta refresh tags
- JAVASCRIPT: window.location calls (if applicable)
```

## Entity Definitions

### PageContext

**Purpose**: Represents the current browsing state and context for navigation support, enabling browser back/forward functionality and maintaining proxy context throughout user sessions.

**File Location**: `src/models/page_context.py` (NEW)

**Attributes**:

| Attribute | Type | Description | Validation | Default |
|-----------|------|-------------|-------------|----------|
| `current_url` | str | Original URL of currently displayed page | Required, HTTPS-only, non-empty | N/A |
| `proxied_url` | str | Proxied URL for current page | Auto-generated from current_url | N/A |
| `history_stack` | List[str] | Stack of previous URLs for back navigation | Max length: 50 items | `[]` |
| `forward_stack` | List[str] | Stack of forward URLs for forward navigation | Max length: 50 items | `[]` |
| `anchor_fragment` | Optional[str] | Current URL fragment (e.g., "#section") | Valid fragment identifier | `None` |
| `resources` | List[ResourceReference] | Collection of resources on current page | Valid ResourceReference objects | `[]` |
| `timestamp` | datetime | Timestamp of last navigation event | Auto-generated | `datetime.now()` |

**Relationships**:
- One-to-many with ResourceReference (each page has multiple resources)
- No persistence to database (in-memory only, stateless proxy design)

**State Transitions**:

```python
# Initial state: Landing page
PageContext(current_url="", history_stack=[], forward_stack=[])

# Navigate to new URL (user clicks link)
forward_stack.clear()  # Clear forward stack on new navigation
history_stack.append(current_url)
current_url = new_url
anchor_fragment = extract_fragment(new_url)

# Back navigation (user clicks back button)
if history_stack:
    forward_stack.append(current_url)
    current_url = history_stack.pop()
    anchor_fragment = extract_fragment(current_url)

# Forward navigation (user clicks forward button)
if forward_stack:
    history_stack.append(current_url)
    current_url = forward_stack.pop()
    anchor_fragment = extract_fragment(current_url)

# Refresh (user refreshes page)
# No state change, re-fetch current_url
```

**Validation Rules**:
- `current_url`: Must be valid HTTPS URL, not empty, max length 2048 characters
- `history_stack`: Maximum 50 items (FIFO behavior)
- `forward_stack`: Maximum 50 items (FIFO behavior)
- `anchor_fragment`: If present, must start with `#` and contain valid identifier characters
- `resources`: Each resource must be valid ResourceReference object

**Example**:

```python
PageContext(
    current_url="https://example.com/page#section",
    proxied_url="/?url=https://example.com/page#section",
    history_stack=["https://example.com/previous"],
    forward_stack=[],
    anchor_fragment="#section",
    resources=[
        ResourceReference(
            original_url="https://example.com/image.png",
            rewritten_url="/proxy/https://example.com/image.png",
            resource_type=ResourceType.IMAGE,
            base_url="https://example.com/page"
        )
    ],
    timestamp=datetime.now()
)
```

---

### ResourceReference (ENHANCED)

**Purpose**: Represents a resource reference (image, stylesheet, script, font, or navigation link) with information about original and rewritten URLs. (Existing model, enhanced with navigation support)

**File Location**: `src/models/resource_reference.py` (MODIFIED)

**Attributes**:

| Attribute | Type | Description | Validation | Default |
|-----------|------|-------------|-------------|----------|
| `original_url` | str | Original resource URL as found in HTML | Required, non-empty | N/A |
| `rewritten_url` | str | Proxied resource URL | Required, non-empty | N/A |
| `resource_type` | ResourceType | Type of resource (enum) | Required enum value | N/A |
| `base_url` | str | Base URL for resolving relative URLs | Required, non-empty | N/A |

**Properties** (computed):

| Property | Type | Description |
|----------|------|-------------|
| `is_data_url` | bool | Returns `True` if original_url starts with "data:" |
| `is_anchor_link` | bool | Returns `True` if "#" in original_url |

**Enhancements for Navigation**:

1. **Extended ResourceType enum** (existing, no changes):
   - `IMAGE`: Images (JPEG, PNG, GIF, SVG, WebP, ICO)
   - `STYLESHEET`: CSS stylesheets (link rel="stylesheet")
   - `SCRIPT`: JavaScript files (script tags)
   - `FONT`: Font files (link rel="icon", woff, woff2, ttf, etc.)
   - `OTHER`: Other resource types

2. **Enhanced URL rewriting** (implementation in url_rewriter.py):
   - Support for anchor tags (`<a>`) in addition to existing resource tags
   - Preserve query parameters and URL fragments
   - Handle same-page anchor links without full page reload

**No changes required to model definition** - enhancements are implemented in UrlRewriter service.

---

### NavigationLink (CONCEPTUAL)

**Purpose**: Represents a rewritten navigation link (anchor tag, form action, meta refresh) for navigation support. This is a conceptual model - actual implementation uses ResourceReference with ResourceType.

**File Location**: Not created as separate model - uses ResourceReference

**Conceptual Attributes**:

| Attribute | Type | Description | Implementation |
|-----------|------|-------------|----------------|
| `original_url` | str | Original link URL | ResourceReference.original_url |
| `rewritten_url` | str | Proxied link URL | ResourceReference.rewritten_url |
| `link_type` | str | Type of link (anchor, form, meta_refresh) | Determined from context |
| `query_params` | dict | Query parameters from URL | Extracted from original_url |
| `fragment` | str | URL fragment (e.g., "#section") | Extracted from original_url |
| `target` | str | Link target (_self, _blank, etc.) | Extracted from HTML |
| `validation` | str | Validation status (valid, invalid, pending) | Determined by Validator |
| `redirect_count` | int | Number of redirects followed | Tracked in http_client |

**Implementation Approach**: Navigation links are handled as ResourceReference objects with ResourceType.OTHER (navigation-specific). Link metadata (target, query_params, fragment) is extracted and used in the rewriting process but not stored as a separate entity.

---

## Validation Rules

### URL Validation

All URLs (current_url, original_url, rewritten_url) must pass the following validation:

1. **Scheme validation**: Must be HTTPS (scheme="https")
2. **Network validation**: No localhost, 127.0.0.1, ::1, 0.0.0.0, or private IP ranges
3. **Length validation**: Maximum 2048 characters
4. **Format validation**: Valid URL format per urllib.parse.urlparse()
5. **Special characters**: Standard URL encoding applied (urllib.parse.quote())

### Resource Type Validation

ResourceReference.resource_type must be a valid enum value:

```python
class ResourceType(str, Enum):
    IMAGE = "image"
    STYLESHEET = "stylesheet"
    SCRIPT = "script"
    FONT = "font"
    OTHER = "other"
```

### Navigation State Validation

PageContext navigation state must maintain consistency:

1. **History/forward stack consistency**: Current URL should not exist in both stacks simultaneously
2. **Maximum stack size**: Both stacks limited to 50 items (FIFO behavior)
3. **Fragment consistency**: anchor_fragment must match fragment in current_url
4. **Resource consistency**: All resources must have base_url matching current_url

---

## Data Flow

### Navigation Flow

```python
# User navigates to new URL (clicks link)
1. User requests: https://example.com/page#section
2. Validator validates URL (HTTPS, no local network, valid format)
3. HttpClient fetches page content
4. UrlRewriter extracts resources (images, stylesheets, scripts, links)
5. UrlRewriter rewrites HTML with proxied URLs
6. PageContext updated:
   - history_stack.append(previous_url)
   - forward_stack.clear()
   - current_url = "https://example.com/page#section"
   - anchor_fragment = "#section"
   - resources = [rewritten resource references]
7. Response returned with rewritten HTML
```

### Back Navigation Flow

```python
# User clicks back button
1. if PageContext.history_stack not empty:
2.   previous_url = PageContext.history_stack.pop()
3.   PageContext.forward_stack.append(PageContext.current_url)
4.   PageContext.current_url = previous_url
5.   Fetch and render previous page (same as navigation flow)
```

### Forward Navigation Flow

```python
# User clicks forward button
1. if PageContext.forward_stack not empty:
2.   next_url = PageContext.forward_stack.pop()
3.   PageContext.history_stack.append(PageContext.current_url)
4.   PageContext.current_url = next_url
5.   Fetch and render next page (same as navigation flow)
```

### Image Proxying Flow

```python
# Browser requests proxied image
1. Browser requests: /proxy/https://example.com/image.png
2. URL decoded: https://example.com/image.png
3. Validator validates URL
4. HttpClient fetches image from original server
5. Response headers forwarded (Content-Type: image/png)
6. Response content returned (image data)
7. Browser displays image with correct content-type
```

---

## Storage & Persistence

### Design Decision: No Persistent Storage

**Rationale**:
- Web Page Proxy is a stateless service per constitution design principles
- Navigation state (PageContext) maintained in-memory per request/session
- No database storage required for current implementation
- Simplicity and maintainability prioritized over persistent state
- Future iterations can add caching/persistence if needed

**Implications**:
- PageContext does not persist across server restarts
- Browser history limited to current session (no cross-session history)
- No user authentication required for navigation features
- Reduced complexity and operational overhead

**Alternatives Considered**:
- **Database storage**: Rejected due to added complexity and infrastructure requirements
- **Session storage**: Rejected for same reasons; in-memory is sufficient
- **Cache-based persistence**: Rejected per constitution (caching deferred to future)

---

## Security Considerations

### URL Security

1. **HTTPS-only enforcement**: All URLs must use HTTPS scheme (validated by Validator)
2. **Local network blocking**: No access to localhost, 127.0.0.1, private IP ranges
3. **Certificate validation**: TLS 1.2+ with mandatory certificate validation
4. **Input sanitization**: All URLs validated and sanitized before processing

### Navigation Security

1. **URL validation on every navigation**: No bypassing of security checks
2. **Redirect limit enforcement**: Maximum 10 hops to prevent redirect loops
3. **Fragment handling security**: URL fragments validated for safe scrolling
4. **Target validation**: Link targets (_blank, _self) validated to prevent security issues

### State Security

1. **Stack overflow prevention**: History/forward stacks limited to 50 items
2. **State isolation**: Each request maintains independent PageContext
3. **No sensitive data in state**: No credentials or tokens stored in PageContext
4. **Timestamp tracking**: All navigation events logged for audit

---

## Performance Considerations

### Memory Usage

1. **PageContext size**: Estimated <1MB per active navigation context
2. **Resource references**: Each ResourceReference <1KB, typical page has 10-50 resources
3. **Stack limits**: History/forward stacks limited to 50 items (50 URLs)
4. **Total memory per request**: Estimated <2MB per active navigation session

### Performance Optimization

1. **Efficient URL rewriting**: Single pass HTML parsing with BeautifulSoup
2. **Connection pooling**: Reuse TCP connections for multiple resources (existing)
3. **Async resource loading**: Parallel fetching of images and resources (existing)
4. **No unnecessary state updates**: PageContext updated only on navigation events

---

## Mobile Compatibility

### Mobile-Specific Considerations

1. **Touch-friendly navigation**: Link targets minimum 44x44px (UI design, not data model)
2. **Viewport preservation**: URL fragments maintained for mobile viewport scrolling
3. **Resource selection**: Responsive image selection (srcset) handled via ResourceReference
4. **State preservation**: PageContext works seamlessly with mobile browser history

### Mobile Data Flow

```python
# Mobile user navigates (same as desktop)
1. User taps link (touch event)
2. Same navigation flow as desktop
3. PageContext updated identically
4. Response optimized for mobile viewport (viewport meta tag)
5. Images selected based on mobile screen size (srcset support)
```

---

## Testing Strategy

### Unit Tests

- **PageContext model**: Test state transitions, stack management, validation rules
- **ResourceReference model**: Test properties (is_data_url, is_anchor_link), validation
- **Navigation state**: Test back/forward navigation, refresh, fragment handling
- **URL validation**: Test HTTPS enforcement, local network blocking, format validation

### Integration Tests

- **Navigation flows**: Test complete user navigation scenarios
- **Image proxying**: Test image loading through proxy endpoint
- **Mobile navigation**: Test navigation on mobile viewports
- **Error handling**: Test broken images, 404 pages, validation failures

### Contract Tests

- **API contracts**: Test proxy endpoints for images and navigation
- **Security contracts**: Test URL validation and security enforcement
- **Performance contracts**: Test page load times and resource loading

---

## Future Extensions

### Potential Enhancements (Not in Current Scope)

1. **Persistent navigation history**: Database storage for cross-session history
2. **User authentication**: Personalized navigation state and preferences
3. **Advanced image optimization**: Image compression, format conversion, CDN integration
4. **Navigation analytics**: Track user navigation patterns for optimization
5. **Offline mode**: Cache pages and resources for offline access

### Backward Compatibility

All current data model changes are backward compatible:

- ResourceReference extensions are additive (no breaking changes)
- PageContext is new model (no impact on existing code)
- Navigation features are opt-in (no breaking changes to existing proxy functionality)

---

## Conclusion

The data model for Image Display and Navigation Support introduces PageContext for navigation state management while enhancing ResourceReference for comprehensive resource and navigation link handling. The design prioritizes simplicity, stateless operation, and mobile compatibility while aligning with Web Page Proxy constitution principles. No persistent storage is required, and all validation, security, and performance considerations are addressed through existing infrastructure and proven patterns.

**Next Steps**: Proceed to Phase 1 (Design & Contracts) to generate contracts/ directory and quickstart.md based on this data model and research findings.
