# rate-limit-checker

A tool for testing website rate limiting behavior by analyzing response patterns and headers.

## Features

- Test websites for rate limiting by sending multiple HTTP requests
- Analyze response patterns and status codes (429, 503, etc.)
- Detect common rate limit headers (X-RateLimit-*, RateLimit-*, Retry-After)
- **Safe by default**: Stops testing immediately when rate limiting is detected to prevent IP blocking
- Customizable request parameters:
  - Number of requests to send
  - Delay between requests
  - Request timeout
  - Custom User-Agent strings
- Comprehensive reporting with statistics and analysis
- Command-line interface with multiple output modes
- Proper error handling and validation

## Installation

### From the parent repository
```bash
cd python-tools
pip install ./tools/rate-limit-checker
```

### Development installation
```bash
cd python-tools/tools/rate-limit-checker
pip install -e ".[dev]"
```

The development installation includes additional tools:
- `pytest` - Test runner with mock support
- `responses` - HTTP request mocking for tests
- `black` - Code formatter
- `flake8` - Code linter
- `mypy` - Static type checker

### Browser testing (optional)
For browser-based rate limit testing (detects JavaScript challenges and CAPTCHAs):
```bash
# Install with browser dependencies
pip install "./tools/rate-limit-checker[browser]"

# Or add to existing installation
pip install selenium

# Note: Also requires ChromeDriver to be installed and in PATH
# Download from: https://chromedriver.chromium.org/
```

### Complete installation (all features)
```bash
pip install "./tools/rate-limit-checker[all]"
```

**Note**: After installation, use `python -m rate_limit_checker.core` to run the tool. Make sure you're using the correct Python environment where the package was installed. If using a virtual environment, ensure it's activated or use the full path to the Python executable.

## Testing

This package includes a comprehensive test suite with multiple testing options:

### Quick Testing (Recommended)
```bash
# Windows PowerShell (recommended)
.\test.ps1 quick

# Or using pytest directly
pytest tests/test_basic.py tests/test_cli.py -v
```

### Full Test Suite
```bash
# Run all test categories
.\test.ps1 all

# Run specific test categories
.\test.ps1 basic    # Basic functionality
.\test.ps1 core     # Core logic with mocked responses
.\test.ps1 cli      # Command-line interface

# With additional options
.\test.ps1 core -Coverage    # With coverage report
```

### Using pytest (Alternative)
```bash
pip install pytest pytest-mock responses
pytest tests/ -v --tb=short
```

For detailed testing information, see [TESTING.md](TESTING.md).

## Usage

After installation, you can use the tool via Python module execution. **By default, the tool runs both HTTP and browser-based tests** to provide comprehensive rate limiting detection.

### Command Line Interface

Basic usage (runs both HTTP and browser tests):
```bash
# From the tool directory or with proper Python environment
rate_limit_checker https://example.com
```

HTTP-only testing:
```bash
rate_limit_checker https://example.com --http-only
```

Browser-only testing:
```bash
rate_limit_checker https://example.com --browser
```

With custom parameters:
```bash
rate_limit_checker https://api.example.com -n 100 -d 0.05 -t 30
```

Available options:
- `-n, --num-requests`: Number of requests to send (default: 50)
- `-d, --delay`: Delay between requests in seconds (default: 0.1)
- `-t, --timeout`: Request timeout in seconds (default: 10)
- `--user-agent`: Custom User-Agent string
- `-q, --quiet`: Suppress progress output, only show final summary
- `--stop-on-limit`: Stop immediately when rate limiting is detected to avoid IP blocking (default: True)
- `--continue-on-limit`: Continue testing even after rate limiting is detected
- `--browser`: Use browser-based testing only (requires Selenium and ChromeDriver)
- `--http-only`: Use HTTP-based testing only (overrides --both)
- `--both`: Run both HTTP and browser-based tests (default: True)
- `--headless`: Run browser in headless mode (default: True)
- `--no-headless`: Run browser with visible window (overrides --headless)
- `--version`: Show version information

## Examples

```bash
# Test a website with default settings (both HTTP and browser tests, 50 requests, 0.1s delay)
rate_limit_checker https://httpbin.org/get

# HTTP-only testing for faster execution
rate_limit_checker https://api.github.com --http-only -n 200 -d 0.01

# Browser-only testing for JavaScript challenge detection
rate_limit_checker https://example.com --browser

# Conservative testing with longer delay and timeout (both HTTP and browser)
rate_limit_checker https://example.com -n 10 -d 2.0 -t 30

# Quiet mode for scripting (both tests, minimal output)
rate_limit_checker https://example.com --quiet

# Custom User-Agent with both testing modes
rate_limit_checker https://example.com --user-agent "MyBot/1.0"

# Continue testing even after rate limiting is detected (overrides default behavior)
rate_limit_checker https://example.com --continue-on-limit
```

### Browser Testing (Advanced)

Browser testing uses Selenium WebDriver to detect JavaScript-based rate limiting and CAPTCHA challenges that HTTP-only testing might miss. **This is now enabled by default along with HTTP testing.**

```bash
# Install browser testing dependencies (optional - tool falls back to HTTP-only if missing)
pip install ".[browser]"

# Explicit browser-only testing (headless Chrome)
rate_limit_checker https://example.com --browser

# Browser testing with visible window for debugging
rate_limit_checker https://example.com --browser --no-headless

# Explicit combined testing (this is the default behavior)
rate_limit_checker https://example.com --both

# Combined testing with continued testing after rate limiting
rate_limit_checker https://example.com --both --continue-on-limit
```

**Note**: Browser testing requires ChromeDriver to be installed and available in your PATH. If Selenium or ChromeDriver is not available, the tool will display a **prominent red error message** and fall back to HTTP-only testing.

### Python API

You can also use the tool programmatically:

```python
from rate_limit_checker import check_rate_limits

# Basic usage
results = check_rate_limits("https://example.com")

# With custom parameters
results = check_rate_limits(
    url="https://api.example.com",
    num_requests=100,
    delay=0.05,
    timeout=30,
    verbose=False
)

# Check results
if results['rate_limited']:
    print("Rate limiting detected!")
    print(f"Status codes: {dict(results['status_codes'])}")
    print(f"Rate limit headers: {results['rate_limit_headers']}")
else:
    print("No rate limiting detected")

# Browser-based testing API
from rate_limit_checker.core import check_rate_limits_browser

# Basic browser testing (stop_on_rate_limit=True by default)
browser_results = check_rate_limits_browser(
    url="https://example.com",
    headless=True
)

# Check for JavaScript challenges and CAPTCHAs
if browser_results['captcha_detected']:
    print("CAPTCHA protection detected!")
if browser_results['javascript_challenges']:
    print("JavaScript challenges detected!")
```

## Output

The tool provides comprehensive output including:

1. **Progress Information**: Real-time status of each request
2. **Summary Statistics**: 
   - Total requests sent and duration
   - Success/failure counts
   - Status code distribution
   - Response time statistics
3. **Rate Limit Analysis**:
   - Detection of rate limiting status codes (429, 503, 509)
   - Rate limit headers found
   - Analysis and recommendations

### Exit Codes

- `0`: No rate limiting detected
- `1`: Rate limiting detected
- `2`: Configuration or connection error
- `130`: Interrupted by user (Ctrl+C)

## Rate Limiting Indicators

The tool detects rate limiting through several indicators:

### HTTP Status Codes
- **429 Too Many Requests**: Standard rate limiting response
- **503 Service Unavailable**: May indicate rate limiting or server overload
- **509 Bandwidth Limit Exceeded**: Server bandwidth limits

### HTTP Headers
The tool automatically detects common rate limiting headers:
- `X-RateLimit-Limit` / `RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining` / `RateLimit-Remaining`: Requests remaining in current window
- `X-RateLimit-Reset` / `RateLimit-Reset`: Time when rate limit resets
- `Retry-After`: Seconds to wait before retrying

## Testing

Run the test suite:

```bash
# Basic tests
pytest

# Include network tests (requires internet connection)
pytest -m "not network"  # Skip network tests
pytest -m "network"      # Run only network tests

# Run with coverage
pytest --cov=rate_limit_checker
```

## Configuration

The tool uses sensible defaults but can be customized:

- **Default requests**: 50 (good balance of thoroughness and speed)
- **Default delay**: 0.1 seconds (respectful to servers)
- **Default timeout**: 10 seconds (reasonable for most websites)
- **Default User-Agent**: Modern browser string to avoid bot detection

## Best Practices

1. **Start Conservative**: Begin with default settings to avoid overwhelming servers
2. **Respect Rate Limits**: If rate limiting is detected, respect the `Retry-After` header
3. **Use Appropriate Delays**: Shorter delays may trigger rate limits faster but are less respectful
4. **Monitor Response Times**: Increasing response times may indicate server stress
5. **Check Multiple Endpoints**: Different endpoints may have different rate limits

## Requirements

- Python 3.7+
- requests >= 2.25.0

## License

Proprietary