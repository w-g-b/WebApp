# Web Page Proxy

A secure web proxy service that allows users to browse remote web pages through a proxy interface. Built with FastAPI, designed with mobile compatibility and security in mind.

## Features

- **HTTPS-Only Proxy**: Only allows HTTPS URLs for secure browsing
- **URL Validation**: Comprehensive URL validation with security checks
- **Local Network Protection**: Blocks access to localhost, private IPs, and local networks
- **Resource Proxy**: Proxies images, CSS, JavaScript, and other page resources
- **Mobile-Friendly**: Responsive design with touch-friendly interface
- **Error Handling**: Detailed error messages with user-friendly explanations
- **Certificate Validation**: Enforces SSL/TLS certificate validation
- **URL Rewriting**: Automatically rewrites resource URLs to pass through proxy
- **CORS Support**: Configured CORS headers for cross-origin requests

## Installation

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd web_app
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### Development Mode

Run with auto-reload enabled:
```bash
source venv/bin/activate
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### Production Mode

Run the application directly:
```bash
source venv/bin/activate
python src/main.py
```

Or with uvicorn:
```bash
source venv/bin/activate
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

The application will be available at:
- Web Interface: http://localhost:8000
- Health Check: http://localhost:8000/api/v1/health

## API Endpoints

### GET /
Main proxy endpoint for browsing web pages.

**Parameters:**
- `url` (query): The HTTPS URL to proxy

**Example:**
```
GET /?url=https://example.com
```

**Response:** HTML content with rewritten resource URLs

### GET /proxy/{encoded_url:path}
Resource proxy endpoint for images, CSS, JavaScript, etc.

**Parameters:**
- `encoded_url` (path): URL-encoded target resource URL

**Example:**
```
GET /proxy/https%3A%2F%2Fexample.com%2Fimage.png
```

**Response:** Resource content with appropriate Content-Type header

### GET /api/v1/health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-03-14T00:00:00"
}
```

## Error Codes

| Error Code | Description |
|------------|-------------|
| `TIMEOUT_10S` | Request timed out after 10 seconds |
| `CERT_INVALID` | SSL/TLS certificate validation failed |
| `CERT_EXPIRED` | SSL/TLS certificate has expired |
| `CERT_MISMATCH` | Certificate name mismatch |
| `HTTP_REJECTED` | HTTP URL rejected (HTTPS-only required) |
| `LOCAL_NETWORK_BLOCKED` | Local network access blocked |
| `MALFORMED_URL` | URL format is invalid |
| `PAGE_TOO_LARGE` | Page content exceeds 10MB limit |
| `REDIRECT_LOOP` | Redirect chain exceeds 10 hops |
| `NETWORK_ERROR` | General network connectivity error |
| `DNS_ERROR` | DNS resolution failed |
| `TARGET_UNREACHABLE` | Target server is unreachable |
| `HTTP_404` | Target URL returned 404 Not Found |
| `HTTP_500` | Target server returned 500 Internal Server Error |

## Security Features

- **HTTPS Enforcement**: All URLs must use HTTPS protocol
- **Local Network Blocking**: Prevents access to:
  - localhost (127.0.0.1, ::1)
  - Private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16)
  - Link-local addresses (169.254.0.0/16)
- **URL Length Limit**: Maximum URL length of 2048 characters
- **Certificate Validation**: Strict SSL/TLS certificate verification
- **Connection Pooling**: Configurable connection limits
- **Timeout Protection**: 10-second timeout for all requests

## Testing

Run all tests:
```bash
source venv/bin/activate
pytest tests/ -v
```

Run specific test categories:
```bash
# Unit tests only
pytest tests/unit/ -v

# Contract tests only
pytest tests/contract/ -v

# Integration tests only
pytest tests/integration/ -v
```

## Technology Stack

- **Framework**: FastAPI 0.104+
- **HTTP Client**: httpx 0.25+ (with HTTP/2 support)
- **HTML Parsing**: beautifulsoup4 4.12+
- **Server**: uvicorn 0.24+
- **Testing**: pytest 7.4+ with pytest-asyncio
- **Python**: 3.11+

## Project Structure

```
web_app/
├── src/
│   ├── main.py              # FastAPI application and endpoints
│   ├── models/              # Pydantic models
│   │   ├── error_response.py
│   │   ├── fetched_page.py
│   │   ├── proxy_request.py
│   │   └── resource_reference.py
│   └── services/            # Business logic services
│       ├── http_client.py   # HTTP client for fetching pages
│       ├── url_rewriter.py  # URL rewriting service
│       └── validator.py     # URL validation service
├── tests/
│   ├── unit/               # Unit tests
│   ├── contract/           # Contract tests
│   └── integration/        # Integration tests
├── requirements.txt
├── pytest.ini
└── README.md
```

## Mobile Compatibility

The application is optimized for mobile browsers:
- iOS Safari
- Chrome Mobile
- Samsung Internet
- Firefox Mobile

**Mobile Features:**
- Touch-friendly interface with 44x44px minimum touch targets
- Responsive design with adaptive layouts
- Viewport meta tags for proper scaling
- Performance optimized for mobile networks
- Disabled zoom for native app-like experience

## Configuration

### HttpClient Parameters

- `timeout`: Request timeout (default: 10.0 seconds)
- `max_connections`: Maximum concurrent connections (default: 10)
- `max_keepalive_connections`: Maximum keepalive connections (default: 5)

### CORS Settings

CORS is configured to allow all origins, methods, and headers. Modify the `CORS_PROXIES` dictionary in `src/main.py` for stricter security.

## Troubleshooting

### Application won't start

Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Tests failing

Make sure you're using Python 3.11+:
```bash
python --version
```

### Connection errors

Check network connectivity and ensure target URLs are accessible from your server.

### Certificate errors

The proxy enforces strict SSL/TLS validation. Make sure target URLs have valid certificates.

## License

[Your License Here]

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request
