#!/usr/bin/env python3
"""
JSON Extract - Core module.

This module provides functionality to extract all values for a given key
from JSON files with recursive support for nested objects and JSON strings.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List, Optional, Set, Union


class JSONExtractor:
    """Extracts values for specific keys from JSON data."""

    def __init__(
        self,
        keys: List[str],
        parse_nested_json: bool = True,
        unique_only: bool = False,
        show_path: bool = False,
    ):
        """
        Initialize JSONExtractor.

        Args:
            keys: List of keys to search for
            parse_nested_json: Parse JSON strings found in values
            unique_only: Return only unique values
            show_path: Include the path to each found value
        """
        self.keys = keys
        self.parse_nested_json = parse_nested_json
        self.unique_only = unique_only
        self.show_path = show_path
        self.results: List[dict] = []
        self.seen_values: Set[str] = set()

    def extract(self, data: Any, path: str = "$") -> List[Union[Any, dict]]:
        """
        Extract all values for the keys from data.

        Args:
            data: The data to search (dict, list, or other)
            path: Current path in the data structure

        Returns:
            List of values (or dicts with path+value+key if show_path=True or multiple keys)
        """
        self.results = []
        self.seen_values = set()
        self._extract_recursive(data, path)
        return self.results

    def _extract_recursive(self, data: Any, path: str) -> None:
        """Recursively extract values from data."""
        if isinstance(data, dict):
            # Check if this dict has any of our keys
            for key in self.keys:
                if key in data:
                    self._add_result(data[key], f"{path}.{key}", key)

            # Recurse into all values
            for key, value in data.items():
                self._extract_recursive(value, f"{path}.{key}")

        elif isinstance(data, list):
            # Recurse into list items
            for i, item in enumerate(data):
                self._extract_recursive(item, f"{path}[{i}]")

        elif isinstance(data, str) and self.parse_nested_json:
            # Try to parse as JSON
            try:
                parsed = json.loads(data)
                self._extract_recursive(parsed, f"{path}<json>")
            except (json.JSONDecodeError, ValueError):
                # Not JSON, ignore
                pass

    def _add_result(self, value: Any, path: str, key: str) -> None:
        """Add a result, handling uniqueness and path options."""
        # Handle uniqueness for simple types
        if self.unique_only:
            # Include key in uniqueness check for multi-key extraction
            value_str = f"{key}:{json.dumps(value, sort_keys=True)}" if isinstance(
                value, (dict, list)
            ) else f"{key}:{str(value)}"

            if value_str in self.seen_values:
                return

            self.seen_values.add(value_str)

        # Add result with key information when multiple keys or show_path
        if self.show_path or len(self.keys) > 1:
            self.results.append({"key": key, "path": path, "value": value})
        else:
            self.results.append(value)


def extract_from_file(
    file_path: Path,
    keys: List[str],
    parse_nested_json: bool = True,
    unique_only: bool = False,
    show_path: bool = False,
) -> List[Any]:
    """
    Extract values for keys from a JSON file.

    Args:
        file_path: Path to JSON file
        keys: Keys to search for
        parse_nested_json: Parse JSON strings
        unique_only: Return only unique values
        show_path: Include path to each value

    Returns:
        List of extracted values
    """
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    extractor = JSONExtractor(
        keys=keys,
        parse_nested_json=parse_nested_json,
        unique_only=unique_only,
        show_path=show_path,
    )

    return extractor.extract(data)


def format_output(
    results: List[Any],
    output_format: str,
    multiple_keys: bool = False,
) -> str:
    """
    Format results for output.

    Args:
        results: List of extracted values
        output_format: Output format (json, list, csv, count)
        multiple_keys: Whether results include key/path information

    Returns:
        Formatted string
    """
    if output_format == "json":
        return json.dumps(results, indent=2, ensure_ascii=False)

    elif output_format == "list":
        if multiple_keys:
            lines = []
            for item in results:
                key = item.get('key', '')
                path = item.get('path', '')
                value = item.get('value', item)
                if path:
                    lines.append(f"{key} @ {path}: {value}")
                else:
                    lines.append(f"{key}: {value}")
            return "\n".join(lines)
        else:
            return "\n".join(str(v) for v in results)

    elif output_format == "csv":
        if multiple_keys:
            lines = ["key,path,value"]
            for item in results:
                key = item.get('key', '')
                path = item.get('path', '')
                value = item.get('value', item)
                value_str = json.dumps(value) if isinstance(
                    value, (dict, list)
                ) else str(value)
                # Escape quotes for CSV
                value_str = value_str.replace('"', '""')
                lines.append(f'"{key}","{path}","{value_str}"')
            return "\n".join(lines)
        else:
            lines = ["value"]
            for value in results:
                value_str = json.dumps(value) if isinstance(
                    value, (dict, list)
                ) else str(value)
                # Escape quotes for CSV
                value_str = value_str.replace('"', '""')
                lines.append(f'"{value_str}"')
            return "\n".join(lines)

    elif output_format == "count":
        return str(len(results))

    else:
        raise ValueError(f"Unknown output format: {output_format}")


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        description="Extract all values for specific keys from JSON files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract all 'canonicalUrl' values
  json-extract data.json -k canonicalUrl

  # Extract multiple keys
  json-extract data.json -k canonicalUrl -k itemId

  # Extract with unique values only
  json-extract data.json -k canonicalUrl --unique

  # Show the path to each value
  json-extract data.json -k canonicalUrl --show-path

  # Output as JSON
  json-extract data.json -k canonicalUrl -f json

  # Save to file
  json-extract data.json -k canonicalUrl -o urls.txt

  # Count occurrences
  json-extract data.json -k canonicalUrl -f count

  # Don't parse nested JSON strings
  json-extract data.json -k canonicalUrl --no-parse-json
        """,
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Path to JSON file",
    )

    parser.add_argument(
        "-k",
        "--key",
        dest="keys",
        action="append",
        required=True,
        help="Key name to extract values for (can be specified multiple times)",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output file path (default: print to stdout)",
    )

    parser.add_argument(
        "-f",
        "--format",
        choices=["json", "list", "csv", "count"],
        default="list",
        help="Output format (default: list)",
    )

    parser.add_argument(
        "--unique",
        action="store_true",
        help="Return only unique values",
    )

    parser.add_argument(
        "--show-path",
        action="store_true",
        help="Show the path to each found value",
    )

    parser.add_argument(
        "--no-parse-json",
        action="store_true",
        help="Don't parse JSON strings found in values",
    )

    return parser


def main() -> None:
    """Main entry point for the json-extract command-line tool."""
    parser = create_parser()
    args = parser.parse_args()

    # Validate input file
    if not args.input.exists():
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if not args.input.is_file():
        print(f"Error: Not a file: {args.input}", file=sys.stderr)
        sys.exit(1)

    try:
        # Extract values
        results = extract_from_file(
            file_path=args.input,
            keys=args.keys,
            parse_nested_json=not args.no_parse_json,
            unique_only=args.unique,
            show_path=args.show_path,
        )

        # Format output
        # Multiple keys or show_path means results include key/path info
        multiple_keys = len(args.keys) > 1 or args.show_path
        output = format_output(
            results=results,
            output_format=args.format,
            multiple_keys=multiple_keys,
        )

        # Write output
        if args.output:
            args.output.write_text(output, encoding="utf-8")
            print(f"Extracted {len(results)} values to {args.output}")
        else:
            print(output)

    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in file: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
