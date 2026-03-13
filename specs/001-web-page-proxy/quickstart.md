# Quickstart Guide: Web Page Proxy

**Feature**: Web Page Proxy  
**Date**: March 13, 2026  
**Version**: 1.0.0

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Internet connection (for installing dependencies)
- Basic knowledge of running Python applications

## Installation

### 1. Clone Repository

```bash
git clone <repository-url>
cd web_app
git checkout 001-web-page-proxy
```

### 2. Create Virtual Environment

```bash
# Python 3.11+
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If `requirements.txt` doesn't exist yet, create it with:

```text
fastapi>=0.104.0
httpx>=0.25.0
beautifulsoup4>=4.12.0
uvicorn[standard]>=0.24.0
pytest>=7.4.0
pytest-asyncio>=0.21.0
```

Then install dependencies.

### 4. Verify Installation

```bash
python -c "import fastapi, httpx, bs4; print('All dependencies installed successfully')"
```

## Running the Proxy

### Start the Server

```bash
# Development server (auto-reload on code changes)
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Production server (recommended)
uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Note**: Adjust `--workers` based on your CPU cores. For 10 concurrent users, 2-4 workers are sufficient.

### Access the Proxy

Open your browser and navigate to:

```
http://localhost:8000
```

You should see the landing page with a URL input form.

### Use the Proxy

Enter a valid HTTPS URL in the form and click "Proxy". For example:

```
https://example.com
```

The proxy will fetch the page and render it with all resources (images, CSS, JS) proxied through the server.

**Important**: The proxy only supports HTTPS URLs (not HTTP) for security reasons. HTTP URLs will be rejected with a security warning.

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/ -v

# Integration tests only
pytest tests/integration/ -v

# Contract tests only
pytest tests/contract/ -v
```

### Run Tests with Coverage

```bash
pytest tests/ --cov=src --cov-report=html --cov-report=term
```

This will generate a coverage report in `htmlcov/index.html`.

## Configuration

### Environment Variables

The proxy can be configured via environment variables (optional):

```bash
# Maximum page size in bytes (default: 10MB)
export PROXY_MAX_PAGE_SIZE=10485760

# Request timeout in seconds (default: 10)
export PROXY_TIMEOUT_SECONDS=10

# Maximum concurrent requests (default: 10)
export PROXY_MAX_CONCURRENT_REQUESTS=10

# Enable debug logging (default: False)
export PROXY_DEBUG=True
```

### Log Level

Configure logging in `src/main.py`:

```python
import logging

logging.basicConfig(
    level=logging.INFO,  # or logging.DEBUG for verbose output
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## Stopping

### Stop the Server

Press `Ctrl+C` in the terminal running the uvicorn server.

### Deactivate Virtual Environment

```bash
deactivate
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use:

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process (replace PID with actual process ID)
kill -9 <PID>

# Or use a different port
uvicorn src.main:app --host 0.0.0.0 --port 8001
```

### Module Not Found Errors

If you see `ModuleNotFoundError`:

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Certificate Validation Errors

If you encounter SSL/TLS certificate validation errors:

- Ensure the target URL has a valid SSL/TLS certificate
- The proxy enforces strict certificate validation for security
- Self-signed certificates are not supported (constitution requirement)
- Expired certificates will be rejected with appropriate error message

### Timeout Errors

If requests time out:

- The proxy has a 10-second timeout per request
- Slow servers may timeout - this is intentional to prevent hanging requests
- If you need longer timeouts, modify `PROXY_TIMEOUT_SECONDS` environment variable
- Note: Longer timeouts increase resource usage and may degrade performance

### Memory Issues

If you encounter memory errors:

- The proxy limits page size to 10MB (constitution requirement)
- Pages larger than 10MB will be rejected with error message
- Check `PROXY_MAX_PAGE_SIZE` environment variable if needed
- Large pages may require increased system memory limits

## Architecture Overview

```
User Browser
    |
    v
FastAPI Server (uvicorn)
    |
    +--> Proxy API Endpoint (/)
    |       |
    |       +--> Validate URL (HTTPS-only, no local network)
    |       +--> Async HTTP Client (httpx with TLS 1.2+)
    |       +--> Fetch Page (10s timeout, 10MB max)
    |       +--> Parse HTML (beautifulsoup4)
    |       +--> Rewrite Resource URLs
    |       +--> Return Rendered HTML
    |
    +--> Resource Proxy Endpoint (/proxy/{url})
            |
            +--> Fetch Resource (images, CSS, JS)
            +--> Return Raw Content
```

## Next Steps

1. **Review the specification**: Read `/specs/001-web-page-proxy/spec.md` for full feature details
2. **Understand the data model**: Read `/specs/001-web-page-proxy/data-model.md` for entity definitions
3. **Review API contracts**: Read `/specs/001-web-page-proxy/contracts/api-contract.md` for endpoint details
4. **Run tests**: Execute all tests to verify functionality
5. **Customize**: Modify configuration and add features as needed

## Support

For issues or questions:
- Check error logs in the terminal
- Review test failures for debugging hints
- Consult the constitution at `/.specify/memory/constitution.md` for design principles
- Refer to the data model and API contracts for implementation details

## Security Notes

⚠ **Important Security Considerations**:

- The proxy enforces HTTPS-only for all target URLs (HTTP is rejected)
- TLS 1.2+ is required for all external connections
- Certificate validation is mandatory (no self-signed certificates)
- Local network access is blocked (127.0.0.1, localhost, private IPs)
- All requests are logged for audit purposes
- Error messages do not leak sensitive information
- No caching is implemented (all content fetched fresh)

These security constraints are mandated by the project constitution and cannot be bypassed.
