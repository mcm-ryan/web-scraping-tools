"""Core functionality tests for json-extract."""

import json
import pytest
from json_extract.core import JSONExtractor, format_output


class TestJSONExtractor:
    """Test JSONExtractor functionality."""

    def test_extract_from_simple_dict(self):
        """Test extracting from a simple dictionary."""
        data = {"name": "John", "age": 30}
        extractor = JSONExtractor(["name"])
        results = extractor.extract(data)

        assert len(results) == 1
        assert results[0] == "John"

    def test_extract_from_nested_dict(self):
        """Test extracting from nested dictionaries."""
        data = {
            "user": {
                "name": "John",
                "address": {
                    "city": "New York",
                    "name": "Home"
                }
            }
        }
        extractor = JSONExtractor(["name"])
        results = extractor.extract(data)

        assert len(results) == 2
        # With single key, results are just values
        assert "John" in results
        assert "Home" in results

    def test_extract_from_array(self):
        """Test extracting from arrays."""
        data = {
            "users": [
                {"name": "John", "age": 30},
                {"name": "Jane", "age": 25},
                {"name": "Bob", "age": 35}
            ]
        }
        extractor = JSONExtractor(["name"])
        results = extractor.extract(data)

        assert len(results) == 3
        assert "John" in results
        assert "Jane" in results
        assert "Bob" in results

    def test_extract_with_unique(self):
        """Test extracting unique values only."""
        data = {
            "items": [
                {"name": "Apple"},
                {"name": "Banana"},
                {"name": "Apple"}
            ]
        }
        extractor = JSONExtractor(["name"], unique_only=True)
        results = extractor.extract(data)

        assert len(results) == 2
        # Results are values when single key without show_path
        assert "Apple" in [r for r in results]
        assert "Banana" in [r for r in results]

    def test_extract_with_path(self):
        """Test extracting with path information."""
        data = {"user": {"name": "John"}}
        extractor = JSONExtractor(["name"], show_path=True)
        results = extractor.extract(data)

        assert len(results) == 1
        assert results[0]["key"] == "name"
        assert results[0]["path"] == "$.user.name"
        assert results[0]["value"] == "John"

    def test_extract_from_json_string(self):
        """Test parsing JSON strings."""
        data = {
            "response": '{"name": "John", "age": 30}'
        }
        extractor = JSONExtractor(["name"], parse_nested_json=True)
        results = extractor.extract(data)

        assert len(results) == 1
        assert results[0] == "John"

    def test_no_parse_json_string(self):
        """Test not parsing JSON strings."""
        data = {
            "response": '{"name": "John", "age": 30}'
        }
        extractor = JSONExtractor(["name"], parse_nested_json=False)
        results = extractor.extract(data)

        assert len(results) == 0

    def test_extract_nonexistent_key(self):
        """Test extracting a key that doesn't exist."""
        data = {"name": "John", "age": 30}
        extractor = JSONExtractor(["email"])
        results = extractor.extract(data)

        assert len(results) == 0

    def test_extract_deeply_nested(self):
        """Test extracting from deeply nested structure."""
        data = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": {
                            "target": "found"
                        }
                    }
                }
            }
        }
        extractor = JSONExtractor(["target"])
        results = extractor.extract(data)

        assert len(results) == 1
        assert results[0] == "found"

    def test_extract_mixed_types(self):
        """Test extracting values of different types."""
        data = {
            "items": [
                {"value": "string"},
                {"value": 123},
                {"value": True},
                {"value": None},
                {"value": {"nested": "object"}}
            ]
        }
        extractor = JSONExtractor(["value"])
        results = extractor.extract(data)

        assert len(results) == 5
        assert "string" in results
        assert 123 in results
        assert True in results
        assert None in results

    def test_extract_multiple_keys(self):
        """Test extracting multiple keys."""
        data = {
            "users": [
                {"name": "John", "email": "john@example.com", "age": 30},
                {"name": "Jane", "email": "jane@example.com", "age": 25}
            ]
        }
        extractor = JSONExtractor(["name", "email"])
        results = extractor.extract(data)

        assert len(results) == 4  # 2 names + 2 emails

        # With multiple keys, results include key information
        names = [r for r in results if r["key"] == "name"]
        emails = [r for r in results if r["key"] == "email"]

        assert len(names) == 2
        assert len(emails) == 2
        assert names[0]["value"] == "John"
        assert emails[0]["value"] == "john@example.com"

    def test_extract_multiple_keys_with_unique(self):
        """Test extracting multiple keys with unique values."""
        data = {
            "items": [
                {"name": "Apple", "category": "Fruit"},
                {"name": "Banana", "category": "Fruit"},
                {"name": "Apple", "category": "Fruit"}
            ]
        }
        extractor = JSONExtractor(["name", "category"], unique_only=True)
        results = extractor.extract(data)

        # Should have 2 unique names (Apple, Banana) and 1 unique category (Fruit)
        assert len(results) == 3

        names = [r for r in results if r["key"] == "name"]
        categories = [r for r in results if r["key"] == "category"]

        assert len(names) == 2
        assert len(categories) == 1


class TestFormatOutput:
    """Test output formatting."""

    def test_format_list(self):
        """Test list format."""
        results = ["value1", "value2", "value3"]
        output = format_output(results, "list", multiple_keys=False)

        assert output == "value1\nvalue2\nvalue3"

    def test_format_list_with_multiple_keys(self):
        """Test list format with multiple keys."""
        results = [
            {"key": "name", "path": "$.user.name", "value": "John"},
            {"key": "email", "path": "$.user.email", "value": "john@example.com"}
        ]
        output = format_output(results, "list", multiple_keys=True)

        assert "name @ $.user.name: John" in output
        assert "email @ $.user.email: john@example.com" in output

    def test_format_json(self):
        """Test JSON format."""
        results = ["value1", "value2"]
        output = format_output(results, "json", multiple_keys=False)

        parsed = json.loads(output)
        assert parsed == ["value1", "value2"]

    def test_format_csv(self):
        """Test CSV format."""
        results = ["value1", "value2"]
        output = format_output(results, "csv", multiple_keys=False)

        lines = output.split("\n")
        assert lines[0] == "value"
        assert '"value1"' in lines[1]
        assert '"value2"' in lines[2]

    def test_format_csv_with_multiple_keys(self):
        """Test CSV format with multiple keys."""
        results = [
            {"key": "name", "path": "$.user.name", "value": "John"}
        ]
        output = format_output(results, "csv", multiple_keys=True)

        lines = output.split("\n")
        assert lines[0] == "key,path,value"
        assert "name" in lines[1]
        assert "$.user.name" in lines[1]
        assert "John" in lines[1]

    def test_format_count(self):
        """Test count format."""
        results = ["value1", "value2", "value3"]
        output = format_output(results, "count", multiple_keys=False)

        assert output == "3"
