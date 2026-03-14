# Quickstart Guide: Image Display and Navigation Support

**Feature**: Image Display and Navigation Support  
**Branch**: 002-image-navigation-support  
**Date**: 2026-03-14  

## Overview

This quickstart guide provides setup instructions, test scenarios, and integration examples for the Image Display and Navigation Support feature in Web Page Proxy. Follow this guide to set up the development environment, run tests, and verify that image display and navigation features work correctly.

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+, Debian 11+, or similar)
- **Python Version**: 3.11 or higher
- **RAM**: Minimum 2GB (4GB recommended)
- **Disk Space**: 500MB for code + dependencies
- **Network**: Internet connection for fetching dependencies and external resources

### Python Dependencies

Ensure Python 3.11+ is installed:

```bash
python3 --version
# Should output: Python 3.11.x or higher
```

If Python 3.11+ is not installed, install it:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Alternative: Using pyenv
pyenv install 3.11.0
pyenv global 3.11.0
```

## Setup Instructions

### 1. Clone Repository (if not already done)

```bash
cd /root/web_app
git checkout 002-image-navigation-support
```

### 2. Create Virtual Environment

```bash
cd /root/web_app
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Expected dependencies:
- fastapi (web framework)
- httpx (async HTTP client with TLS 1.2+)
- beautifulsoup4 (HTML parsing)
- pytest (testing framework)
- uvicorn (ASGI server)

### 4. Verify Installation

```bash
python -c "import fastapi, httpx, bs4, pytest, uvicorn; print('All dependencies installed successfully')"
```

### 5. Run Test Suite

```bash
# Run all tests
pytest tests/ -v

# Run only unit tests
pytest tests/unit/ -v

# Run only contract tests
pytest tests/contract/ -v

# Run only integration tests
pytest tests/integration/ -v
```

Expected output: All tests should pass (100% success rate)

### 6. Start Development Server

```bash
# Start server in development mode
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Server should start on `http://localhost:8000`

### 7. Verify Server is Running

```bash
# Check health endpoint
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-03-14T10:30:00.000Z",
  "metrics": {
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
    "redirect_handling": 0,
    "avg_page_fetch_time": 0,
    "avg_resource_load_time": 0
  }
}
```

---

## Test Scenarios

### Scenario 1: Image Display with Same-Domain Images

**Objective**: Verify that images from the same domain as the page load correctly and display with proper content-type headers.

**Steps**:

1. Navigate to a page with same-domain images:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com' > page.html
   ```

2. Extract image URLs from the page:
   ```bash
   grep -oP 'src="/proxy/https://[^"]*"' page.html | sed 's/src="//;s/"//' | sed 's/\%3A\%2F\%2F/:///'
   ```

3. Fetch one of the images through the proxy:
   ```bash
   IMAGE_URL="https://example.com/image.png"
   ENCODED_URL=$(echo -n "$IMAGE_URL" | jq -sRr)
   curl -v "http://localhost:8000/proxy/$ENCODED_URL" > image.png
   ```

4. Verify image was fetched correctly:
   ```bash
   file image.png
   # Should output: image.png: PNG image data
   ```

**Expected Results**:
- ✅ Page loads successfully with rewritten image URLs
- ✅ Image URLs use `/proxy/` prefix
- ✅ Images fetch successfully through proxy endpoint
- ✅ Content-Type header preserved (e.g., `image/png`)
- ✅ Image data is valid and can be displayed

**Troubleshooting**:
- If images don't load: Check server logs for errors
- If Content-Type is wrong: Verify header preservation in proxy endpoint
- If images are broken: Check URL encoding/decoding logic

---

### Scenario 2: Image Display with Cross-Domain Images

**Objective**: Verify that images from external domains (CDNs, third-party hosts) load correctly without CORS errors.

**Steps**:

1. Navigate to a page with cross-domain images:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/cdn-test' > page.html
   ```

2. Extract cross-domain image URLs:
   ```bash
   grep -oP 'src="/proxy/https://cdn[^"]*"' page.html | head -1
   ```

3. Fetch cross-domain image through proxy:
   ```bash
   IMAGE_URL="https://cdn.example.com/image.jpg"
   ENCODED_URL=$(echo -n "$IMAGE_URL" | jq -sRr)
   curl -v "http://localhost:8000/proxy/$ENCODED_URL" > image.jpg
   ```

4. Verify image was fetched correctly:
   ```bash
   file image.jpg
   # Should output: image.jpg: JPEG image data
   ```

**Expected Results**:
- ✅ Cross-domain image URLs are rewritten to use proxy
- ✅ Images from different domains load through proxy
- ✅ No CORS errors in browser console
- ✅ Content-Type header preserved for cross-domain images
- ✅ Images display correctly in browser

**Troubleshooting**:
- If CORS errors occur: Verify proxy endpoint handles cross-origin requests
- If images don't load: Check that external domains are reachable

---

### Scenario 3: SVG Image Display

**Objective**: Verify that SVG vector images render correctly with proper content-type headers and maintain crisp edges at any zoom level.

**Steps**:

1. Navigate to a page with SVG images:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/svg-test' > page.html
   ```

2. Extract SVG image URLs:
   ```bash
   grep -oP 'src="/proxy/https://[^"]*\.svg"' page.html | sed 's/src="//;s/"//' | sed 's/\%3A\%2F\%2F/:///'
   ```

3. Fetch SVG image through proxy:
   ```bash
   SVG_URL="https://example.com/icon.svg"
   ENCODED_URL=$(echo -n "$SVG_URL" | jq -sRr)
   curl -v "http://localhost:8000/proxy/$ENCODED_URL" > icon.svg
   ```

4. Verify SVG content-type:
   ```bash
   curl -I "http://localhost:8000/proxy/$ENCODED_URL" | grep -i content-type
   # Should output: Content-Type: image/svg+xml
   ```

5. Inspect SVG content:
   ```bash
   cat icon.svg | head -5
   # Should output: <svg...> XML content
   ```

**Expected Results**:
- ✅ SVG images load successfully through proxy
- ✅ Content-Type header is `image/svg+xml`
- ✅ SVG content is valid XML
- ✅ SVGs render with proper vector scaling
- ✅ SVGs maintain crisp edges at zoom levels

**Troubleshooting**:
- If Content-Type is wrong: Check SVG content-type detection logic
- If SVGs don't render: Verify XML content is valid and complete

---

### Scenario 4: Data URI Image Display

**Objective**: Verify that data URI images (base64 encoded images embedded in HTML) display directly without proxying overhead.

**Steps**:

1. Create a test HTML page with data URI image:
   ```html
   <!DOCTYPE html>
   <html>
   <head>
       <title>Data URI Test</title>
   </head>
   <body>
       <h1>Data URI Image Test</h1>
       <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAFc3lwCAAAAABlBMVEUAAAD///+l2Z/dAAAACXBIWXMAAA7HAAABwgGE..." alt="Data URI Image">
   </body>
   </html>
   ```

2. Serve this page through a local test server or use existing page with data URIs

3. Navigate to the page through the proxy:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/data-uri-test' > page.html
   ```

4. Inspect the data URI image tag:
   ```bash
   grep -A 1 'data:image/png;base64' page.html
   ```

**Expected Results**:
- ✅ Data URI images are NOT rewritten to use proxy
- ✅ Data URI images display immediately in browser
- ✅ No additional network requests for data URI images
- ✅ Data URI content is preserved exactly as-is in HTML

**Troubleshooting**:
- If data URIs are proxied: Check data URI detection logic in UrlRewriter
- If images don't display: Verify data URI format is valid

---

### Scenario 5: Navigation Through Anchor Links

**Objective**: Verify that navigation through clickable links maintains proxy context and works seamlessly.

**Steps**:

1. Navigate to a page with navigation links:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/navigation-test' > page.html
   ```

2. Extract navigation links from the page:
   ```bash
   grep -oP 'href="/\?url=https://[^"]*"' page.html
   ```

3. Navigate to the next page by clicking a link:
   ```bash
   NEXT_PAGE_URL="https://example.com/next-page"
   curl "http://localhost:8000/?url=$NEXT_PAGE_URL" > next_page.html
   ```

4. Verify the next page loaded through proxy:
   ```bash
   grep -c "https://example.com" next_page.html
   # Should return: 0 (all URLs should use proxy endpoint)
   ```

**Expected Results**:
- ✅ Navigation links are rewritten to use `/?url=` format
- ✅ Clicking a link navigates to the next page
- ✅ Next page loads through proxy
- ✅ URL in browser address bar shows `/?url=` format
- ✅ Navigation context is maintained

**Troubleshooting**:
- If links aren't rewritten: Check anchor tag extraction in UrlRewriter
- If navigation breaks proxy: Verify URL rewriting preserves query parameters

---

### Scenario 6: Browser Back Button Navigation

**Objective**: Verify that browser back button navigation works correctly and returns to previously viewed pages.

**Steps**:

1. Navigate to Page A:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/page-a' > page_a.html
   ```

2. Navigate to Page B:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/page-b' > page_b.html
   ```

3. Simulate browser back button navigation:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/page-a' > back_to_page_a.html
   ```

4. Verify content matches:
   ```bash
   diff page_a.html back_to_page_a.html
   # Should return: (no differences)
   ```

**Expected Results**:
- ✅ Browser history maintains navigation stack
- ✅ Back button returns to previous page
- ✅ Previous page content is preserved
- ✅ Images and resources load correctly on return
- ✅ No errors or missing content on back navigation

**Troubleshooting**:
- If content doesn't match: Check that page fetching is consistent
- If images don't load: Verify URL rewriting works correctly

---

### Scenario 7: Page Refresh

**Objective**: Verify that refreshing the current page re-fetches content from the original server while maintaining proxy context.

**Steps**:

1. Navigate to a page:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/refresh-test' > page_initial.html
   ```

2. Wait a moment (simulating time passing)

3. Refresh the page (send the same request):
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/refresh-test' > page_refreshed.html
   ```

4. Compare responses (content should be identical):
   ```bash
   diff page_initial.html page_refreshed.html
   # Should return: (no differences)
   ```

**Expected Results**:
- ✅ Refresh request re-fetches content from original server
- ✅ Page content is up-to-date after refresh
- ✅ Proxy context is maintained (URL unchanged)
- ✅ Images and resources load correctly after refresh
- ✅ No errors or broken content after refresh

**Troubleshooting**:
- If content is stale: Verify refresh logic re-fetches from server
- If images don't load: Check that URL rewriting is consistent



---

### Scenario 8: Same-Page Anchor Links

**Objective**: Verify that same-page anchor links (bookmarks to sections like #introduction) work without triggering a full page reload.

**Steps**:

1. Navigate to a page with anchor links:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/anchor-test' > page.html
   ```

2. Extract same-page anchor links:
   ```bash
   grep -oP 'href="#[^"]*"' page.html
   # Example output: href="#section"
   ```

3. Verify anchor links are NOT rewritten:
   ```bash
   grep -c 'href="#section"' page.html
   # Should return: >0 (anchor links preserved)
   ```

4. Navigate to same page with fragment:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/anchor-test#section' > page_with_fragment.html
   ```

**Expected Results**:
- ✅ Same-page anchor links are NOT rewritten
- ✅ Clicking an anchor link scrolls to section
- ✅ No full page reload triggered
- ✅ Current page state is preserved
- ✅ URL in address bar updates with fragment

**Troubleshooting**:
- If anchor links are rewritten: Check fragment detection in UrlRewriter
- If page reloads: Verify anchor link handling in rewritten HTML

---

### Scenario 9: Mobile Compatibility Test

**Objective**: Verify that navigation and image display work correctly on mobile browsers with touch-friendly interfaces.

**Steps**:

1. Simulate mobile browser request (iPhone user agent):
   ```bash
   curl -H "User-Agent: Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1" \
     'http://localhost:8000/?url=https://example.com/mobile-test' > mobile_page.html
   ```

2. Verify viewport meta tag is present:
   ```bash
   grep -i 'viewport' mobile_page.html
   # Should output: <meta name="viewport" content="width=device-width, initial-scale=1">
   ```

3. Verify navigation links are touch-friendly:
   ```bash
   # Check link spacing and sizing in CSS
   grep -A 10 'a {' mobile_page.html | grep -E 'padding|height|font-size'
   ```

4. Verify images load correctly:
   ```bash
   grep -c '/proxy/https://' mobile_page.html
   # Should return: >0 (images proxied)
   ```

**Expected Results**:
- ✅ Viewport meta tag included in HTML response
- ✅ Page renders correctly on mobile viewport
- ✅ Navigation links are touch-friendly (minimum 44x44px)
- ✅ Images load and display correctly on mobile
- ✅ Touch interactions work without errors

**Troubleshooting**:
- If viewport missing: Check HTML template includes viewport meta tag
- If links aren't touch-friendly: Verify CSS styling for mobile

---

### Scenario 10: Error Handling for Broken Images

**Objective**: Verify that broken or inaccessible image links display user-friendly placeholders rather than causing layout shifts.

**Steps**:

1. Navigate to a page with a broken image link:
   ```bash
   curl 'http://localhost:8000/?url=https://example.com/broken-image-test' > page.html
   ```

2. Extract broken image URL:
   ```bash
   grep -oP 'src="/proxy/https://[^"]*broken[^"]*"' page.html
   ```

3. Attempt to fetch the broken image:
   ```bash
   BROKEN_IMAGE="https://example.com/broken-image.png"
   ENCODED_URL=$(echo -n "$BROKEN_IMAGE" | jq -sRr)
   curl -v "http://localhost:8000/proxy/$ENCODED_URL"
   ```

4. Verify error response:
   ```bash
   # Should output: HTTP/1.1 502 Bad Gateway
   ```

**Expected Results**:
- ✅ Broken image returns HTTP 502 error
- ✅ Error response includes user-friendly message
- ✅ Error response includes technical details for
- ✅ No layout shifts caused by broken images
- ✅ Alt text is displayed for broken images

**Troubleshooting**:
- If error not returned: Check error handling in proxy endpoint
- If layout shifts: Verify placeholder dimensions in error handling

---

## Integration Examples

### Example 1: Complete Navigation Flow

This example demonstrates a complete navigation flow through multiple pages with back/forward navigation.

```python
import httpx

client = httpx.Client()

# Navigate to home page
response = client.get("http://localhost:8000/?url=https://example.com")
print(f"Home page loaded: {response.status_code}")

# Extract and navigate to a link
link_url = "https://example.com/next-page"
response = client.get(f"http://localhost:8000/?url={link_url}")
print(f"Next page loaded: {response.status_code}")

# Navigate back (simulate browser back button)
response = client.get("http://localhost:8000/?url=https://example.com")
print(f"Back to home: {response.status_code}")

# Navigate forward (simulate browser forward button)
response = client.get(f"http://localhost:8000/?url={link_url}")
print(f"Forward to next: {response.status_code}")
```

### Example 2: Image Resource Loading

This example demonstrates loading multiple image resources from a page.

```python
import httpx
from bs4 import BeautifulSoup

client = httpx.Client()

# Fetch page with images
response = client.get("http://localhost:8000/?url=https://example.com/gallery")
html = response.text

# Parse HTML to extract image URLs
soup = BeautifulSoup(html, "html.parser")
image_tags = soup.find_all("img")

# Load each image through the proxy
for img in image_tags:
    image_url = img.get("src")
    if image_url and image_url.startswith("/proxy/"):
        response = client.get(f"http://localhost:8000{image_url}")
        print(f"Image loaded: {image_url} - Status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type')}")
```

### Example 3: Mobile Browser Simulation

This example simulates a mobile browser request with viewport and user agent.

```python
import httpx

# Mobile user agent for iPhone
mobile_headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1"
}

client = httpx.Client(headers=mobile_headers)

# Fetch page with mobile user agent
response = client.get("http://localhost:8000/?url=https://example.com")
html = response.text

# Verify viewport meta tag is present
if 'viewport' in html:
    print("✅ Viewport meta tag found")
else:
    print("❌ Viewport meta tag missing")

# Verify page loads correctly on mobile viewport
if response.status_code == 200:
    print("✅ Page loaded successfully on mobile")
else:
    print(f"❌ Page load failed: {response.status_code}")
```

---

## Performance Testing

### Test Image Loading Performance

```bash
# Measure time to load a page with 10 images
time curl 'http://localhost:8000/?url=https://example.com/image-heavy-page'

# Expected: <3 seconds for 95% of images to load
```

### Test Navigation Performance

```bash
# Measure time to navigate through 5 consecutive pages
start_time=$(date +%s)

for i in {1..5}; do
    curl 'http://localhost:8000/?url=https://example.com/page-'$i > /dev/null
done

end_time=$(date +%s)
elapsed=$((end_time - start_time))

echo "Navigation through 5 pages took $elapsed seconds"
# Expected: <10 seconds total
```

---

## Troubleshooting

### Common Issues

**Issue**: Images don't load on proxied pages

**Solutions**:
1. Check server logs for errors in image proxy endpoint
2. Verify URL encoding/decoding is correct
3. Check that external domains are reachable
4. Verify Content-Type headers are preserved

**Issue**: Navigation links don't maintain proxy context

**Solutions**:
1. Check anchor tag extraction in UrlRewriter
2. Verify URL rewriting preserves query parameters
3. Check that rewritten URLs use `/?url=` format
4. Test with browser developer tools to inspect network requests

**Issue**: Same-page anchor links trigger page reload

**Solutions**:
1. Check fragment detection in UrlRewriter
2. Verify that anchor links with fragments are not rewritten
3. Inspect HTML to confirm anchor links are preserved as-is

**Issue**: Mobile pages don't render correctly

**Solutions**:
1. Verify viewport meta tag is included in HTML responses
2. Check that CSS is responsive and touch-friendly
3. Test with different mobile user agents
4. Inspect page layout on mobile screen size

### Debug Mode

Enable debug logging to troubleshoot issues:

```bash
# Start server with debug logging
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug
```

Debug logs will show:
- All incoming requests
- URL validation results
- Image fetch attempts
- Navigation context changes
- Error details with stack traces

---

## Next Steps

After completing setup and testing:

1. **Run Full Test Suite**: Verify all tests pass
   ```bash
   pytest tests/ -v --cov
   ```

2. **Performance Benchmark**: Verify performance targets are met
   ```bash
   pytest tests/performance/ -v
   ```

3. **Security Scan**: Verify no security vulnerabilities
   ```bash
   pytest tests/security/ -v
   ```

4. **Mobile Testing**: Test on actual mobile browsers or emulators

5. **Review Code**: Ensure code follows constitution guidelines

6. **Merge to Main**: All checks pass, merge feature branch

---

## Resources

- **Feature Specification**: [spec.md](./spec.md)
- **Research Findings**: [research.md](./research.md)
- **Data Model**: [data-model.md](./data-model.md)
- **API Contracts**: [contracts/](./contracts/)
- **Implementation Plan**: [plan.md](./plan.md)
- **Project README**: [README.md](../../README.md)

---

## Contact & Support

- **Feature Branch**: 002-image-navigation-support
- **Issues**: Report via project issue tracker
- **Support**: Contact development team for assistance

---

## Summary

This quickstart guide provides everything needed to set up, test, and verify the Image Display and Navigation Support feature in Web Page Proxy. Follow the test scenarios to ensure all functionality works correctly, including image display, navigation, mobile compatibility, and error handling.

**Test Coverage**:
- ✅ Image display (same-domain, cross-domain, SVG, data URIs)
- ✅ Navigation (anchor links, back/forward, refresh)
- ✅ Same-page anchor links (smooth scrolling)
- ✅ Mobile compatibility (viewport, touch-friendly)
- ✅ Error handling (broken images, validation failures)
- ✅ Performance targets (page load, resource loading)
