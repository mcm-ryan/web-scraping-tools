#!/usr/bin/env python3
"""
Core functionality tests for html-product-link-extract.
"""

import pytest
from html_product_link_extract.core import HTMLLinkExtractor, LinkFilter


class TestAdvancedExtraction:
    """Test advanced extraction scenarios."""

    def test_complex_html_structure(self):
        """Test extraction from complex HTML structures."""
        html = '''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <title>Test Page</title>
            <link rel="stylesheet" href="/styles/main.css">
            <script src="https://cdn.example.com/script.js"></script>
        </head>
        <body>
            <header>
                <nav>
                    <a href="/">Home</a>
                    <a href="/products">Products</a>
                    <a href="/about">About</a>
                </nav>
            </header>
            <main>
                <section class="products">
                    <div class="product">
                        <h2><a href="/product/123">Product 123</a></h2>
                        <img src="/images/product123.jpg" alt="Product 123">
                        <p>Description with <a href="/category/electronics">category link</a></p>
                    </div>
                    <div class="product">
                        <h2><a href="/product/456">Product 456</a></h2>
                        <img src="/images/product456.jpg" alt="Product 456">
                    </div>
                </section>
            </main>
            <footer>
                <a href="/contact">Contact</a>
                <a href="/privacy">Privacy</a>
            </footer>
        </body>
        </html>
        '''
        
        # Test anchor links only
        extractor = HTMLLinkExtractor()
        links = extractor.extract_from_html(html)
        
        anchor_links = [link for link in links if link["type"] == "anchor"]
        assert len(anchor_links) == 8  # All anchor tags
        
        # Test with all resource types
        extractor_all = HTMLLinkExtractor(
            include_images=True,
            include_scripts=True,
            include_stylesheets=True
        )
        all_links = extractor_all.extract_from_html(html)
        
        anchor_links = [link for link in all_links if link["type"] == "anchor"]
        image_links = [link for link in all_links if link["type"] == "image"]
        script_links = [link for link in all_links if link["type"] == "script"]
        style_links = [link for link in all_links if link["type"] == "stylesheet"]
        
        assert len(anchor_links) == 8
        assert len(image_links) == 2
        assert len(script_links) == 1
        assert len(style_links) == 1

    def test_product_link_filtering(self):
        """Test filtering specifically for product links."""
        html = '''
        <html>
        <body>
            <a href="/product/123">Product 123</a>
            <a href="/product/456">Product 456</a>
            <a href="/category/electronics">Electronics Category</a>
            <a href="/about">About Us</a>
            <a href="/contact">Contact</a>
            <a href="/p/789">Product 789 (short URL)</a>
        </body>
        </html>
        '''
        
        # Filter for product links
        link_filter = LinkFilter(path_patterns=["/product/", "/p/"])
        extractor = HTMLLinkExtractor(link_filter=link_filter)
        links = extractor.extract_from_html(html)
        
        assert len(links) == 3
        urls = [link["url"] for link in links]
        assert "/product/123" in urls
        assert "/product/456" in urls
        assert "/p/789" in urls

    def test_ecommerce_site_simulation(self):
        """Test extraction from simulated e-commerce site."""
        html = '''
        <html>
        <body>
            <!-- Navigation -->
            <nav>
                <a href="/">Home</a>
                <a href="/categories">Categories</a>
                <a href="/brands">Brands</a>
            </nav>
            
            <!-- Product listings -->
            <div class="products">
                <div class="product-card">
                    <a href="/product/drill-set-123">
                        <img src="/images/drill-set-123.jpg" alt="Drill Set">
                        <h3>Professional Drill Set</h3>
                    </a>
                    <a href="/product/drill-set-123" class="price">$59.99</a>
                </div>
                
                <div class="product-card">
                    <a href="/product/hammer-456">
                        <img src="/images/hammer-456.jpg" alt="Hammer">
                        <h3>Carpenter's Hammer</h3>
                    </a>
                    <a href="/product/hammer-456" class="price">$29.99</a>
                </div>
            </div>
            
            <!-- Footer -->
            <footer>
                <a href="/help">Help</a>
                <a href="/returns">Returns</a>
                <a href="/privacy">Privacy Policy</a>
            </footer>
        </body>
        </html>
        '''
        
        # Extract product links with domain filter
        base_url = "https://homedepot.com"
        link_filter = LinkFilter(
            domain_patterns=["homedepot.com"],
            path_patterns=["/product/"],
            unique_only=True
        )
        
        extractor = HTMLLinkExtractor(
            base_url=base_url,
            link_filter=link_filter,
            include_images=True
        )
        
        links = extractor.extract_from_html(html)
        
        # Should find product links (deduplicated)
        product_anchor_links = [
            link for link in links 
            if link["type"] == "anchor" and "/product/" in link["url"]
        ]
        
        # Should be 2 unique product URLs (each product linked twice but deduplicated)
        assert len(product_anchor_links) == 2  # 2 unique products (deduplication working)
        
        # Check that relative URLs were resolved
        for link in links:
            assert link["url"].startswith("https://homedepot.com")

    def test_malformed_html_handling(self):
        """Test handling of malformed HTML."""
        malformed_html = '''
        <html>
        <body>
            <a href="/valid-link">Valid Link</a>
            <a href="">Empty Link</a>
            <a>No href attribute</a>
            <a href="/unclosed-tag">Unclosed
            <div>
                <a href="/nested-link">Nested Link</a>
            <!-- Missing closing tags -->
        '''
        
        extractor = HTMLLinkExtractor()
        links = extractor.extract_from_html(malformed_html)
        
        # Should still extract valid links
        valid_links = [link for link in links if link["url"] and link["url"] != ""]
        assert len(valid_links) >= 2  # At least valid-link and nested-link


if __name__ == "__main__":
    pytest.main([__file__])