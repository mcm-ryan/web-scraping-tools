"""
Rate Limit Checker - A tool for testing website rate limiting behavior.

This package provides functionality to test websites for rate limiting by sending
multiple requests and analyzing the responses for rate limiting indicators.
"""

__version__ = "1.0.0"
__author__ = "Buildertrend"
__email__ = "development@buildertrend.com"

from .core import check_rate_limits

__all__ = ["check_rate_limits"]