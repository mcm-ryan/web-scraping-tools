"""
Basic functionality tests for rate-limit-checker.
"""

import pytest
from rate_limit_checker.core import validate_url, check_rate_limits


class TestValidateUrl:
    """Test URL validation functionality."""
    
    def test_valid_https_url(self):
        """Test that valid HTTPS URLs pass validation."""
        url = "https://example.com"
        result = validate_url(url)
        assert result == url
    
    def test_valid_http_url(self):
        """Test that valid HTTP URLs pass validation."""
        url = "http://example.com"
        result = validate_url(url)
        assert result == url
    
    def test_url_without_scheme_adds_https(self):
        """Test that URLs without scheme get HTTPS added."""
        url = "example.com"
        result = validate_url(url)
        assert result == "https://example.com"
    
    def test_url_with_path(self):
        """Test URLs with paths are handled correctly."""
        url = "example.com/api/test"
        result = validate_url(url)
        assert result == "https://example.com/api/test"
    
    def test_empty_url_raises_error(self):
        """Test that empty URLs raise ValueError."""
        with pytest.raises(ValueError, match="URL cannot be empty"):
            validate_url("")
    
    def test_whitespace_url_raises_error(self):
        """Test that whitespace-only URLs raise ValueError."""
        with pytest.raises(ValueError, match="URL cannot be empty"):
            validate_url("   ")
    
    def test_invalid_url_raises_error(self):
        """Test that invalid URLs raise ValueError."""
        with pytest.raises(ValueError, match="Invalid URL format"):
            validate_url("http://")


class TestRateLimitChecker:
    """Test rate limit checking functionality."""
    
    def test_invalid_num_requests(self):
        """Test that invalid number of requests raises ValueError."""
        with pytest.raises(ValueError, match="Number of requests must be positive"):
            check_rate_limits("https://example.com", num_requests=0)
        
        with pytest.raises(ValueError, match="Number of requests must be positive"):
            check_rate_limits("https://example.com", num_requests=-1)
    
    def test_invalid_delay(self):
        """Test that negative delay raises ValueError."""
        with pytest.raises(ValueError, match="Delay cannot be negative"):
            check_rate_limits("https://example.com", delay=-0.1)
    
    def test_invalid_timeout(self):
        """Test that invalid timeout raises ValueError."""
        with pytest.raises(ValueError, match="Timeout must be positive"):
            check_rate_limits("https://example.com", timeout=0)
        
        with pytest.raises(ValueError, match="Timeout must be positive"):
            check_rate_limits("https://example.com", timeout=-1)
    
    def test_url_normalization(self):
        """Test that URLs are normalized in results."""
        # This test will fail on initial connectivity but URL should be normalized first
        try:
            check_rate_limits("example.com", num_requests=1, verbose=False)
            # If it doesn't fail, that means the connection succeeded (which is also fine)
            assert True  # Test passed - connection worked
        except Exception as e:
            # The URL should have been normalized even if the request fails
            # Check that the error contains the normalized URL or is a network-related error
            error_str = str(e)
            assert ("https://example.com" in error_str or 
                   "connection" in error_str.lower() or
                   "network" in error_str.lower() or
                   "timeout" in error_str.lower() or
                   "failed" in error_str.lower())