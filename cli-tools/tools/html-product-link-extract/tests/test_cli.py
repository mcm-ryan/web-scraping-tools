#!/usr/bin/env python3
"""
CLI tests for html-product-link-extract.
"""

import pytest
import subprocess
import tempfile
from pathlib import Path


class TestCLI:
    """Test command-line interface."""

    def test_help_message(self):
        """Test that help message is displayed."""
        result = subprocess.run(
            ["python", "-m", "html_product_link_extract.cli", "--help"],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        assert "Extract hyperlinks from HTML files" in result.stdout

    def test_basic_extraction(self):
        """Test basic link extraction via CLI."""
        html_content = '''
        <html>
        <body>
            <a href="https://example.com/page1">Link 1</a>
            <a href="https://example.com/page2">Link 2</a>
        </body>
        </html>
        '''
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir_path = Path(temp_dir)
            
            # Create test HTML file
            html_file = temp_dir_path / "test.html"
            html_file.write_text(html_content)
            
            # Run CLI
            result = subprocess.run([
                "python", "-m", "html_product_link_extract.cli",
                str(html_file),
                "-f", "txt"
            ], capture_output=True, text=True, cwd=temp_dir_path)
            
            # Check that it ran successfully
            assert result.returncode == 0
            assert "Extracted 2 links" in result.stdout


if __name__ == "__main__":
    pytest.main([__file__])