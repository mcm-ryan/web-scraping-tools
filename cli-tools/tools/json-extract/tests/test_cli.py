"""CLI tests for json-extract."""

import pytest
from json_extract.core import create_parser


class TestCLI:
    """Test command-line interface."""

    def test_parser_creation(self):
        """Test that parser can be created."""
        parser = create_parser()
        assert parser is not None

    def test_parser_required_args(self):
        """Test parser with required arguments."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "keyName"])

        assert args.input.name == "input.json"
        assert args.keys == ["keyName"]

    def test_parser_defaults(self):
        """Test parser default values."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key"])

        assert args.output is None
        assert args.format == "list"
        assert args.unique is False
        assert args.show_path is False
        assert args.no_parse_json is False

    def test_parser_multiple_keys(self):
        """Test parser with multiple keys."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key1", "-k", "key2", "-k", "key3"])

        assert args.keys == ["key1", "key2", "key3"]

    def test_parser_output_file(self):
        """Test parser with output file."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key", "-o", "output.txt"])

        assert args.output.name == "output.txt"

    def test_parser_format_options(self):
        """Test parser format options."""
        parser = create_parser()

        args_json = parser.parse_args(["input.json", "-k", "key", "-f", "json"])
        assert args_json.format == "json"

        args_list = parser.parse_args(["input.json", "-k", "key", "-f", "list"])
        assert args_list.format == "list"

        args_csv = parser.parse_args(["input.json", "-k", "key", "-f", "csv"])
        assert args_csv.format == "csv"

        args_count = parser.parse_args(["input.json", "-k", "key", "-f", "count"])
        assert args_count.format == "count"

    def test_parser_unique_flag(self):
        """Test parser unique flag."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key", "--unique"])

        assert args.unique is True

    def test_parser_show_path_flag(self):
        """Test parser show-path flag."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key", "--show-path"])

        assert args.show_path is True

    def test_parser_no_parse_json_flag(self):
        """Test parser no-parse-json flag."""
        parser = create_parser()
        args = parser.parse_args(["input.json", "-k", "key", "--no-parse-json"])

        assert args.no_parse_json is True

    def test_parser_all_options(self):
        """Test parser with all options."""
        parser = create_parser()
        args = parser.parse_args([
            "input.json",
            "-k", "key1",
            "-k", "key2",
            "-o", "output.txt",
            "-f", "json",
            "--unique",
            "--show-path",
            "--no-parse-json"
        ])

        assert args.input.name == "input.json"
        assert args.keys == ["key1", "key2"]
        assert args.output.name == "output.txt"
        assert args.format == "json"
        assert args.unique is True
        assert args.show_path is True
        assert args.no_parse_json is True
