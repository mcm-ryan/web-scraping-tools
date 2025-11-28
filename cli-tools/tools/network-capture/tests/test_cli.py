"""CLI tests for network-capture."""

import pytest
from network_capture.core import create_parser


class TestCLI:
    """Test command-line interface."""

    def test_parser_creation(self):
        """Test that parser can be created."""
        parser = create_parser()
        assert parser is not None

    def test_parser_no_args(self):
        """Test parser with no arguments."""
        parser = create_parser()
        args = parser.parse_args([])

        assert args.patterns is None
        assert args.url is None
        assert args.output is None
        assert args.headless is False
        assert args.security_mode == "moderate"
        assert args.allowed_domains is None

    def test_parser_single_pattern(self):
        """Test parser with single pattern."""
        parser = create_parser()
        args = parser.parse_args(["-p", "/api/"])

        assert args.patterns == ["/api/"]

    def test_parser_multiple_patterns(self):
        """Test parser with multiple patterns."""
        parser = create_parser()
        args = parser.parse_args(["-p", "/api/", "-p", "graphql"])

        assert args.patterns == ["/api/", "graphql"]

    def test_parser_url(self):
        """Test parser with URL."""
        parser = create_parser()
        args = parser.parse_args(["-u", "https://example.com"])

        assert args.url == "https://example.com"

    def test_parser_output(self):
        """Test parser with output file."""
        parser = create_parser()
        args = parser.parse_args(["-o", "output.json"])

        assert args.output == "output.json"

    def test_parser_headless(self):
        """Test parser with headless flag."""
        parser = create_parser()
        args = parser.parse_args(["--headless"])

        assert args.headless is True

    def test_parser_security_mode(self):
        """Test parser with security mode."""
        parser = create_parser()

        args_strict = parser.parse_args(["--security-mode", "strict"])
        assert args_strict.security_mode == "strict"

        args_moderate = parser.parse_args(["--security-mode", "moderate"])
        assert args_moderate.security_mode == "moderate"

        args_permissive = parser.parse_args(["--security-mode", "permissive"])
        assert args_permissive.security_mode == "permissive"

    def test_parser_allowed_domains(self):
        """Test parser with allowed domains."""
        parser = create_parser()
        args = parser.parse_args([
            "--allowed-domain", "example.com",
            "--allowed-domain", "api.example.com"
        ])

        assert args.allowed_domains == ["example.com", "api.example.com"]

    def test_parser_all_options(self):
        """Test parser with all options."""
        parser = create_parser()
        args = parser.parse_args([
            "-p", "/api/",
            "-p", "graphql",
            "-u", "https://example.com",
            "-o", "output.json",
            "--headless",
            "--security-mode", "strict",
            "--allowed-domain", "example.com",
        ])

        assert args.patterns == ["/api/", "graphql"]
        assert args.url == "https://example.com"
        assert args.output == "output.json"
        assert args.headless is True
        assert args.security_mode == "strict"
        assert args.allowed_domains == ["example.com"]
