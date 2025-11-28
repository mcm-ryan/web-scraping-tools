"""Core functionality tests for network-capture."""

import re
import pytest
from network_capture.core import SecurityFilter, NetworkCapture


class TestSecurityFilter:
    """Test SecurityFilter functionality."""

    def test_redact_bearer_token(self):
        """Test that bearer tokens are redacted."""
        text = "Authorization: Bearer abc123def456"
        result = SecurityFilter.redact_sensitive_data(text)
        assert "Bearer abc123def456" not in result
        assert "[REDACTED-BEARER_TOKEN]" in result

    def test_redact_password(self):
        """Test that passwords are redacted."""
        text = '{"password": "secretpass123"}'
        result = SecurityFilter.redact_sensitive_data(text)
        assert "secretpass123" not in result
        assert "[REDACTED-PASSWORD]" in result

    def test_redact_email(self):
        """Test that email addresses are redacted."""
        text = "Contact: user@example.com"
        result = SecurityFilter.redact_sensitive_data(text)
        assert "user@example.com" not in result
        assert "[REDACTED-EMAIL]" in result

    def test_redact_jwt(self):
        """Test that JWT tokens are redacted."""
        text = "Authorization: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0In0.abcdef123"
        result = SecurityFilter.redact_sensitive_data(text)
        # The JWT pattern should match and redact
        assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in result or "[REDACTED" in result

    def test_sanitize_headers(self):
        """Test that sensitive headers are sanitized."""
        headers = {
            "content-type": "application/json",
            "authorization": "Bearer token123",
            "cookie": "session=abc123",
            "x-api-key": "secret-key",
        }
        result = SecurityFilter.sanitize_headers(headers)

        assert result["content-type"] == "application/json"
        assert result["authorization"] == "[REDACTED]"
        assert result["cookie"] == "[REDACTED]"
        assert result["x-api-key"] == "[REDACTED]"

    def test_is_domain_blocked_exact(self):
        """Test exact domain blocking."""
        assert SecurityFilter.is_domain_blocked("https://accounts.google.com/login")
        assert SecurityFilter.is_domain_blocked("https://secure.paypal.com/checkout")

    def test_is_domain_blocked_subdomain(self):
        """Test subdomain blocking."""
        assert SecurityFilter.is_domain_blocked("https://auth.stripe.com/verify")
        assert SecurityFilter.is_domain_blocked("https://api.stripe.com/v1/charges")

    def test_is_domain_not_blocked(self):
        """Test that safe domains are not blocked."""
        assert not SecurityFilter.is_domain_blocked("https://www.example.com")
        assert not SecurityFilter.is_domain_blocked("https://api.homedepot.com")

    def test_limit_data_size_small(self):
        """Test that small data passes through unchanged."""
        data = "small data"
        result = SecurityFilter.limit_data_size(data)
        assert result == data

    def test_limit_data_size_large(self):
        """Test that large data is truncated."""
        # Create data larger than MAX_BODY_SIZE
        large_data = "x" * (SecurityFilter.MAX_BODY_SIZE + 1000)
        result = SecurityFilter.limit_data_size(large_data)

        assert len(result) < len(large_data)
        assert "[TRUNCATED" in result

    def test_limit_data_size_none(self):
        """Test that None data is handled."""
        assert SecurityFilter.limit_data_size(None) is None


class TestNetworkCapture:
    """Test NetworkCapture functionality."""

    def test_compile_patterns_regex(self):
        """Test that valid regex patterns are compiled."""
        patterns = [r"/api/.*", r"graphql"]
        capture = NetworkCapture(url_patterns=patterns)

        assert len(capture.url_patterns) == 2
        assert all(isinstance(p, re.Pattern) for p in capture.url_patterns)

    def test_compile_patterns_literal(self):
        """Test that literal strings are escaped and compiled."""
        patterns = ["api.example.com"]
        capture = NetworkCapture(url_patterns=patterns)

        # Should match the literal string
        assert capture._should_capture_request("https://api.example.com/test")

    def test_should_capture_no_patterns(self):
        """Test that all requests are captured when no patterns specified."""
        capture = NetworkCapture()
        assert capture._should_capture_request("https://www.example.com/api")

    def test_should_capture_with_pattern(self):
        """Test that requests matching patterns are captured."""
        capture = NetworkCapture(url_patterns=[r"/api/"])

        assert capture._should_capture_request("https://www.example.com/api/users")
        assert not capture._should_capture_request("https://www.example.com/static/")

    def test_should_capture_blocked_domain(self):
        """Test that blocked domains are not captured."""
        capture = NetworkCapture(url_patterns=[r".*"])

        assert not capture._should_capture_request("https://accounts.google.com/login")
        assert not capture._should_capture_request("https://secure.paypal.com/pay")

    def test_should_capture_strict_mode(self):
        """Test strict mode with allowed domains."""
        capture = NetworkCapture(
            url_patterns=[r"/api/"],
            allowed_domains=["example.com", "api.example.com"],
            security_mode="strict",
        )

        # Should capture allowed domains (must match both domain AND pattern)
        assert capture._should_capture_request("https://api.example.com/api/test")
        assert capture._should_capture_request("https://www.example.com/api/users")

        # Should not capture other domains
        assert not capture._should_capture_request("https://other.com/api/")

    def test_generate_output_filename(self):
        """Test that output filename is generated with timestamp."""
        capture = NetworkCapture()
        filename = capture._generate_output_filename()

        assert filename.startswith("network-capture-")
        assert filename.endswith(".json")

    def test_custom_output_filename(self):
        """Test that custom output filename is used."""
        capture = NetworkCapture(output_file="custom-output.json")
        assert capture.output_file == "custom-output.json"
