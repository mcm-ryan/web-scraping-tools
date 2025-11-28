#!/usr/bin/env python3
"""
Basic tests for html-product-link-extract.
"""

import pytest
from pathlib import Path
import tempfile
import json

from html_product_link_extract.core import HTMLLinkExtractor, LinkFilter, HTMLProductLinkExtract


class TestLinkFilter:
    """Test LinkFilter class."""

    def test_default_filter(self):
        """Test default filter behavior."""
        filter_obj = LinkFilter()
        
        # Should include valid URLs
        assert filter_obj.should_include_link("https://example.com/page")
        assert filter_obj.should_include_link("http://example.com/page")
        
    def test_https_requirement(self):
        """Test HTTPS requirement filter."""
        filter_obj = LinkFilter(require_https=True)
        
        assert filter_obj.should_include_link("https://example.com/page")
        assert not filter_obj.should_include_link("http://example.com/page")
        
    def test_domain_patterns(self):
        """Test domain pattern filtering."""
        filter_obj = LinkFilter(domain_patterns=["example.com", "test.org"])
        
        assert filter_obj.should_include_link("https://example.com/page")
        assert filter_obj.should_include_link("https://test.org/page")
        assert not filter_obj.should_include_link("https://other.com/page")
        
    def test_path_patterns(self):
        """Test path pattern filtering."""
        filter_obj = LinkFilter(path_patterns=["/product/", "/item/"])
        
        assert filter_obj.should_include_link("https://example.com/product/123")
        assert filter_obj.should_include_link("https://example.com/item/456")
        assert not filter_obj.should_include_link("https://example.com/about")
        
    def test_exclude_patterns(self):
        """Test exclude pattern filtering."""
        filter_obj = LinkFilter(exclude_patterns=["/admin", "/login"])
        
        assert filter_obj.should_include_link("https://example.com/product")
        assert not filter_obj.should_include_link("https://example.com/admin")
        assert not filter_obj.should_include_link("https://example.com/login")


class TestHTMLLinkExtractor:
    """Test HTMLLinkExtractor class."""

    def test_extract_anchor_links(self):
        """Test extracting anchor links."""
        html = '''
        <html>
        <body>
            <a href="https://example.com/page1">Link 1</a>
            <a href="/relative/page2">Link 2</a>
            <a href="#anchor">Anchor</a>
        </body>
        </html>
        '''
        
        extractor = HTMLLinkExtractor()
        links = extractor.extract_from_html(html)
        
        assert len(links) == 3
        assert links[0]["url"] == "https://example.com/page1"
        assert links[0]["text"] == "Link 1"
        assert links[0]["type"] == "anchor"
        
    def test_extract_with_base_url(self):
        """Test extracting links with base URL resolution."""
        html = '''
        <html>
        <body>
            <a href="/relative/page">Relative Link</a>
        </body>
        </html>
        '''
        
        extractor = HTMLLinkExtractor(base_url="https://example.com")
        links = extractor.extract_from_html(html)
        
        assert len(links) == 1
        assert links[0]["url"] == "https://example.com/relative/page"
        assert links[0]["resolved"] == True
        
    def test_extract_image_links(self):
        """Test extracting image links."""
        html = '''
        <html>
        <body>
            <img src="https://example.com/image1.jpg" alt="Image 1">
            <img src="/images/image2.png" alt="Image 2">
        </body>
        </html>
        '''
        
        extractor = HTMLLinkExtractor(include_images=True)
        links = extractor.extract_from_html(html)
        
        # Should include both anchor and image links
        image_links = [link for link in links if link["type"] == "image"]
        assert len(image_links) == 2
        assert image_links[0]["url"] == "https://example.com/image1.jpg"
        assert image_links[0]["alt"] == "Image 1"
        
    def test_filtering(self):
        """Test link filtering."""
        html = '''
        <html>
        <body>
            <a href="https://example.com/product/123">Product</a>
            <a href="https://example.com/about">About</a>
            <a href="https://other.com/product/456">Other Product</a>
        </body>
        </html>
        '''
        
        link_filter = LinkFilter(
            domain_patterns=["example.com"],
            path_patterns=["/product/"]
        )
        extractor = HTMLLinkExtractor(link_filter=link_filter)
        links = extractor.extract_from_html(html)
        
        assert len(links) == 1
        assert links[0]["url"] == "https://example.com/product/123"


class TestHTMLProductLinkExtract:
    """Test HTMLProductLinkExtract class."""

    def test_process_single_file(self):
        """Test processing a single HTML file."""
        html_content = '''
        <html>
        <body>
            <a href="https://example.com/product1">Product 1</a>
            <a href="https://example.com/product2">Product 2</a>
        </body>
        </html>
        '''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            f.write(html_content)
            temp_path = f.name
            
        try:
            extractor = HTMLProductLinkExtract(
                input_file=temp_path,
                output_format="json"
            )
            extractor.process_files()
            
            assert len(extractor.extracted_links) == 2
            assert extractor.extracted_links[0]["url"] == "https://example.com/product1"
            assert extractor.extracted_links[1]["url"] == "https://example.com/product2"
            
        finally:
            Path(temp_path).unlink()

    def test_save_as_txt(self):
        """Test saving results as text file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir_path = Path(temp_dir)
            
            # Create test HTML file
            html_file = temp_dir_path / "test.html"
            html_file.write_text('''
            <html>
            <body>
                <a href="https://example.com/page1">Link 1</a>
                <a href="https://example.com/page2">Link 2</a>
            </body>
            </html>
            ''')
            
            output_file = temp_dir_path / "links.txt"
            
            extractor = HTMLProductLinkExtract(
                input_file=str(html_file),
                output_file=str(output_file),
                output_format="txt"
            )
            extractor.run()
            
            # Check output file
            assert output_file.exists()
            content = output_file.read_text()
            lines = content.strip().split('\n')
            assert len(lines) == 2
            assert "https://example.com/page1" in lines
            assert "https://example.com/page2" in lines

    def test_save_as_json(self):
        """Test saving results as JSON file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir_path = Path(temp_dir)
            
            # Create test HTML file
            html_file = temp_dir_path / "test.html"
            html_file.write_text('''
            <html>
            <body>
                <a href="https://example.com/page1" title="Page 1">Link 1</a>
            </body>
            </html>
            ''')
            
            output_file = temp_dir_path / "links.json"
            
            extractor = HTMLProductLinkExtract(
                input_file=str(html_file),
                output_file=str(output_file),
                output_format="json"
            )
            extractor.run()
            
            # Check output file
            assert output_file.exists()
            with output_file.open() as f:
                data = json.load(f)
            
            assert len(data) == 1
            assert data[0]["url"] == "https://example.com/page1"
            assert data[0]["text"] == "Link 1"
            assert data[0]["title"] == "Page 1"


if __name__ == "__main__":
    pytest.main([__file__])