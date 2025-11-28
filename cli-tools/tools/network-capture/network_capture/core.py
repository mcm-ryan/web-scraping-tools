#!/usr/bin/env python3
"""
Network Capture - Core module.

This module provides functionality to capture network requests from a
Playwright browser session with pattern filtering and security features.
"""

import argparse
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern
from urllib.parse import urlparse

from playwright.async_api import (
    Page,
    Request,
    Response,
    Route,
    async_playwright,
)


class SecurityFilter:
    """Handles security filtering and data redaction."""

    # Sensitive data patterns to redact
    SENSITIVE_PATTERNS = {
        "bearer_token": re.compile(r"bearer\s+[a-z0-9\-_.]+", re.IGNORECASE),
        "api_key": re.compile(r"[a-z0-9]{20,}", re.IGNORECASE),
        "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
        "phone": re.compile(
            r"(\+1|1)?[\s\-\.]?\(?[0-9]{3}\)?[\s\-\.]?[0-9]{3}[\s\-\.]?[0-9]{4}"
        ),
        "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "credit_card": re.compile(
            r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|"
            r"3[0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b"
        ),
        "password": re.compile(r'"password"\s*:\s*"[^"]+"', re.IGNORECASE),
        "token": re.compile(r'"token"\s*:\s*"[^"]+"', re.IGNORECASE),
        "jwt": re.compile(
            r"eyJ[A-Za-z0-9\-_]+\.eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_.+/=]*"
        ),
    }

    SENSITIVE_HEADERS = [
        "authorization",
        "cookie",
        "set-cookie",
        "x-api-key",
        "x-auth-token",
        "x-csrf-token",
    ]

    BLOCKED_DOMAINS = [
        "accounts.google.com",
        "login.microsoftonline.com",
        "login.live.com",
        "auth.amazon.com",
        "secure.paypal.com",
        "www.paypal.com",
        "stripe.com",
    ]

    MAX_BODY_SIZE = 10 * 1024 * 1024  # 10MB
    MAX_URL_LENGTH = 2048

    @classmethod
    def redact_sensitive_data(cls, text: str) -> str:
        """Redact sensitive data from text."""
        if not text or not isinstance(text, str):
            return text

        redacted = text
        for name, pattern in cls.SENSITIVE_PATTERNS.items():
            redacted = pattern.sub(f"[REDACTED-{name.upper()}]", redacted)

        return redacted

    @classmethod
    def sanitize_headers(cls, headers: Dict[str, str]) -> Dict[str, str]:
        """Sanitize headers by redacting sensitive values."""
        sanitized = {}
        for key, value in headers.items():
            if any(h in key.lower() for h in cls.SENSITIVE_HEADERS):
                sanitized[key] = "[REDACTED]"
            else:
                sanitized[key] = value
        return sanitized

    @classmethod
    def is_domain_blocked(cls, url: str) -> bool:
        """Check if domain is in blocked list."""
        try:
            hostname = urlparse(url).hostname
            if not hostname:
                return False

            hostname_lower = hostname.lower()
            for blocked in cls.BLOCKED_DOMAINS:
                if blocked.startswith("*."):
                    suffix = blocked[2:]
                    if hostname_lower.endswith(suffix):
                        return True
                elif hostname_lower == blocked or hostname_lower.endswith(
                    f".{blocked}"
                ):
                    return True
            return False
        except Exception:
            return True  # Fail securely

    @classmethod
    def limit_data_size(cls, data: Optional[str]) -> Optional[str]:
        """Limit data size to prevent memory issues."""
        if not data or not isinstance(data, str):
            return data

        if len(data) > cls.MAX_BODY_SIZE:
            return (
                data[: cls.MAX_BODY_SIZE]
                + f"\n[TRUNCATED - Original size: {len(data)} bytes]"
            )

        return data


class NetworkCapture:
    """Captures network requests from a Playwright browser session."""

    def __init__(
        self,
        url_patterns: Optional[List[str]] = None,
        allowed_domains: Optional[List[str]] = None,
        start_url: Optional[str] = None,
        output_file: Optional[str] = None,
        headless: bool = False,
        security_mode: str = "moderate",
        capture_html: bool = False,
        url_file: Optional[str] = None,
        html_only: bool = False,
    ):
        """
        Initialize NetworkCapture.

        Args:
            url_patterns: List of regex patterns to match URLs
            allowed_domains: List of allowed domains (strict mode only)
            start_url: Optional URL to navigate to on start
            output_file: Path to save captured requests
            headless: Run browser in headless mode
            security_mode: Security mode (strict, moderate, permissive)
            capture_html: Capture HTML content of visited pages
            url_file: Path to file containing URLs to visit and capture
            html_only: Only capture HTML, skip network request logging
        """
        self.url_patterns = self._compile_patterns(url_patterns or [])
        self.allowed_domains = allowed_domains or []
        self.start_url = start_url
        self.output_file = output_file or self._generate_output_filename()
        self.headless = headless
        self.security_mode = security_mode
        self.capture_html = capture_html
        self.url_file = url_file
        self.html_only = html_only
        self.captured_requests: List[Dict[str, Any]] = []
        self.captured_html: List[Dict[str, Any]] = []
        self.request_count = 0
        self.html_count = 0
        self._current_page = None
        self._manual_capture_enabled = False

    def _compile_patterns(self, patterns: List[str]) -> List[Pattern]:
        """Compile URL patterns to regex."""
        compiled = []
        for pattern in patterns:
            try:
                compiled.append(re.compile(pattern, re.IGNORECASE))
            except re.error:
                # If not valid regex, treat as literal string
                compiled.append(re.compile(re.escape(pattern), re.IGNORECASE))
        return compiled

    def _generate_output_filename(self) -> str:
        """Generate output filename with timestamp."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"network-capture-{timestamp}.json"

    def _load_urls_from_file(self) -> List[str]:
        """Load URLs from a text file."""
        if not self.url_file:
            return []
        
        try:
            with open(self.url_file, 'r', encoding='utf-8') as f:
                urls = []
                for line_num, line in enumerate(f, 1):
                    url = line.strip()
                    if url and not url.startswith('#'):  # Skip empty lines and comments
                        # Basic URL validation
                        if url.startswith(('http://', 'https://')):
                            urls.append(url)
                        else:
                            print(f"Warning: Invalid URL on line {line_num}: {url}")
                return urls
        except FileNotFoundError:
            print(f"Error: URL file not found: {self.url_file}")
            return []
        except Exception as e:
            print(f"Error reading URL file {self.url_file}: {e}")
            return []

    async def _process_urls_batch(self, page: Page, urls: List[str]) -> None:
        """Process a batch of URLs automatically, capturing HTML for each."""
        total_urls = len(urls)
        
        for i, url in enumerate(urls, 1):
            try:
                print(f"\n[{i}/{total_urls}] 🌐 Visiting: {url}")
                
                # Navigate to the URL
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                # Wait a moment for any dynamic content to load
                await page.wait_for_timeout(2000)
                
                # Capture HTML content
                try:
                    content = await page.content()
                    url_obj = urlparse(url)
                    
                    # Create safe filename from URL
                    safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_').replace('&', '_').replace('=', '_')
                    if len(safe_url) > 100:
                        safe_url = safe_url[:100] + '_truncated'
                    
                    html_data = {
                        "url": url,
                        "title": await page.title(),
                        "html_content": SecurityFilter.redact_sensitive_data(content),
                        "timestamp": datetime.now().isoformat(),
                        "content_length": len(content),
                        "filename": f"{i:03d}_{safe_url}.html",
                        "batch_index": i,
                        "total_batch": total_urls
                    }
                    
                    self.captured_html.append(html_data)
                    self.html_count += 1
                    
                    print(f"     ✅ HTML captured ({len(content):,} chars) - {await page.title()}")
                    
                except Exception as e:
                    print(f"     ❌ Failed to capture HTML: {e}")
                    
            except Exception as e:
                print(f"     ❌ Failed to visit URL: {e}")
                
            # Small delay between requests to be respectful
            if i < total_urls:
                await page.wait_for_timeout(1000)
        
        print(f"\n✅ Batch processing complete! Captured HTML from {self.html_count} pages.")

    def _should_capture_request(self, url: str) -> bool:
        """Determine if request should be captured based on patterns."""
        # Security: Check blocked domains first
        if SecurityFilter.is_domain_blocked(url):
            print(f"[SECURITY] Blocked domain: {url}", file=sys.stderr)
            return False

        # Strict mode: only allow explicitly allowed domains
        if self.security_mode == "strict" and self.allowed_domains:
            hostname = urlparse(url).hostname
            if not hostname:
                return False

            hostname_lower = hostname.lower()
            allowed = False
            for domain in self.allowed_domains:
                if domain.startswith("*."):
                    suffix = domain[2:]
                    if hostname_lower.endswith(suffix):
                        allowed = True
                        break
                elif hostname_lower == domain or hostname_lower.endswith(f".{domain}"):
                    allowed = True
                    break

            if not allowed:
                return False

        # If no patterns specified, capture all (within security constraints)
        if not self.url_patterns:
            return True

        # Check if URL matches any pattern
        return any(pattern.search(url) for pattern in self.url_patterns)

    async def _handle_request(self, request: Request) -> None:
        """Handle request event."""
        self.request_count += 1

        if not self._should_capture_request(request.url):
            return

        # Create request data
        request_data = {
            "id": f"{datetime.now().timestamp()}_{self.request_count}",
            "url": request.url[: SecurityFilter.MAX_URL_LENGTH],
            "method": request.method,
            "timestamp": datetime.now().isoformat(),
            "start_time": datetime.now().timestamp(),  # Track start time for duration
            "headers": SecurityFilter.sanitize_headers(dict(request.headers)),
            "post_data": None,
            "resource_type": request.resource_type,
        }

        # Capture request body if available
        try:
            post_data = request.post_data
            if post_data:
                request_data["post_data"] = SecurityFilter.redact_sensitive_data(
                    SecurityFilter.limit_data_size(post_data)
                )
        except Exception as e:
            request_data["post_data_error"] = str(e)

        # Store for later completion when response arrives
        request._capture_data = request_data  # type: ignore

    async def _handle_response(self, response: Response) -> None:
        """Handle response event."""
        request = response.request

        # Check if we captured this request
        if not hasattr(request, "_capture_data"):
            return

        request_data = request._capture_data  # type: ignore

        # Calculate duration
        end_time = datetime.now().timestamp()
        duration_ms = int((end_time - request_data.get("start_time", end_time)) * 1000)

        # Add response data
        request_data.update(
            {
                "status": response.status,
                "status_text": response.status_text,
                "response_headers": SecurityFilter.sanitize_headers(
                    dict(response.headers)
                ),
                "response_body": None,
                "duration": duration_ms,  # Duration in milliseconds
                "completed": True,
            }
        )

        # Remove temporary start_time field
        request_data.pop("start_time", None)

        # Try to capture response body
        try:
            content_type = response.headers.get("content-type", "")

            # Only capture text-based responses
            if any(
                t in content_type.lower()
                for t in ["json", "xml", "text", "javascript", "html"]
            ):
                body = await response.text()
                request_data["response_body"] = SecurityFilter.redact_sensitive_data(
                    SecurityFilter.limit_data_size(body)
                )
            else:
                request_data["response_body"] = f"[Binary content: {content_type}]"

        except Exception as e:
            request_data["response_body_error"] = str(e)

        # Add timing info
        request_data["timing"] = response.request.timing

        # Add security metadata
        request_data["security_metadata"] = {
            "redacted": True,
            "size_limited": True,
            "captured_at": datetime.now().isoformat(),
        }

        # Add to captured requests
        self.captured_requests.append(request_data)

        # Print progress
        print(
            f"[{len(self.captured_requests)}] {request_data['method']} "
            f"{request_data['status']} ({request_data['duration']}ms) "
            f"{request_data['url'][:70]}"
        )

    async def _handle_request_failed(self, request: Request) -> None:
        """Handle failed request event."""
        # Check if we captured this request
        if not hasattr(request, "_capture_data"):
            return

        request_data = request._capture_data  # type: ignore

        # Calculate duration
        end_time = datetime.now().timestamp()
        duration_ms = int((end_time - request_data.get("start_time", end_time)) * 1000)

        # Mark as failed
        request_data.update(
            {
                "error": request.failure if request.failure else "Network error",
                "duration": duration_ms,
                "completed": False,
                "status": 0,
                "status_text": "Failed",
            }
        )

        # Remove temporary start_time field
        request_data.pop("start_time", None)

        # Add security metadata
        request_data["security_metadata"] = {
            "redacted": True,
            "size_limited": True,
            "captured_at": datetime.now().isoformat(),
        }

        # Add to captured requests
        self.captured_requests.append(request_data)

        # Print progress
        print(
            f"[{len(self.captured_requests)}] {request_data['method']} "
            f"FAILED ({request_data['duration']}ms) "
            f"{request_data['url'][:70]}"
        )

    async def _capture_page_html(self, page: Page) -> None:
        """Capture the current page HTML if HTML capture is enabled."""
        if not self.capture_html:
            return

        try:
            self.html_count += 1
            
            # Get page content
            html_content = await page.content()
            url = page.url
            
            # Create HTML capture data
            html_data = {
                "id": f"{datetime.now().timestamp()}_{self.html_count}",
                "url": url,
                "timestamp": datetime.now().isoformat(),
                "title": await page.title(),
                "html_content": SecurityFilter.redact_sensitive_data(
                    SecurityFilter.limit_data_size(html_content)
                ),
                "content_length": len(html_content),
            }

            self.captured_html.append(html_data)
            
            print(f"[HTML-{len(self.captured_html)}] Captured page: {url}")
            
        except Exception as e:
            print(f"Warning: Failed to capture HTML for {page.url}: {e}")

    async def _capture_final_html(self, page: Page) -> None:
        """Capture the final HTML content after user interaction."""
        if not self.capture_html:
            return
            
        try:
            await self._capture_page_html(page)
            print("📄 Final HTML captured successfully")
        except Exception as e:
            print(f"Warning: Failed to capture final HTML: {e}")

    async def _setup_keyboard_listeners(self, page: Page) -> None:
        """Setup keyboard listeners for manual HTML capture."""
        if not self.capture_html:
            return
            
        # Add a simple marker to the page to show the hotkey is available
        await page.add_init_script("""
        console.log("📄 HTML Capture: Press Ctrl+Shift+H to capture current page");
        
        // Add visual indicator
        const indicator = document.createElement('div');
        indicator.style.cssText = `
            position: fixed;
            top: 10px;
            right: 10px;
            background: #007cba;
            color: white;
            padding: 8px 12px;
            border-radius: 4px;
            font-family: Arial, sans-serif;
            font-size: 12px;
            z-index: 10000;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        `;
        indicator.textContent = '📄 Ctrl+Shift+H to capture HTML';
        document.body.appendChild(indicator);
        
        // Fade out after 3 seconds
        setTimeout(() => {
            indicator.style.transition = 'opacity 1s';
            indicator.style.opacity = '0';
            setTimeout(() => indicator.remove(), 1000);
        }, 3000);
        """)

    async def _monitor_manual_capture(self, page: Page) -> None:
        """Monitor for manual HTML capture requests via keyboard shortcut."""
        print("🎯 Monitoring for Ctrl+Shift+H keyboard shortcut...")
        
        # Set up keyboard event listener using Playwright's approach
        while True:
            try:
                # Use page.evaluate to check for keyboard events
                await asyncio.sleep(0.1)  # Check more frequently
                
                # Check if Ctrl+Shift+H was pressed by monitoring document events
                capture_requested = await page.evaluate("""
                () => {
                    // Create a flag if it doesn't exist
                    if (!window._captureRequested) {
                        window._captureRequested = false;
                        
                        // Set up the keyboard listener
                        document.addEventListener('keydown', function(e) {
                            if (e.ctrlKey && e.shiftKey && e.code === 'KeyH') {
                                e.preventDefault();
                                window._captureRequested = true;
                                console.log('📄 HTML capture requested!');
                            }
                        });
                    }
                    
                    // Check and reset the flag
                    const requested = window._captureRequested;
                    window._captureRequested = false;
                    return requested;
                }
                """)
                
                if capture_requested:
                    print("🎯 HTML capture requested via Ctrl+Shift+H")
                    await self._capture_page_html(page)
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Warning: Error in manual capture monitor: {e}")
                await asyncio.sleep(1)  # Wait longer on error

    async def _setup_page(self, page: Page) -> None:
        """Setup page event listeners."""
        # Only setup network request listeners if not in html_only mode
        if not self.html_only:
            page.on("request", self._handle_request)
            page.on("response", self._handle_response)
            page.on("requestfailed", self._handle_request_failed)
        
        # Store page reference and setup HTML capture
        if self.capture_html:
            self._current_page = page
            if not self.html_only:  # Only setup keyboard listeners if not in batch mode
                await self._setup_keyboard_listeners(page)

    def _save_results(self) -> None:
        """Save captured requests to JSON file."""
        output_path = Path(self.output_file)

        # In html_only mode, focus on HTML files and minimal JSON
        if self.html_only and self.capture_html:
            # Save minimal JSON with just metadata and HTML data
            data = {
                "metadata": {
                    "captured_at": datetime.now().isoformat(),
                    "total_html_pages": len(self.captured_html),
                    "html_only_mode": True,
                    "url_file": self.url_file,
                },
                "html_pages": self.captured_html,
            }
            
            with output_path.open("w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            print(f"\n✅ HTML-only mode: Saved {len(self.captured_html)} HTML pages to {output_path}")
        else:
            # Regular mode with full network request capture
            data = {
                "metadata": {
                    "captured_at": datetime.now().isoformat(),
                    "total_requests": len(self.captured_requests),
                    "total_html_pages": len(self.captured_html) if self.capture_html else 0,
                    "url_patterns": [p.pattern for p in self.url_patterns],
                    "security_mode": self.security_mode,
                    "start_url": self.start_url,
                    "html_capture_enabled": self.capture_html,
                },
                "requests": self.captured_requests,
            }

            # Add HTML data if capture was enabled
            if self.capture_html:
                data["html_pages"] = self.captured_html

            with output_path.open("w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            print(f"\n✅ Saved {len(self.captured_requests)} requests to {output_path}")
            if self.capture_html:
                print(f"✅ Saved {len(self.captured_html)} HTML pages to {output_path}")
        
        # Save HTML content to separate files for easier access (both modes)
        if self.capture_html and len(self.captured_html) > 0:
            html_dir = output_path.parent / f"{output_path.stem}_html"
            html_dir.mkdir(exist_ok=True)
            
            for i, html_data in enumerate(self.captured_html):
                # Create safe filename from URL
                safe_url = re.sub(r'[^\w\-_.]', '_', html_data['url'])
                html_file = html_dir / f"{i+1:03d}_{safe_url[:50]}.html"
                
                with html_file.open("w", encoding="utf-8") as f:
                    f.write(html_data["html_content"])
                    
            print(f"✅ HTML files saved to directory: {html_dir}")

    async def run(self) -> None:
        """Run the network capture session."""
        print("🌐 Starting Network Capture Tool")
        print(f"Security Mode: {self.security_mode}")
        print(f"URL Patterns: {[p.pattern for p in self.url_patterns] or 'None (capture all)'}")
        print(f"Output File: {self.output_file}")
        print(f"Headless: {self.headless}")
        print(f"HTML Capture: {self.capture_html}")

        if self.start_url:
            print(f"Start URL: {self.start_url}")
            
        if self.url_file:
            print(f"URL File: {self.url_file}")

        print("\n" + "=" * 80)
        print("⚠️  IMPORTANT: Terms of Service Compliance")
        print("=" * 80)
        print("By using this tool, you agree to:")
        print("  • Only capture data from sites you own or have permission to test")
        print("  • Respect website terms of service and robots.txt")
        print("  • Comply with applicable laws (CFAA, GDPR, etc.)")
        print("  • Use captured data responsibly and ethically")
        print("")
        print("This tool is intended for:")
        print("  ✓ Debugging your own applications")
        print("  ✓ Authorized testing and development")
        print("  ✓ Research with proper authorization")
        print("")
        print("NOT for:")
        print("  ✗ Unauthorized data scraping")
        print("  ✗ Violating site terms of service")
        print("  ✗ Collecting data without permission")
        print("=" * 80)
        print("")
        print("Browser will launch. Browse websites to capture network requests.")
        if self.capture_html:
            print("📄 HTML Capture Controls:")
            print("   • Press Ctrl+Shift+H to capture current page HTML anytime")
            print("   • Perfect for pagination - capture each page individually")
            print("   • Scroll and wait for dynamic content before capturing")
            print("   • Final page will also be captured when browser closes")
        print("Close the browser when done to save results.")
        print("=" * 80 + "\n")

        async with async_playwright() as p:
            # Launch with window size (only used when not headless)
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--start-maximized',  # Start maximized
                ] if not self.headless else []
            )

            # No fixed viewport - allows window to be resizable
            context = await browser.new_context(
                ignore_https_errors=False,
                no_viewport=True,  # Allows browser window to be resizable
            )

            page = await context.new_page()
            await self._setup_page(page)

            # Check if we should process URL file automatically
            if self.url_file and self.capture_html:
                urls = self._load_urls_from_file()
                if urls:
                    print(f"\n📋 Processing {len(urls)} URLs from file: {self.url_file}")
                    await self._process_urls_batch(page, urls)
            else:
                # Navigate to start URL if provided
                if self.start_url:
                    try:
                        await page.goto(self.start_url, wait_until="domcontentloaded")
                    except Exception as e:
                        print(f"Warning: Failed to navigate to {self.start_url}: {e}")

                # Start background task for manual HTML capture if enabled
                capture_task = None
                if self.capture_html:
                    capture_task = asyncio.create_task(self._monitor_manual_capture(page))

                # Wait for user to close browser
                try:
                    await page.wait_for_event("close", timeout=0)
                except Exception:
                    pass
                finally:
                    if capture_task:
                        capture_task.cancel()
                        try:
                            await capture_task
                        except asyncio.CancelledError:
                            pass

                # Capture final HTML before closing if enabled
                if self.capture_html and self._current_page and not self._current_page.is_closed():
                    print("\n📄 Capturing final HTML content...")
                    await self._capture_final_html(self._current_page)

            await context.close()
            await browser.close()

        # Save results
        self._save_results()


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Capture network requests from a Playwright browser session",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Capture all network requests
  network-capture

  # Capture GraphQL requests only
  network-capture -p "/graphql" -p "opname="

  # Capture network requests and HTML content
  network-capture --capture-html

  # Capture HTML from a list of URLs in a file (automated)
  network-capture --capture-html --url-file product-urls.txt

  # Capture HTML from URLs file in headless mode
  network-capture --capture-html --url-file urls.txt --headless

  # Capture from specific domain with strict security
  network-capture -p "api.example.com" --security-mode strict --allowed-domain example.com

  # Start at a specific URL and capture HTML
  network-capture -u "https://www.example.com" -p "/api/" --capture-html

  # Capture HTML for pagination (use Ctrl+Shift+H for each page)
  network-capture --capture-html -u "https://example.com/products?page=1"

  # Run in headless mode
  network-capture --headless -p "/api/"
        """,
    )

    parser.add_argument(
        "-p",
        "--pattern",
        action="append",
        dest="patterns",
        help="URL pattern to capture (regex). Can be specified multiple times. "
        "If not specified, captures all requests (within security constraints).",
    )

    parser.add_argument(
        "-u",
        "--url",
        help="Starting URL to navigate to when browser opens",
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Output JSON file path (default: network-capture-TIMESTAMP.json)",
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode (no visible window)",
    )

    parser.add_argument(
        "--security-mode",
        choices=["strict", "moderate", "permissive"],
        default="moderate",
        help="Security mode: strict (allowlist only), moderate (blocklist), "
        "permissive (minimal filtering). Default: moderate",
    )

    parser.add_argument(
        "--allowed-domain",
        action="append",
        dest="allowed_domains",
        help="Allowed domain in strict mode (can be specified multiple times). "
        "Supports wildcards like *.example.com",
    )

    parser.add_argument(
        "--capture-html",
        action="store_true",
        help="Capture HTML content of visited pages. Use Ctrl+Shift+H to capture "
        "current page HTML during browsing (perfect for pagination). Also captures "
        "final page when browser closes. Creates HTML data in JSON output.",
    )

    parser.add_argument(
        "--url-file",
        help="Path to a text file containing URLs to visit and capture HTML from. "
        "Each URL should be on a separate line. Requires --capture-html to be enabled. "
        "Automatically visits each URL and captures HTML content.",
    )

    parser.add_argument(
        "--html-only",
        action="store_true",
        help="Only capture HTML content, skip network request logging. "
        "Makes processing faster when you only need HTML files. "
        "Requires --capture-html to be enabled.",
    )

    return parser


def main() -> None:
    """Main entry point for the network-capture command-line tool."""
    parser = create_parser()
    args = parser.parse_args()

    # Validate arguments
    if args.security_mode == "strict" and not args.allowed_domains:
        print(
            "Warning: Strict mode requires --allowed-domain to be specified. "
            "No requests will be captured.",
            file=sys.stderr,
        )
    
    if args.url_file and not args.capture_html:
        print(
            "Error: --url-file requires --capture-html to be enabled.",
            file=sys.stderr,
        )
        sys.exit(1)
    
    if args.html_only and not args.capture_html:
        print(
            "Error: --html-only requires --capture-html to be enabled.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Create and run capture
    capture = NetworkCapture(
        url_patterns=args.patterns,
        allowed_domains=args.allowed_domains,
        start_url=args.url,
        output_file=args.output,
        headless=args.headless,
        security_mode=args.security_mode,
        capture_html=args.capture_html,
        url_file=args.url_file,
        html_only=args.html_only,
    )

    try:
        asyncio.run(capture.run())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user. Saving captured requests...")
        capture._save_results()
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
