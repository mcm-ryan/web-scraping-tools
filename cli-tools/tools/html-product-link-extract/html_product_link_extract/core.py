#!/usr/bin/env python3
"""
HTML Product Link Extract - Core module.

This module provides functionality to extract hyperlinks from HTML files
with filtering and export capabilities.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup


class LinkFilter:
    """Handles filtering of extracted links."""

    def __init__(
        self,
        domain_patterns: Optional[List[str]] = None,
        path_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
        require_https: bool = False,
        unique_only: bool = True,
    ):
        """
        Initialize LinkFilter.

        Args:
            domain_patterns: List of regex patterns to match domains
            path_patterns: List of regex patterns to match URL paths
            exclude_patterns: List of regex patterns to exclude URLs
            require_https: Only include HTTPS URLs
            unique_only: Remove duplicate URLs
        """
        self.domain_patterns = self._compile_patterns(domain_patterns or [])
        self.path_patterns = self._compile_patterns(path_patterns or [])
        self.exclude_patterns = self._compile_patterns(exclude_patterns or [])
        self.require_https = require_https
        self.unique_only = unique_only

    def _compile_patterns(self, patterns: List[str]) -> List[re.Pattern]:
        """Compile patterns to regex objects."""
        compiled = []
        for pattern in patterns:
            try:
                compiled.append(re.compile(pattern, re.IGNORECASE))
            except re.error:
                # If not valid regex, treat as literal string
                compiled.append(re.compile(re.escape(pattern), re.IGNORECASE))
        return compiled

    def should_include_link(self, url: str) -> bool:
        """Determine if a link should be included based on filters."""
        try:
            parsed = urlparse(url)
            
            # Check HTTPS requirement
            if self.require_https and parsed.scheme != "https":
                return False

            # Check exclude patterns first
            for pattern in self.exclude_patterns:
                if pattern.search(url):
                    return False

            # Check domain patterns
            if self.domain_patterns:
                domain_match = any(
                    pattern.search(parsed.netloc) for pattern in self.domain_patterns
                )
                if not domain_match:
                    return False

            # Check path patterns
            if self.path_patterns:
                path_match = any(
                    pattern.search(parsed.path) for pattern in self.path_patterns
                )
                if not path_match:
                    return False

            return True

        except Exception:
            return False


class HTMLLinkExtractor:
    """Extracts hyperlinks from HTML content."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        link_filter: Optional[LinkFilter] = None,
        include_anchors: bool = True,
        include_images: bool = False,
        include_scripts: bool = False,
        include_stylesheets: bool = False,
    ):
        """
        Initialize HTMLLinkExtractor.

        Args:
            base_url: Base URL for resolving relative links
            link_filter: Filter for including/excluding links
            include_anchors: Include anchor links (href attributes)
            include_images: Include image sources (src attributes)
            include_scripts: Include script sources
            include_stylesheets: Include stylesheet links
        """
        self.base_url = base_url
        self.link_filter = link_filter or LinkFilter()
        self.include_anchors = include_anchors
        self.include_images = include_images
        self.include_scripts = include_scripts
        self.include_stylesheets = include_stylesheets

    def extract_from_html(self, html_content: str) -> List[Dict[str, Any]]:
        """Extract links from HTML content."""
        soup = BeautifulSoup(html_content, "lxml")
        links = []

        # Extract anchor links (default behavior)
        if self.include_anchors or not any([
            self.include_images, self.include_scripts, self.include_stylesheets
        ]):
            links.extend(self._extract_anchor_links(soup))

        # Extract image sources
        if self.include_images:
            links.extend(self._extract_image_links(soup))

        # Extract script sources
        if self.include_scripts:
            links.extend(self._extract_script_links(soup))

        # Extract stylesheet links
        if self.include_stylesheets:
            links.extend(self._extract_stylesheet_links(soup))

        # Filter and deduplicate
        filtered_links = []
        seen_urls = set() if self.link_filter.unique_only else None

        for link in links:
            url = link["url"]
            
            # Resolve relative URLs
            if self.base_url and not urlparse(url).netloc:
                url = urljoin(self.base_url, url)
                link["url"] = url
                link["resolved"] = True
            else:
                link["resolved"] = False

            # Apply filters
            if not self.link_filter.should_include_link(url):
                continue

            # Check for duplicates
            if seen_urls is not None:
                if url in seen_urls:
                    continue
                seen_urls.add(url)

            filtered_links.append(link)

        return filtered_links

    def _extract_anchor_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract links from anchor tags."""
        links = []
        for tag in soup.find_all("a", href=True):
            link_data = {
                "url": tag["href"],
                "text": tag.get_text(strip=True),
                "type": "anchor",
                "tag": "a",
                "title": tag.get("title", ""),
                "target": tag.get("target", ""),
            }
            links.append(link_data)
        return links

    def _extract_image_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract links from image tags."""
        links = []
        for tag in soup.find_all("img", src=True):
            link_data = {
                "url": tag["src"],
                "text": tag.get("alt", ""),
                "type": "image",
                "tag": "img",
                "title": tag.get("title", ""),
                "alt": tag.get("alt", ""),
            }
            links.append(link_data)
        return links

    def _extract_script_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract links from script tags."""
        links = []
        for tag in soup.find_all("script", src=True):
            link_data = {
                "url": tag["src"],
                "text": "",
                "type": "script",
                "tag": "script",
                "title": "",
            }
            links.append(link_data)
        return links

    def _extract_stylesheet_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract links from stylesheet link tags."""
        links = []
        for tag in soup.find_all("link", href=True):
            rel = tag.get("rel", [])
            if isinstance(rel, str):
                rel = [rel]
            if "stylesheet" in rel:
                link_data = {
                    "url": tag["href"],
                    "text": "",
                    "type": "stylesheet",
                    "tag": "link",
                    "title": tag.get("title", ""),
                    "media": tag.get("media", ""),
                }
                links.append(link_data)
        return links


class HTMLProductLinkExtract:
    """Main class for extracting product links from HTML files."""

    def __init__(
        self,
        input_file: str,
        output_file: Optional[str] = None,
        output_format: str = "txt",
        base_url: Optional[str] = None,
        domain_patterns: Optional[List[str]] = None,
        path_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
        require_https: bool = False,
        unique_only: bool = True,
        include_images: bool = False,
        include_scripts: bool = False,
        include_stylesheets: bool = False,
    ):
        """
        Initialize HTMLProductLinkExtract.

        Args:
            input_file: Path to HTML file or directory
            output_file: Output file path
            output_format: Output format (txt, json, csv)
            base_url: Base URL for resolving relative links
            domain_patterns: List of domain patterns to match
            path_patterns: List of path patterns to match
            exclude_patterns: List of patterns to exclude
            require_https: Only include HTTPS URLs
            unique_only: Remove duplicate URLs
            include_images: Include image sources
            include_scripts: Include script sources
            include_stylesheets: Include stylesheet links
        """
        self.input_file = Path(input_file)
        self.output_file = output_file
        self.output_format = output_format
        self.base_url = base_url

        # Create filter
        self.link_filter = LinkFilter(
            domain_patterns=domain_patterns,
            path_patterns=path_patterns,
            exclude_patterns=exclude_patterns,
            require_https=require_https,
            unique_only=unique_only,
        )

        # Create extractor
        self.extractor = HTMLLinkExtractor(
            base_url=base_url,
            link_filter=self.link_filter,
            include_anchors=True,  # Always include anchors
            include_images=include_images,
            include_scripts=include_scripts,
            include_stylesheets=include_stylesheets,
        )

        self.extracted_links = []

    def process_files(self) -> None:
        """Process HTML files and extract links."""
        if self.input_file.is_file():
            # Single file
            self._process_file(self.input_file)
        elif self.input_file.is_dir():
            # Directory - process all HTML files
            html_files = list(self.input_file.glob("*.html")) + list(self.input_file.glob("*.htm"))
            if not html_files:
                print(f"No HTML files found in directory: {self.input_file}")
                return

            for html_file in html_files:
                self._process_file(html_file)
        else:
            raise FileNotFoundError(f"Input file/directory not found: {self.input_file}")

        print(f"Extracted {len(self.extracted_links)} links from {self.input_file}")

    def _process_file(self, file_path: Path) -> None:
        """Process a single HTML file."""
        try:
            with file_path.open("r", encoding="utf-8") as f:
                html_content = f.read()

            links = self.extractor.extract_from_html(html_content)
            
            # Add source file information
            for link in links:
                link["source_file"] = str(file_path)

            self.extracted_links.extend(links)
            print(f"Processed {file_path}: {len(links)} links found")

        except Exception as e:
            print(f"Error processing {file_path}: {e}", file=sys.stderr)

    def save_results(self) -> None:
        """Save extracted links to output file."""
        if not self.output_file:
            # Generate output filename based on input
            if self.input_file.is_file():
                base_name = self.input_file.stem
            else:
                base_name = self.input_file.name or "extracted_links"
            
            self.output_file = f"{base_name}_links.{self.output_format}"

        output_path = Path(self.output_file)

        if self.output_format == "txt":
            self._save_as_txt(output_path)
        elif self.output_format == "json":
            self._save_as_json(output_path)
        elif self.output_format == "csv":
            self._save_as_csv(output_path)
        else:
            raise ValueError(f"Unsupported output format: {self.output_format}")

        print(f"Saved {len(self.extracted_links)} links to {output_path}")

    def _save_as_txt(self, output_path: Path) -> None:
        """Save links as text file (one URL per line)."""
        with output_path.open("w", encoding="utf-8") as f:
            for link in self.extracted_links:
                f.write(f"{link['url']}\n")

    def _save_as_json(self, output_path: Path) -> None:
        """Save links as JSON file."""
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(self.extracted_links, f, indent=2, ensure_ascii=False)

    def _save_as_csv(self, output_path: Path) -> None:
        """Save links as CSV file."""
        if not self.extracted_links:
            return

        fieldnames = self.extracted_links[0].keys()
        
        with output_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.extracted_links)

    def run(self) -> None:
        """Run the link extraction process."""
        print("Starting HTML Product Link Extract")
        print(f"Input: {self.input_file}")
        print(f"Output Format: {self.output_format}")
        print(f"Base URL: {self.base_url or 'None'}")
        print(f"Unique Only: {self.link_filter.unique_only}")
        print(f"Require HTTPS: {self.link_filter.require_https}")
        print()

        self.process_files()
        self.save_results()


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Extract hyperlinks from HTML files with filtering and export capabilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract all links from an HTML file
  html-product-link-extract page.html

  # Extract links from directory and save as JSON
  html-product-link-extract html_pages/ -o links.json -f json

  # Extract product links from Home Depot pages
  html-product-link-extract pages/ -d "homedepot.com" -p "/p/" -o products.txt

  # Extract HTTPS links only, unique values
  html-product-link-extract page.html --https --unique

  # Extract with base URL for relative links
  html-product-link-extract page.html -b "https://example.com"

  # Include images and scripts
  html-product-link-extract page.html --images --scripts -f csv
        """,
    )

    parser.add_argument(
        "input",
        help="Path to HTML file or directory containing HTML files",
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: auto-generated based on input)",
    )

    parser.add_argument(
        "-f",
        "--format",
        choices=["txt", "json", "csv"],
        default="txt",
        help="Output format (default: txt)",
    )

    parser.add_argument(
        "-b",
        "--base-url",
        help="Base URL for resolving relative links",
    )

    parser.add_argument(
        "-d",
        "--domain",
        action="append",
        dest="domains",
        help="Domain pattern to match (regex). Can be specified multiple times.",
    )

    parser.add_argument(
        "-p",
        "--path",
        action="append",
        dest="paths",
        help="Path pattern to match (regex). Can be specified multiple times.",
    )

    parser.add_argument(
        "-e",
        "--exclude",
        action="append",
        dest="excludes",
        help="Pattern to exclude (regex). Can be specified multiple times.",
    )

    parser.add_argument(
        "--https",
        action="store_true",
        help="Only include HTTPS URLs",
    )

    parser.add_argument(
        "--unique",
        action="store_true",
        default=True,
        help="Remove duplicate URLs (default: enabled)",
    )

    parser.add_argument(
        "--allow-duplicates",
        action="store_true",
        help="Allow duplicate URLs in output",
    )

    parser.add_argument(
        "--images",
        action="store_true",
        help="Include image sources (img src)",
    )

    parser.add_argument(
        "--scripts",
        action="store_true",
        help="Include script sources (script src)",
    )

    parser.add_argument(
        "--stylesheets",
        action="store_true",
        help="Include stylesheet links (link rel=stylesheet)",
    )

    return parser


def main() -> None:
    """Main entry point for the html-product-link-extract command-line tool."""
    parser = create_parser()
    args = parser.parse_args()

    # Handle unique/duplicates logic
    unique_only = args.unique and not args.allow_duplicates

    try:
        # Create and run extractor
        extractor = HTMLProductLinkExtract(
            input_file=args.input,
            output_file=args.output,
            output_format=args.format,
            base_url=args.base_url,
            domain_patterns=args.domains,
            path_patterns=args.paths,
            exclude_patterns=args.excludes,
            require_https=args.https,
            unique_only=unique_only,
            include_images=args.images,
            include_scripts=args.scripts,
            include_stylesheets=args.stylesheets,
        )

        extractor.run()

    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()