#!/usr/bin/env python3
"""
Tests for initialization.
"""

def test_package_initialization():
    """Test that the package can be imported."""
    import html_product_link_extract
    assert html_product_link_extract.__version__ == "1.0.0"
    assert html_product_link_extract.__author__ == "Buildertrend"


if __name__ == "__main__":
    test_package_initialization()
    print("Package initialization tests passed!")