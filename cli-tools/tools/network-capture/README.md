# Network Capture

A Python CLI tool that captures network requests from a Playwright browser session with pattern filtering and comprehensive security features. Perfect for debugging APIs, monitoring network traffic, and analyzing web application behavior in an isolated, secure environment.

## ⚠️ Legal & Ethical Use

**IMPORTANT:** This tool is designed for authorized testing and development purposes only.

### You Must:
- ✅ Only use on websites you own or have explicit permission to test
- ✅ Respect website terms of service and robots.txt
- ✅ Comply with applicable laws (CFAA, GDPR, CCPA, etc.)
- ✅ Handle captured data responsibly
- ✅ Obtain proper authorization before use

### Intended Use Cases:
- Debugging your own web applications
- Authorized penetration testing
- Development and QA with proper permissions
- Research with institutional approval

### Prohibited Uses:
- ❌ Unauthorized data scraping or harvesting
- ❌ Violating website terms of service
- ❌ Accessing systems without permission
- ❌ Collecting personal data without consent

**By using this tool, you agree to use it responsibly and legally.**

## 🚀 Why Network Capture?

**Safer than browser extensions:** This tool runs in an isolated Playwright browser session, eliminating the risk of accidentally capturing sensitive traffic from your personal browsing.

**Key Benefits:**
- ✅ **Isolated Sessions** - Dedicated browser instance for capturing
- ✅ **No Extension Persistence** - No risk of forgetting it's enabled
- ✅ **Ephemeral** - Data captured only during the session
- ✅ **Secure by Default** - Built-in security features and data redaction
- ✅ **CLI-based** - Easy to use, script, and automate

## 🔒 Security Features

### Built-in Protection
- **Domain Blocking** - Automatically blocks financial/auth domains
- **Data Redaction** - Removes passwords, tokens, credit cards, SSNs, etc.
- **Size Limits** - 10MB per request to prevent memory issues
- **Header Sanitization** - Redacts authorization and cookie headers
- **Security Modes** - Strict, moderate, or permissive filtering

### Default Blocked Domains
- Banking sites (*.bank.com)
- Payment processors (PayPal, Stripe)
- Authentication services (Google, Microsoft)
- Cloud services with sensitive data

## 📦 Installation

### Prerequisites
1. Python 3.8 or higher
2. pip package manager

### Install the tool

```bash
# Navigate to the tool directory
cd python-tools/tools/network-capture

# Install with pip
pip install .

# For development (includes testing tools)
pip install -e ".[dev]"

# Install Playwright browsers (required first time)
playwright install chromium
```

## 🎯 Usage

### Basic Usage

```bash
# Capture all network requests (within security constraints)
network-capture

# Capture specific patterns
network-capture -p "/api/" -p "graphql"

# Start at a specific URL
network-capture -u "https://www.homedepot.com"

# Capture HTML content of visited pages
network-capture --capture-html

# Capture both network requests and HTML
network-capture -p "/api/" --capture-html -o full-capture.json

# Specify output file
network-capture -o my-capture.json
```

### Pattern Matching

Use regex patterns to filter which requests to capture:

```bash
# Capture GraphQL operations
network-capture -p "/graphql\?opname="

# Capture specific domain
network-capture -p "api\.homedepot\.com"

# Capture multiple patterns
network-capture -p "/api/" -p "\.json$" -p "graphql"

# Capture specific GraphQL query
network-capture -p "opname=searchModel"
```

### Security Modes

```bash
# Moderate mode (default) - blocks known sensitive domains
network-capture -p "/api/"

# Strict mode - only captures explicitly allowed domains
network-capture --security-mode strict \
  --allowed-domain homedepot.com \
  --allowed-domain apionline.homedepot.com \
  -p "/api/"

# Permissive mode - minimal filtering (development only)
network-capture --security-mode permissive -p "/api/"
```

### Advanced Options

```bash
# Headless mode (no visible browser)
network-capture --headless -p "/api/"

# Combine multiple options
network-capture \
  -u "https://www.homedepot.com" \
  -p "/graphql" \
  -p "opname=" \
  -o homedepot-graphql.json \
  --security-mode moderate
```

## 📋 Command-Line Options

| Option | Description |
|--------|-------------|
| `-p, --pattern` | URL pattern to capture (regex). Can specify multiple times. |
| `-u, --url` | Starting URL to navigate to when browser opens |
| `-o, --output` | Output JSON file path (default: network-capture-TIMESTAMP.json) |
| `--headless` | Run browser in headless mode |
| `--capture-html` | Capture HTML content of visited pages |
| `--security-mode` | Security mode: strict, moderate, permissive (default: moderate) |
| `--allowed-domain` | Allowed domain in strict mode (can specify multiple times) |

## 📊 Output Format

The tool saves captured requests to a JSON file with this structure:

```json
{
  "metadata": {
    "captured_at": "2025-10-15T10:30:00",
    "total_requests": 42,
    "total_html_pages": 5,
    "url_patterns": ["/api/", "graphql"],
    "security_mode": "moderate",
    "start_url": "https://www.example.com",
    "html_capture_enabled": true
  },
  "requests": [
    {
      "id": "1729012800.123_1",
      "url": "https://api.example.com/graphql",
      "method": "POST",
      "timestamp": "2025-10-15T10:30:05",
      "headers": {
        "content-type": "application/json",
        "authorization": "[REDACTED]"
      },
      "post_data": "{\"query\":\"...\"}",
      "resource_type": "fetch",
      "status": 200,
      "status_text": "OK",
      "duration": 245,
      "response_headers": {
        "content-type": "application/json",
        "content-length": "1234"
      },
      "response_body": "{\"data\":{...}}",
      "timing": {
        "startTime": 123.45,
        "domainLookupStart": 124.56,
        "connectStart": 125.67,
        "responseStart": 156.78,
        "responseEnd": 234.89
      },
      "completed": true,
      "security_metadata": {
        "redacted": true,
        "size_limited": true,
        "captured_at": "2025-10-15T10:30:05"
      }
    }
  ]
}
```

### Failed Requests

Failed requests are also captured:

```json
{
  "id": "1729012801.456_2",
  "url": "https://api.example.com/timeout",
  "method": "GET",
  "timestamp": "2025-10-15T10:30:06",
  "error": "net::ERR_CONNECTION_TIMED_OUT",
  "duration": 30000,
  "completed": false,
  "status": 0,
  "status_text": "Failed"
}
```

### HTML Capture (when --capture-html is used)

When HTML capture is enabled, the tool also captures page HTML content:

```json
{
  "html_pages": [
    {
      "id": "1729012800.789_1",
      "url": "https://www.example.com/page",
      "timestamp": "2025-10-15T10:30:07",
      "title": "Example Page",
      "html_content": "<!DOCTYPE html><html>...",
      "content_length": 15234
    }
  ]
}
```

**Additional HTML Files:** When HTML capture is enabled, the tool also saves individual HTML files to a separate directory (`[output-file]_html/`) for easier access and analysis.

**Integration with html-product-link-extract:** Use the captured HTML files with the `html-product-link-extract` tool to extract product links:

```bash
# Capture HTML
network-capture --capture-html -o capture.json

# Extract product links
html-product-link-extract capture_html/ -d "homedepot.com" -p "/p/" -o products.txt
```

## 🔧 How It Works

1. **Launch** - Opens a Chromium browser instance via Playwright (maximized, resizable)
2. **Navigate** - User browses websites normally (resize window as needed)
3. **Capture** - Tool intercepts network requests matching your patterns
4. **Filter** - Applies security filters and pattern matching
5. **Redact** - Removes sensitive data automatically
6. **Save** - When browser closes, saves all captured requests to JSON

**Note:** The browser window is fully resizable - drag the edges/corners to adjust size as needed for comfortable browsing.

## 💡 Common Use Cases

### Debugging GraphQL Queries
```bash
network-capture \
  -u "https://www.homedepot.com" \
  -p "/graphql\?opname=searchModel" \
  -o graphql-debug.json
```

### Capturing API Responses
```bash
network-capture \
  -u "https://www.example.com" \
  -p "/api/v1/" \
  -o api-responses.json
```

### Monitoring Specific Domain
```bash
network-capture \
  --security-mode strict \
  --allowed-domain homedepot.com \
  -p "apionline\.homedepot\.com" \
  -o homedepot-api.json
```

### Full Session Capture
```bash
# Capture everything (within security constraints)
network-capture -u "https://www.example.com" -o full-session.json
```

## 🛡️ Security Best Practices

### ✅ Do
- Use **strict mode** when capturing from production sites
- Review captured data before sharing
- Delete capture files when done
- Use specific URL patterns to minimize data captured
- Test patterns with moderate mode first

### ❌ Don't
- Capture data from sites you don't own/have permission to test
- Use on financial or authentication sites
- Share capture files without reviewing for sensitive data
- Run with permissive mode on unknown sites
- Store capture files in public repositories

## 🐛 Troubleshooting

### Browser doesn't launch
```bash
# Install Playwright browsers
playwright install chromium
```

### No requests captured
- Check that URL patterns match the requests you want
- Try running without patterns to capture all requests
- Verify site isn't in blocked domains list
- Check security mode isn't too restrictive

### Pattern not matching
```bash
# Test your pattern (it's a regex)
network-capture -p "your-pattern" --headless
# Watch the console output to see what's being captured
```

### Memory issues
- The tool has built-in 10MB limit per request
- For very large sessions, use more specific patterns
- Clear old capture files regularly

## 📝 Examples

### Example 1: Home Depot GraphQL
```bash
network-capture \
  -u "https://www.homedepot.com" \
  -p "opname=searchModel" \
  -p "opname=productDetail" \
  -o homedepot-graphql.json
```

### Example 2: REST API Testing
```bash
network-capture \
  -u "https://api.example.com" \
  -p "/api/v[0-9]+/" \
  --security-mode strict \
  --allowed-domain example.com \
  -o api-test.json
```

### Example 3: JSON Responses Only
```bash
network-capture \
  -u "https://www.example.com" \
  -p "\.json$" \
  -o json-responses.json
```

## 🔄 Integration with Other Tools

### Analyze with Python
```python
import json

with open('network-capture-20251015.json') as f:
    data = json.load(f)

# Get all GraphQL requests
graphql_requests = [
    r for r in data['requests']
    if '/graphql' in r['url']
]

print(f"Found {len(graphql_requests)} GraphQL requests")
```

### Convert to CSV
```python
import json
import csv

with open('network-capture-20251015.json') as f:
    data = json.load(f)

with open('requests.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(['URL', 'Method', 'Status', 'Timestamp'])

    for req in data['requests']:
        writer.writerow([
            req['url'],
            req['method'],
            req['status'],
            req['timestamp']
        ])
```

## ⚖️ Legal Notice

This tool is provided for legitimate testing and development purposes. Users are solely responsible for ensuring their use complies with:

- **Computer Fraud and Abuse Act (CFAA)** - Unauthorized access is illegal
- **Terms of Service** - Many sites prohibit automated access
- **Privacy Laws** - GDPR, CCPA, and other data protection regulations
- **Copyright Law** - Respect intellectual property rights
- **Local Laws** - Comply with your jurisdiction's requirements

**The developers are not responsible for misuse of this tool.** Always obtain proper authorization before capturing data from any website.

## 📄 License

Copyright (c) 2025 Buildertrend. All rights reserved.

This software is proprietary and confidential. See [LICENSE](../../../LICENSE) for details.

## 🤝 Contributing

This tool follows the python-tools repository standards:
- Use `black` for code formatting
- Add tests for new features
- Update documentation
- Run pre-commit checks before submitting

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the examples
3. Open an issue in the repository
