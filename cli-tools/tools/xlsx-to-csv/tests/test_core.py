#!/usr/bin/env python3
"""Comprehensive tests for xlsx-to-csv core functionality."""

import unittest
import tempfile
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
import pandas as pd
from datetime import datetime

# Add the package to the path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from xlsx_to_csv.core import (
    normalize_dates,
    strip_newlines,
    trim_whitespace,
    read_sheet,
    to_csv,
    create_parser,
    validate_args,
    get_sheet_parameter,
    process_dataframe,
    process_all_sheets,
    process_single_sheet,
    main
)


class TestDataProcessing(unittest.TestCase):
    """Test data processing functions."""

    def setUp(self):
        """Set up test data."""
        self.test_df = pd.DataFrame({
            'text_col': ['  hello  ', 'world\n', '\ttest\t'],
            'numeric_col': [1, 2, 3],
            'date_col': pd.to_datetime(['2023-01-01', '2023-02-01', '2023-03-01']),
            'mixed_col': ['text', 123, None]
        })

    def test_normalize_dates(self):
        """Test date normalization to ISO 8601 format."""
        result = normalize_dates(self.test_df.copy())
        
        # Check that datetime column is converted to string
        self.assertIsInstance(result['date_col'].iloc[0], str)
        self.assertEqual(result['date_col'].iloc[0], '2023-01-01 00:00:00')
        
        # Check that non-datetime columns are unchanged
        self.assertEqual(result['numeric_col'].iloc[0], 1)
        self.assertEqual(result['text_col'].iloc[0], '  hello  ')

    def test_strip_newlines(self):
        """Test stripping newlines and tabs from text columns."""
        result = strip_newlines(self.test_df.copy())
        
        # Check that newlines are replaced with spaces
        self.assertEqual(result['text_col'].iloc[1], 'world ')
        # Check that tabs are replaced with 4 spaces
        self.assertEqual(result['text_col'].iloc[2], '    test    ')
        
        # Check that numeric columns are unchanged
        self.assertEqual(result['numeric_col'].iloc[0], 1)

    def test_strip_newlines_custom_replacement(self):
        """Test stripping newlines with custom replacement."""
        result = strip_newlines(self.test_df.copy(), replacement='|')
        
        # Check that newlines are replaced with custom character
        self.assertEqual(result['text_col'].iloc[1], 'world|')

    def test_trim_whitespace(self):
        """Test trimming whitespace from text columns."""
        result = trim_whitespace(self.test_df.copy())
        
        # Check that whitespace is trimmed
        self.assertEqual(result['text_col'].iloc[0], 'hello')
        
        # Check that numeric columns are unchanged
        self.assertEqual(result['numeric_col'].iloc[0], 1)

    def test_process_dataframe_all_options(self):
        """Test processing DataFrame with all options enabled."""
        # Create mock args with all processing options enabled
        args = MagicMock()
        args.iso_dates = True
        args.no_strip_newlines = False
        args.trim = True
        
        result = process_dataframe(self.test_df.copy(), args)
        
        # Check that all processing steps were applied
        self.assertIsInstance(result['date_col'].iloc[0], str)
        self.assertEqual(result['text_col'].iloc[0], 'hello')
        # With trim enabled, trailing space from newline replacement is removed
        self.assertEqual(result['text_col'].iloc[1], 'world')

    def test_process_dataframe_no_options(self):
        """Test processing DataFrame with no options."""
        args = MagicMock()
        args.iso_dates = False
        args.no_strip_newlines = True
        args.trim = False
        
        result = process_dataframe(self.test_df.copy(), args)
        
        # Check that minimal processing was done (just NaN handling)
        self.assertEqual(result['text_col'].iloc[0], '  hello  ')


class TestFileOperations(unittest.TestCase):
    """Test file reading and writing operations."""

    def setUp(self):
        """Set up test files."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        
        # Create a test Excel file
        self.test_data = pd.DataFrame({
            'Name': ['Alice', 'Bob', 'Charlie'],
            'Age': [25, 30, 35],
            'City': ['New York', 'Los Angeles', 'Chicago']
        })
        
        self.excel_file = self.temp_path / 'test.xlsx'
        self.test_data.to_excel(self.excel_file, index=False, engine='openpyxl')

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_read_sheet_default(self):
        """Test reading Excel sheet with default options."""
        result = read_sheet(self.excel_file, None, False)
        
        # When no sheet is specified, result is a dict of sheet_name -> DataFrame
        if isinstance(result, dict):
            sheet_name = list(result.keys())[0]
            df = result[sheet_name]
        else:
            df = result
            
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 3)
        self.assertEqual(list(df.columns), ['Name', 'Age', 'City'])
        self.assertEqual(df['Name'].iloc[0], 'Alice')

    def test_read_sheet_as_text(self):
        """Test reading Excel sheet as text."""
        result = read_sheet(self.excel_file, None, True)
        
        # When no sheet is specified, result is a dict of sheet_name -> DataFrame
        if isinstance(result, dict):
            sheet_name = list(result.keys())[0]
            df = result[sheet_name]
        else:
            df = result
            
        self.assertIsInstance(df, pd.DataFrame)
        # Ages should be read as strings when as_text=True
        self.assertIsInstance(df['Age'].iloc[0], str)
        self.assertEqual(df['Age'].iloc[0], '25')

    def test_to_csv_default(self):
        """Test CSV export with default options."""
        csv_file = self.temp_path / 'output.csv'
        to_csv(self.test_data, csv_file)
        
        self.assertTrue(csv_file.exists())
        
        # Read back and verify
        result = pd.read_csv(csv_file)
        self.assertEqual(len(result), 3)
        self.assertEqual(result['Name'].iloc[0], 'Alice')

    def test_to_csv_custom_options(self):
        """Test CSV export with custom options."""
        csv_file = self.temp_path / 'output_custom.csv'
        to_csv(self.test_data, csv_file, delimiter='\t', quoting='minimal', encoding='utf-8')
        
        self.assertTrue(csv_file.exists())
        
        # Read back with tab delimiter
        result = pd.read_csv(csv_file, sep='\t')
        self.assertEqual(len(result), 3)
        self.assertEqual(result['Name'].iloc[0], 'Alice')


class TestArgumentParsing(unittest.TestCase):
    """Test command-line argument parsing."""

    def test_create_parser(self):
        """Test parser creation and basic functionality."""
        parser = create_parser()
        
        # Test with minimal arguments
        args = parser.parse_args(['input.xlsx'])
        self.assertEqual(args.input, Path('input.xlsx'))
        self.assertIsNone(args.output)
        self.assertEqual(args.delimiter, ',')
        self.assertEqual(args.quoting, 'all')

    def test_parser_all_options(self):
        """Test parser with all options."""
        parser = create_parser()
        
        args = parser.parse_args([
            'input.xlsx',
            '-o', 'output.csv',
            '--sheet', '1',
            '--all-sheets',
            '--delimiter', '\t',
            '--quoting', 'minimal',
            '--encoding', 'utf-8',
            '--line-terminator', '\n',
            '--no-strip-newlines',
            '--trim',
            '--iso-dates',
            '--as-text'
        ])
        
        self.assertEqual(args.input, Path('input.xlsx'))
        self.assertEqual(args.output, Path('output.csv'))
        self.assertEqual(args.sheet, '1')
        self.assertTrue(args.all_sheets)
        self.assertEqual(args.delimiter, '\t')
        self.assertEqual(args.quoting, 'minimal')
        self.assertEqual(args.encoding, 'utf-8')
        self.assertEqual(args.line_terminator, '\n')
        self.assertTrue(args.no_strip_newlines)
        self.assertTrue(args.trim)
        self.assertTrue(args.iso_dates)
        self.assertTrue(args.as_text)

    def test_get_sheet_parameter(self):
        """Test sheet parameter parsing."""
        # Test numeric string conversion
        args = MagicMock()
        args.all_sheets = False
        args.sheet = '1'
        result = get_sheet_parameter(args)
        self.assertEqual(result, 1)
        
        # Test string sheet name
        args.sheet = 'Sheet1'
        result = get_sheet_parameter(args)
        self.assertEqual(result, 'Sheet1')
        
        # Test all sheets mode
        args.all_sheets = True
        args.sheet = None
        result = get_sheet_parameter(args)
        self.assertIsNone(result)


class TestValidation(unittest.TestCase):
    """Test input validation."""

    def setUp(self):
        """Set up test files."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        
        # Create a test file
        self.existing_file = self.temp_path / 'exists.xlsx'
        self.existing_file.touch()

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_validate_args_existing_file(self):
        """Test validation with existing file."""
        args = MagicMock()
        args.input = self.existing_file
        
        # Should not raise an exception
        try:
            validate_args(args)
        except SystemExit as e:
            self.fail(f"validate_args raised SystemExit unexpectedly: {e}")
            raise  # NOSONAR python:S5754

    def test_validate_args_missing_file(self):
        """Test validation with missing file."""
        args = MagicMock()
        args.input = self.temp_path / 'missing.xlsx'
        
        # Should exit with error
        with self.assertRaises(SystemExit) as cm:
            validate_args(args)
        self.assertEqual(cm.exception.code, 1)


class TestMultiSheetHandling(unittest.TestCase):
    """Test handling of multi-sheet Excel files."""

    def setUp(self):
        """Set up multi-sheet test file."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        
        # Create multi-sheet Excel file
        self.excel_file = self.temp_path / 'multi_sheet.xlsx'
        
        with pd.ExcelWriter(self.excel_file, engine='openpyxl') as writer:
            pd.DataFrame({'A': [1, 2], 'B': [3, 4]}).to_excel(writer, sheet_name='Sheet1', index=False)
            pd.DataFrame({'X': [5, 6], 'Y': [7, 8]}).to_excel(writer, sheet_name='Sheet2', index=False)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_process_all_sheets(self):
        """Test processing all sheets to separate files."""
        # Read all sheets
        data = read_sheet(self.excel_file, None, False)
        self.assertIsInstance(data, dict)
        self.assertIn('Sheet1', data)
        self.assertIn('Sheet2', data)
        
        # Mock args for all sheets processing
        args = MagicMock()
        args.output = self.temp_path / 'output'
        args.input = self.excel_file
        args.iso_dates = False
        args.no_strip_newlines = True
        args.trim = False
        args.quoting = 'all'
        args.encoding = 'utf-8-sig'
        
        process_all_sheets(data, args, ',', '\r\n')
        
        # Check that output files were created
        expected_files = [
            self.temp_path / 'output' / 'multi_sheet__Sheet1.csv',
            self.temp_path / 'output' / 'multi_sheet__Sheet2.csv'
        ]
        
        for file in expected_files:
            self.assertTrue(file.exists())

    def test_process_single_sheet_from_multi(self):
        """Test processing single sheet from multi-sheet file."""
        # Read specific sheet
        data = read_sheet(self.excel_file, 'Sheet2', False)
        self.assertIsInstance(data, pd.DataFrame)
        self.assertEqual(list(data.columns), ['X', 'Y'])
        
        # Mock args for single sheet processing
        args = MagicMock()
        args.output = self.temp_path / 'single_output.csv'
        args.input = self.excel_file
        args.iso_dates = False
        args.no_strip_newlines = True
        args.trim = False
        args.quoting = 'all'
        args.encoding = 'utf-8-sig'
        
        process_single_sheet(data, args, ',', '\r\n')
        
        # Check that output file was created
        self.assertTrue(args.output.exists())
        
        # Verify content
        result = pd.read_csv(args.output)
        self.assertEqual(list(result.columns), ['X', 'Y'])
        self.assertEqual(result['X'].iloc[0], 5)


class TestErrorHandling(unittest.TestCase):
    """Test error handling scenarios."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_process_all_sheets_no_output(self):
        """Test all sheets processing without output directory."""
        args = MagicMock()
        args.output = None
        
        with self.assertRaises(SystemExit) as cm:
            process_all_sheets({'Sheet1': pd.DataFrame()}, args, ',', '\r\n')
        self.assertEqual(cm.exception.code, 2)

    def test_process_all_sheets_single_sheet_data(self):
        """Test all sheets processing with single sheet data."""
        args = MagicMock()
        args.output = self.temp_path / 'output'
        
        # The function expects a dict but we're testing what happens when it gets a DataFrame
        # This should cause a SystemExit with code 3
        single_sheet_data = pd.DataFrame()  # This is intentionally wrong type for the test
        with self.assertRaises(SystemExit) as cm:
            process_all_sheets(single_sheet_data, args, ',', '\r\n')  # NOSONAR python:S5655
        self.assertEqual(cm.exception.code, 3)


if __name__ == '__main__':
    unittest.main()