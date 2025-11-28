#!/usr/bin/env python3
"""
Rate Limit Checker - Core module.

This module provides functionality to test websites for rate limiting by sending
multiple requests and analyzing the responses for rate limiting indicators.
"""

import argparse
import sys
import time
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from urllib.parse import urlparse

import requests

# ANSI color codes for terminal output
class Colors:
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BOLD = '\033[1m'
    END = '\033[0m'  # Reset to default

# Optional Selenium imports
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.common.exceptions import WebDriverException, TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False


def validate_url(url: str) -> str:
    """
    Validate and normalize URL format.
    
    Args:
        url: Input URL string
        
    Returns:
        str: Validated and normalized URL
        
    Raises:
        ValueError: If URL format is invalid
    """
    if not url.strip():
        raise ValueError("URL cannot be empty")
    
    # Add scheme if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Parse to validate
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            raise ValueError("Invalid URL format")
    except Exception as e:
        raise ValueError(f"Invalid URL format: {e}")
    
    return url


def check_rate_limits(
    url: str,
    num_requests: int = 50,
    delay: float = 0.1,
    timeout: int = 10,
    user_agent: Optional[str] = None,
    verbose: bool = True,
    stop_on_rate_limit: bool = True
) -> Dict[str, Any]:
    """
    Test a website for rate limiting by sending multiple requests.
    
    Args:
        url: Target website URL
        num_requests: Number of requests to send (default: 50)
        delay: Delay between requests in seconds (default: 0.1)
        timeout: Request timeout in seconds (default: 10)
        user_agent: Custom User-Agent string (optional)
        verbose: Whether to print progress (default: True)
        stop_on_rate_limit: Whether to stop immediately when rate limiting is detected (default: True)
    
    Returns:
        dict: Summary of results including rate limit detection
        
    Raises:
        ValueError: If input parameters are invalid
        requests.exceptions.RequestException: If initial connection fails
    """
    # Validate inputs
    url = validate_url(url)
    
    if num_requests <= 0:
        raise ValueError("Number of requests must be positive")
    if delay < 0:
        raise ValueError("Delay cannot be negative")
    if timeout <= 0:
        raise ValueError("Timeout must be positive")
    
    if verbose:
        print(f"Testing rate limits for: {url}")
        print(f"Sending {num_requests} requests with {delay}s delay...\n")
    
    results = {
        'url': url,
        'status_codes': defaultdict(int),
        'response_times': [],
        'rate_limited': False,
        'rate_limit_headers': {},
        'throttling_detected': False,  # Soft rate limiting (429 with Retry-After)
        'blocking_detected': False,    # Hard blocking (503, 509, or no Retry-After)
        'rate_limit_severity': 'none',  # 'none', 'throttling', 'blocking'
        'total_requests': num_requests,
        'successful_requests': 0,
        'failed_requests': 0,
        'timeout_requests': 0,
        'start_time': datetime.now().isoformat(),
        'end_time': None,
        'total_duration': 0.0,
        'avg_response_time': 0.0
    }
    
    # Setup session with headers
    session = requests.Session()
    default_user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    session.headers.update({
        'User-Agent': user_agent or default_user_agent,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    })
    
    # Test initial connectivity
    try:
        test_response = session.get(url, timeout=timeout)
        if verbose:
            print(f"✓ Initial connection successful (Status: {test_response.status_code})")
    except requests.exceptions.RequestException as e:
        raise requests.exceptions.RequestException(f"Initial connection failed: {e}")
    
    start_time = time.time()
    
    for i in range(num_requests):
        try:
            req_start = time.time()
            response = session.get(url, timeout=timeout)
            req_time = time.time() - req_start
            
            results['status_codes'][response.status_code] += 1
            results['response_times'].append(req_time)
            
            # Enhanced rate limiting detection with throttling vs blocking distinction
            if response.status_code == 429:
                results['rate_limited'] = True
                # Check for throttling vs blocking indicators
                retry_after = response.headers.get('Retry-After')
                if retry_after:
                    results['throttling_detected'] = True
                    results['rate_limit_severity'] = 'throttling'
                    if verbose:
                        print(f"🐌 Request {i+1}: Throttling detected! Status 429 (Retry-After: {retry_after}s)")
                else:
                    results['blocking_detected'] = True
                    results['rate_limit_severity'] = 'blocking'
                    if verbose:
                        print(f"⚠️  Request {i+1}: Rate blocking detected! Status 429 (no Retry-After)")
                
                # Stop immediately if rate limiting detected and stop_on_rate_limit is True
                if stop_on_rate_limit:
                    severity = "throttling" if retry_after else "blocking"
                    if verbose:
                        print(f"🛑 Stopping early to avoid potential IP {severity} escalation (sent {i+1}/{num_requests} requests)")
                    results['total_requests'] = i + 1  # Update to actual number sent
                    break
                    
            elif response.status_code in [403, 503, 509]:
                results['rate_limited'] = True
                results['blocking_detected'] = True
                results['rate_limit_severity'] = 'blocking'
                if verbose:
                    print(f"🚫 Request {i+1}: Hard blocking detected! Status {response.status_code}")
                
                # Stop immediately if rate limiting detected and stop_on_rate_limit is True
                if stop_on_rate_limit:
                    if verbose:
                        print(f"🛑 Stopping early to avoid potential IP blocking (sent {i+1}/{num_requests} requests)")
                    results['total_requests'] = i + 1  # Update to actual number sent
                    break
                    
            elif response.status_code == 200:
                results['successful_requests'] += 1
                if verbose and (i + 1) % 10 == 0:
                    print(f"✓ Request {i+1}: Success (200) - {req_time:.3f}s")
            else:
                if verbose:
                    print(f"⚠️  Request {i+1}: Status {response.status_code}")
            
            # Capture rate limit headers (common ones)
            rate_limit_header_keys = [
                'X-RateLimit-Limit', 'X-RateLimit-Remaining', 'X-RateLimit-Reset',
                'RateLimit-Limit', 'RateLimit-Remaining', 'RateLimit-Reset',
                'X-Rate-Limit-Limit', 'X-Rate-Limit-Remaining', 'X-Rate-Limit-Reset',
                'Retry-After', 'X-Retry-After'
            ]
            
            for header in rate_limit_header_keys:
                if header in response.headers and not results['rate_limit_headers'].get(header):
                    results['rate_limit_headers'][header] = response.headers[header]
            
        except requests.exceptions.Timeout:
            results['failed_requests'] += 1
            results['timeout_requests'] += 1
            if verbose:
                print(f"✗ Request {i+1}: Timeout")
        except requests.exceptions.RequestException as e:
            results['failed_requests'] += 1
            if verbose:
                print(f"✗ Request {i+1}: Error - {str(e)[:50]}")
        
        # Sleep between requests
        if i < num_requests - 1:  # Don't sleep after the last request
            time.sleep(delay)
    
    # Finalize results
    total_time = time.time() - start_time
    results['total_duration'] = total_time
    results['end_time'] = datetime.now().isoformat()
    
    # Calculate statistics
    if results['response_times']:
        results['avg_response_time'] = sum(results['response_times']) / len(results['response_times'])
    
    if verbose:
        print_summary(results)
    
    return results


def check_rate_limits_browser(
    url: str,
    num_requests: int = 50,
    delay: float = 0.1,
    timeout: int = 10,
    headless: bool = True,
    verbose: bool = True,
    stop_on_rate_limit: bool = True
) -> Dict[str, Any]:
    """
    Test a website for rate limiting using Selenium WebDriver.
    
    Args:
        url: Target website URL
        num_requests: Number of requests to send
        delay: Delay between requests in seconds
        timeout: Page load timeout in seconds
        headless: Whether to run browser in headless mode
        verbose: Whether to print progress
        stop_on_rate_limit: Whether to stop immediately when rate limiting is detected
    
    Returns:
        dict: Summary of results including browser-specific rate limit detection
    """
    if not SELENIUM_AVAILABLE:
        raise ImportError("Selenium not installed. Install with: pip install selenium")
    
    # Validate inputs
    url = validate_url(url)
    
    if num_requests <= 0:
        raise ValueError("Number of requests must be positive")
    if delay < 0:
        raise ValueError("Delay cannot be negative")
    if timeout <= 0:
        raise ValueError("Timeout must be positive")
    
    if verbose:
        print(f"Testing rate limits with browser for: {url}")
        print(f"Sending {num_requests} requests with {delay}s delay...\n")
    
    results = {
        'url': url,
        'method': 'browser',
        'status_codes': defaultdict(int),
        'response_times': [],
        'rate_limited': False,
        'throttling_detected': False,  # Soft browser-based throttling
        'blocking_detected': False,    # Hard browser-based blocking
        'rate_limit_severity': 'none',  # 'none', 'throttling', 'blocking'
        'captcha_detected': False,
        'javascript_challenges': False,
        'blocked_indicators': [],
        'total_requests': num_requests,
        'successful_requests': 0,
        'failed_requests': 0,
        'timeout_requests': 0,
        'start_time': datetime.now().isoformat(),
        'end_time': None,
        'total_duration': 0.0,
        'avg_response_time': 0.0
    }
    
    # Setup Chrome options
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    driver = None
    try:
        # Initialize WebDriver
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(timeout)
        
        start_time = time.time()
        
        for i in range(num_requests):
            try:
                req_start = time.time()
                driver.get(url)
                req_time = time.time() - req_start
                
                results['response_times'].append(req_time)
                
                # Get page title and check for blocking indicators
                page_title = driver.title.lower()
                page_source = driver.page_source.lower()
                current_url = driver.current_url.lower()
                
                # Enhanced browser-based detection focusing on actual blocking behavior
                is_blocking_detected = False
                blocking_reasons = []
                
                # 1. Check HTTP status code (most reliable indicator)
                status_code = driver.execute_script("return document.readyState === 'complete' ? 200 : 0")
                
                # 2. Check for redirects to challenge/blocking pages
                if current_url != url.lower() and any(redirect_term in current_url for redirect_term in 
                    ['challenge', 'blocked', 'captcha', 'security', 'bot-detection', 'access-denied']):
                    is_blocking_detected = True
                    blocking_reasons.append("redirect_to_challenge_page")
                
                # 3. Check page title for explicit blocking messages (high confidence)
                blocking_title_patterns = [
                    'access denied', 'blocked', 'forbidden', 'captcha', 
                    'security check', 'verify you are human', 'bot detected',
                    'too many requests', 'rate limit exceeded'
                ]
                
                for pattern in blocking_title_patterns:
                    if pattern in page_title and len(page_title.strip()) < 100:  # Short titles more likely to be blocking pages
                        is_blocking_detected = True
                        blocking_reasons.append(f"blocking_title: {pattern}")
                        if 'captcha' in pattern:
                            results['captcha_detected'] = True
                        break
                
                # 4. Check content length (blocking pages are often very short)
                content_length = len(page_source)
                if content_length < 2000:  # Very short pages might be blocking pages
                    # Look for specific blocking page structures in short pages
                    if any(term in page_source[:500] for term in ['captcha', 'blocked', 'access denied', 'security check']):
                        is_blocking_detected = True
                        blocking_reasons.append("short_page_with_blocking_content")
                
                # 5. Check for specific blocking page DOM structures
                try:
                    # Common CAPTCHA/blocking elements
                    captcha_elements = driver.find_elements(By.XPATH, "//*[contains(@class, 'captcha') or contains(@id, 'captcha') or contains(@class, 'challenge')]")
                    if captcha_elements and len(captcha_elements) > 0:
                        is_blocking_detected = True
                        blocking_reasons.append("captcha_elements_present")
                        results['captcha_detected'] = True
                    
                    # Check for Cloudflare challenge
                    cf_elements = driver.find_elements(By.XPATH, "//*[contains(@class, 'cf-') or contains(text(), 'Cloudflare')]")
                    if cf_elements and 'checking your browser' in page_source.lower():
                        is_blocking_detected = True
                        blocking_reasons.append("cloudflare_challenge")
                        results['javascript_challenges'] = True
                        
                except Exception:
                    pass  # DOM queries might fail, continue with other checks
                
                # 6. Check for JavaScript challenges (like Cloudflare "Checking your browser")
                js_challenge_indicators = [
                    'checking your browser', 'javascript is required', 'enable javascript',
                    'browser check', 'loading...', 'please wait'
                ]
                
                if any(indicator in page_source[:1000].lower() for indicator in js_challenge_indicators):
                    # Only flag as blocking if this appears to be the main content, not just a fallback message
                    main_content_length = len(page_source)
                    if main_content_length < 5000:  # Likely a challenge page if very short
                        is_blocking_detected = True
                        blocking_reasons.append("javascript_challenge")
                        results['javascript_challenges'] = True
                
                # Only flag as rate limited if we have strong evidence
                if is_blocking_detected:
                    results['rate_limited'] = True
                    results['blocking_detected'] = True
                    results['rate_limit_severity'] = 'blocking'
                    results['blocked_indicators'].extend(blocking_reasons)
                    
                    if verbose:
                        print(f"� Request {i+1}: Blocking detected - {', '.join(blocking_reasons)}")
                    
                    # Stop immediately if rate limiting detected and stop_on_rate_limit is True
                    if stop_on_rate_limit:
                        if verbose:
                            print(f"🛑 Stopping early to avoid blocking escalation (sent {i+1}/{num_requests} requests)")
                        results['total_requests'] = i + 1
                        break
                else:
                    results['successful_requests'] += 1
                    if verbose and (i + 1) % 10 == 0:
                        print(f"✓ Request {i+1}: Success - {req_time:.3f}s")
                
                # Check for JavaScript challenges (like Cloudflare)
                if 'checking your browser' in page_source or 'javascript is required' in page_source:
                    results['javascript_challenges'] = True
                    results['rate_limited'] = True
                    if verbose:
                        print(f"⚠️  Request {i+1}: JavaScript challenge detected")
                    
                    # Stop immediately if rate limiting detected and stop_on_rate_limit is True
                    if stop_on_rate_limit:
                        if verbose:
                            print(f"🛑 Stopping early due to JavaScript challenge (sent {i+1}/{num_requests} requests)")
                        results['total_requests'] = i + 1
                        break
                
            except TimeoutException:
                results['failed_requests'] += 1
                results['timeout_requests'] += 1
                if verbose:
                    print(f"✗ Request {i+1}: Timeout")
            except WebDriverException as e:
                results['failed_requests'] += 1
                if verbose:
                    print(f"✗ Request {i+1}: Browser error - {str(e)[:50]}")
            
            # Sleep between requests (only if not the last request and not stopping early)
            if i < num_requests - 1 and not results['rate_limited']:
                time.sleep(delay)
        
        # Finalize results
        total_time = time.time() - start_time
        results['total_duration'] = total_time
        results['end_time'] = datetime.now().isoformat()
        
        # Calculate statistics
        if results['response_times']:
            results['avg_response_time'] = sum(results['response_times']) / len(results['response_times'])
        
        if verbose:
            print_browser_summary(results)
        
    finally:
        if driver:
            driver.quit()
    
    return results


def print_browser_summary(results: Dict[str, Any]) -> None:
    """Print a formatted summary of browser-based rate limit test results."""
    print("\n" + "="*60)
    print("BROWSER-BASED RATE LIMIT TEST SUMMARY")
    print("="*60)
    print(f"URL: {results['url']}")
    print(f"Method: Browser (Selenium)")
    print(f"Total requests sent: {results['total_requests']}")
    print(f"Total time: {results['total_duration']:.2f}s")
    print(f"Successful requests: {results['successful_requests']}")
    print(f"Failed requests: {results['failed_requests']}")
    print(f"Timeout requests: {results['timeout_requests']}")
    
    if results['avg_response_time'] > 0:
        print(f"Average response time: {results['avg_response_time']:.3f}s")
        
        # Response time analysis
        response_times = results['response_times']
        if response_times:
            min_time = min(response_times)
            max_time = max(response_times)
            print(f"Response time range: {min_time:.3f}s - {max_time:.3f}s")
    
    if results['blocked_indicators']:
        print("\nBlocking Evidence Found:")
        for indicator in set(results['blocked_indicators']):
            # Make the technical indicators more user-friendly
            if indicator.startswith("blocking_title:"):
                print(f"  • Page title indicates blocking: {indicator.split(':', 1)[1].strip()}")
            elif indicator == "redirect_to_challenge_page":
                print(f"  • Redirected to challenge/blocking page")
            elif indicator == "captcha_elements_present":
                print(f"  • CAPTCHA elements detected in page DOM")
            elif indicator == "cloudflare_challenge":
                print(f"  • Cloudflare browser challenge detected")
            elif indicator == "javascript_challenge":
                print(f"  • JavaScript challenge page detected")
            elif indicator == "short_page_with_blocking_content":
                print(f"  • Short page with blocking content detected")
            else:
                print(f"  • {indicator}")
    
    print("\n" + "="*60)
    if results['rate_limited']:
        if results['throttling_detected'] and results['blocking_detected']:
            print("⚠️  BROWSER: BOTH THROTTLING AND BLOCKING DETECTED!")
            print("🐌 Browser throttling: Temporary rate limits detected")
            print("🚫 Browser blocking: Hard blocking or bot detection active")
        elif results['throttling_detected']:
            print("🐌 BROWSER THROTTLING DETECTED!")
            print("The website is temporarily limiting browser requests.")
        elif results['blocking_detected']:
            print("🚫 BROWSER BLOCKING DETECTED!")
            print("The website is actively blocking browser requests.")
        else:
            print("⚠️  BROWSER-BASED RATE LIMITING DETECTED!")
            
        # Enhanced detection details
        if results['captcha_detected']:
            print("🤖 CAPTCHA challenges detected - strong anti-bot protection")
        if results['javascript_challenges']:
            print("⚡ JavaScript challenges detected - likely Cloudflare or similar")
            
    else:
        print("✓ No browser-based rate limiting detected in this test.")
        print("Note: Limits may exist at higher request volumes or different conditions.")
    print("="*60)


def print_summary(results: Dict[str, Any]) -> None:
    """Print a formatted summary of rate limit test results."""
    print("\n" + "="*60)
    print("RATE LIMIT TEST SUMMARY")
    print("="*60)
    print(f"URL: {results['url']}")
    print(f"Total requests sent: {results['total_requests']}")
    print(f"Total time: {results['total_duration']:.2f}s")
    print(f"Successful requests (200): {results['successful_requests']}")
    print(f"Failed requests: {results['failed_requests']}")
    print(f"Timeout requests: {results['timeout_requests']}")
    
    print("\nStatus Code Distribution:")
    for code, count in sorted(results['status_codes'].items()):
        print(f"  {code}: {count} requests")
    
    if results['avg_response_time'] > 0:
        print(f"\nAverage response time: {results['avg_response_time']:.3f}s")
        
        # Response time analysis
        response_times = results['response_times']
        if response_times:
            min_time = min(response_times)
            max_time = max(response_times)
            print(f"Response time range: {min_time:.3f}s - {max_time:.3f}s")
    
    if results['rate_limit_headers']:
        print("\nRate Limit Headers Found:")
        for header, value in results['rate_limit_headers'].items():
            print(f"  {header}: {value}")
    
    print("\n" + "="*60)
    if results['rate_limited']:
        if results['throttling_detected'] and results['blocking_detected']:
            print("⚠️  BOTH THROTTLING AND BLOCKING DETECTED!")
            print("🐌 Throttling: Temporary rate limits with recovery guidance")
            print("🚫 Blocking: Hard limits or potential IP blocking")
        elif results['throttling_detected']:
            print("🐌 THROTTLING DETECTED!")
            print("The website is temporarily limiting request rate.")
            print("This indicates soft rate limiting with recovery possible.")
        elif results['blocking_detected']:
            print("🚫 BLOCKING DETECTED!")
            print("The website is actively blocking requests.")
            print("This indicates hard rate limiting or potential IP blocking.")
        else:
            print("⚠️  RATE LIMITING DETECTED!")
            print("The website is actively limiting requests.")
        
        # Provide specific status code context
        if 429 in results['status_codes']:
            print("Status 429 (Too Many Requests) indicates rate limiting.")
        if 403 in results['status_codes']:
            print("Status 403 (Forbidden) indicates access restrictions or rate limiting.")
        if 503 in results['status_codes']:
            print("Status 503 (Service Unavailable) indicates server overload or blocking.")
        if 509 in results['status_codes']:
            print("Status 509 (Bandwidth Limit Exceeded) indicates resource limits.")
            
    elif results['rate_limit_headers']:
        print("ℹ️  Rate limit headers present but no blocking detected yet.")
        print("The website has rate limits but you haven't hit them.")
    else:
        print("✓ No rate limiting detected in this test.")
        print("Note: Limits may exist at higher request volumes or different IPs.")
    print("="*60)


def main() -> None:
    """Command-line interface for the rate limit checker."""
    parser = argparse.ArgumentParser(
        description="Test websites for rate limiting behavior (runs both HTTP and browser tests by default)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Default (combined HTTP + browser testing):
    python -m rate_limit_checker.core https://example.com
    python -m rate_limit_checker.core example.com -n 100 -d 0.05
    
  HTTP-only testing:
    python -m rate_limit_checker.core https://example.com --http-only
    python -m rate_limit_checker.core https://api.example.com --http-only --timeout 30 --quiet
  
  Browser-only testing (requires selenium):
    python -m rate_limit_checker.core https://example.com --browser
    python -m rate_limit_checker.core https://example.com --browser --no-headless
    
  Explicit combined testing:
    python -m rate_limit_checker.core https://example.com --both
    python -m rate_limit_checker.core https://example.com --both --continue-on-limit
        """
    )
    
    parser.add_argument(
        "url",
        help="Target URL to test for rate limiting"
    )
    
    parser.add_argument(
        "-n", "--num-requests",
        type=int,
        default=50,
        help="Number of requests to send (default: 50)"
    )
    
    parser.add_argument(
        "-d", "--delay",
        type=float,
        default=0.1,
        help="Delay between requests in seconds (default: 0.1)"
    )
    
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=10,
        help="Request timeout in seconds (default: 10)"
    )
    
    parser.add_argument(
        "--user-agent",
        help="Custom User-Agent string"
    )
    
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output, only show final summary"
    )
    
    parser.add_argument(
        "--stop-on-limit",
        action="store_true",
        default=True,
        help="Stop immediately when rate limiting is detected to avoid IP blocking (default: True)"
    )
    
    parser.add_argument(
        "--continue-on-limit",
        dest="stop_on_limit", 
        action="store_false",
        help="Continue testing even after rate limiting is detected"
    )
    
    parser.add_argument(
        "--browser",
        action="store_true",
        help="Use browser-based testing only (requires Selenium and ChromeDriver)"
    )
    
    parser.add_argument(
        "--http-only",
        action="store_true", 
        help="Use HTTP-based testing only (overrides --both)"
    )
    
    parser.add_argument(
        "--both",
        action="store_true",
        default=True,
        help="Run both HTTP and browser-based tests (default: True)"
    )
    
    parser.add_argument(
        "--headless",
        action="store_true",
        default=True,
        help="Run browser in headless mode (default: True)"
    )
    
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="Run browser with visible window (overrides --headless)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="rate-limit-checker 1.0.0"
    )
    
    args = parser.parse_args()
    
    # Handle headless option logic
    headless = args.headless and not args.no_headless
    
    try:
        # Determine which tests to run
        # Priority: --http-only > --browser > --both (default)
        if args.http_only:
            run_http = True
            run_browser = False
        elif args.browser and not args.both:
            run_http = False
            run_browser = True
        else:  # --both is the default
            run_http = True
            run_browser = True
        
        if run_browser and not SELENIUM_AVAILABLE:
            # Display prominent error message for missing selenium
            error_msg = f"{Colors.RED}{Colors.BOLD}ERROR: Selenium not available!{Colors.END}"
            install_msg = f"{Colors.RED}Install with: pip install selenium{Colors.END}"
            fallback_msg = f"{Colors.YELLOW}Falling back to HTTP-only testing.{Colors.END}"
            
            print(error_msg, file=sys.stderr)
            print(install_msg, file=sys.stderr)
            print(fallback_msg, file=sys.stderr)
            print("", file=sys.stderr)  # Empty line for better visibility
            
            run_browser = False
            run_http = True
        
        results_http = None
        results_browser = None
        
        # Run HTTP-based test
        if run_http:
            if not args.quiet and args.both:
                print("Starting HTTP-based rate limit test...\n")
            
            results_http = check_rate_limits(
                url=args.url,
                num_requests=args.num_requests,
                delay=args.delay,
                timeout=args.timeout,
                user_agent=args.user_agent,
                verbose=not args.quiet,
                stop_on_rate_limit=args.stop_on_limit
            )
        
        # Run browser-based test
        if run_browser:
            if not args.quiet and args.both:
                print("\n" + "="*60)
                print("Starting browser-based rate limit test...\n")
            
            results_browser = check_rate_limits_browser(
                url=args.url,
                num_requests=args.num_requests,
                delay=args.delay,
                timeout=args.timeout,
                headless=headless,
                verbose=not args.quiet,
                stop_on_rate_limit=args.stop_on_limit
            )
        
        # Determine final result
        rate_limited = False
        if results_http:
            rate_limited = rate_limited or results_http['rate_limited']
        if results_browser:
            rate_limited = rate_limited or results_browser['rate_limited']
        
        # Print combined summary if both tests were run
        if args.both and not args.quiet:
            print("\n" + "="*60)
            print("COMBINED TEST SUMMARY")
            print("="*60)
            if results_http:
                print(f"HTTP Test: {'Rate Limited' if results_http['rate_limited'] else 'No Rate Limiting'}")
            if results_browser:
                print(f"Browser Test: {'Rate Limited' if results_browser['rate_limited'] else 'No Rate Limiting'}")
            print(f"Overall Result: {'RATE LIMITING DETECTED' if rate_limited else 'NO RATE LIMITING DETECTED'}")
            print("="*60)
        
        # Exit with appropriate code
        if rate_limited:
            sys.exit(1)  # Rate limiting detected
        else:
            sys.exit(0)  # No rate limiting detected
            
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    except requests.exceptions.RequestException as e:
        print(f"Connection error: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nTest interrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()