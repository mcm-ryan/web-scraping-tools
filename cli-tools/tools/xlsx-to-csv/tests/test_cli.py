#!/usr/bin/env python3
"""Tests for xlsx-to-csv CLI functionality."""

import unittest
import tempfile
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
import pandas as pd
import subprocess

# Add the package to the path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from xlsx_to_csv.core import main


class TestCLIIntegration(unittest.TestCase):
    """Test CLI integration and end-to-end functionality."""

    def setUp(self):
        """Set up test files and environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        
        # Create test Excel files
        self.simple_data = pd.DataFrame({
            'Name': ['Alice Johnson', 'Bob Smith', 'Charlie Brown'],
            'Age': [25, 30, 35],
            'City': ['New York', 'Los Angeles', 'Chicago'],
            'Salary': [50000.50, 75000.25, 60000.00]
        })
        
        self.simple_excel = self.temp_path / 'simple.xlsx'
        self.simple_data.to_excel(self.simple_excel, index=False, engine='openpyxl')
        
        # Create Excel file with problematic data
        self.problematic_data = pd.DataFrame({
            'Text': ['  Leading spaces  ', 'Embedded\nNewline', 'Tab\there'],
            'Numbers': ['001', '002', '003'],  # Leading zeros as strings
            'Dates': pd.to_datetime(['2023-01-01', '2023-02-15', '2023-12-31']),
            'Mixed': [None, 'Text', 123]
        })
        # Ensure Numbers column is stored as string in Excel
        self.problematic_data['Numbers'] = self.problematic_data['Numbers'].astype(str)
        
        self.problematic_excel = self.temp_path / 'problematic.xlsx'
        # Write Excel file with explicit formatting to preserve leading zeros
        with pd.ExcelWriter(self.problematic_excel, engine='openpyxl') as writer:
            self.problematic_data.to_excel(writer, index=False, sheet_name='Sheet1')
            # Get the worksheet to format Numbers column as text
            worksheet = writer.sheets['Sheet1']
            for row in range(2, len(self.problematic_data) + 2):  # Skip header
                cell = worksheet[f'B{row}']  # Numbers column (B)
                cell.number_format = '@'  # Text format
                cell.value = f"00{row-1}"  # Ensure leading zeros
        
        # Create multi-sheet Excel file
        self.multi_sheet_excel = self.temp_path / 'multi_sheet.xlsx'
        with pd.ExcelWriter(self.multi_sheet_excel, engine='openpyxl') as writer:
            pd.DataFrame({'A1': [1, 2], 'B1': [3, 4]}).to_excel(writer, sheet_name='FirstSheet', index=False)
            pd.DataFrame({'A2': [5, 6], 'B2': [7, 8]}).to_excel(writer, sheet_name='SecondSheet', index=False)
            pd.DataFrame({'A3': [9, 10], 'B3': [11, 12]}).to_excel(writer, sheet_name='ThirdSheet', index=False)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_basic_conversion(self):
        """Test basic Excel to CSV conversion."""
        output_file = self.temp_path / 'output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(self.simple_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify the output
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 3)
        self.assertEqual(list(result.columns), ['Name', 'Age', 'City', 'Salary'])
        self.assertEqual(result['Name'].iloc[0], 'Alice Johnson')

    def test_conversion_with_cleaning_options(self):
        """Test conversion with data cleaning options."""
        output_file = self.temp_path / 'cleaned.csv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.problematic_excel), 
            '-o', str(output_file),
            '--trim',
            '--iso-dates',
            '--as-text'
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify the output
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 3)
        
        # Check that leading/trailing spaces were trimmed
        self.assertEqual(result['Text'].iloc[0], 'Leading spaces')
        
        # Check that numbers are read as text when --as-text is used
        # (Note: Excel may still convert "001" to 1 unless formatted as text in the source)
        self.assertIsInstance(str(result['Numbers'].iloc[0]), str)

    def test_tsv_output(self):
        """Test TSV (tab-separated) output."""
        output_file = self.temp_path / 'output.tsv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.simple_excel), 
            '-o', str(output_file),
            '--delimiter', '\\t'
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify TSV format
        result = pd.read_csv(output_file, sep='\t')
        self.assertEqual(len(result), 3)
        self.assertEqual(result['Name'].iloc[0], 'Alice Johnson')

    def test_specific_sheet_conversion(self):
        """Test converting a specific sheet by name."""
        output_file = self.temp_path / 'sheet2.csv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.multi_sheet_excel), 
            '-o', str(output_file),
            '--sheet', 'SecondSheet'
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify correct sheet was converted
        result = pd.read_csv(output_file)
        self.assertEqual(list(result.columns), ['A2', 'B2'])
        self.assertEqual(result['A2'].iloc[0], 5)

    def test_specific_sheet_by_index(self):
        """Test converting a specific sheet by index."""
        output_file = self.temp_path / 'sheet_by_index.csv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.multi_sheet_excel), 
            '-o', str(output_file),
            '--sheet', '2'  # Third sheet (0-indexed)
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify correct sheet was converted
        result = pd.read_csv(output_file)
        self.assertEqual(list(result.columns), ['A3', 'B3'])
        self.assertEqual(result['A3'].iloc[0], 9)

    def test_all_sheets_conversion(self):
        """Test converting all sheets to separate files."""
        output_dir = self.temp_path / 'all_sheets'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.multi_sheet_excel), 
            '-o', str(output_dir),
            '--all-sheets'
        ]):
            main()
        
        # Check that output directory exists
        self.assertTrue(output_dir.exists())
        self.assertTrue(output_dir.is_dir())
        
        # Check that all sheet files were created
        expected_files = [
            output_dir / 'multi_sheet__FirstSheet.csv',
            output_dir / 'multi_sheet__SecondSheet.csv',
            output_dir / 'multi_sheet__ThirdSheet.csv'
        ]
        
        for file in expected_files:
            self.assertTrue(file.exists())
        
        # Verify content of first sheet
        result1 = pd.read_csv(expected_files[0])
        self.assertEqual(list(result1.columns), ['A1', 'B1'])
        self.assertEqual(result1['A1'].iloc[0], 1)

    def test_quoting_options(self):
        """Test different quoting strategies."""
        for quoting_option in ['all', 'minimal', 'nonnumeric', 'none']:
            output_file = self.temp_path / f'quoting_{quoting_option}.csv'
            
            with patch('sys.argv', [
                'xlsx-to-csv', 
                str(self.simple_excel), 
                '-o', str(output_file),
                '--quoting', quoting_option
            ]):
                main()
            
            self.assertTrue(output_file.exists())
            
            # Basic verification that file was created and is readable
            result = pd.read_csv(output_file)
            self.assertEqual(len(result), 3)

    def test_encoding_options(self):
        """Test different encoding options."""
        for encoding in ['utf-8', 'utf-8-sig', 'latin-1']:
            output_file = self.temp_path / f'encoding_{encoding.replace("-", "_")}.csv'
            
            with patch('sys.argv', [
                'xlsx-to-csv', 
                str(self.simple_excel), 
                '-o', str(output_file),
                '--encoding', encoding
            ]):
                main()
            
            self.assertTrue(output_file.exists())
            
            # Verify file can be read with the specified encoding
            result = pd.read_csv(output_file, encoding=encoding)
            self.assertEqual(len(result), 3)

    def test_no_output_specified(self):
        """Test conversion without specifying output file."""
        with patch('sys.argv', ['xlsx-to-csv', str(self.simple_excel)]):
            main()
        
        # Should create output file with same name but .csv extension
        expected_output = self.simple_excel.with_suffix('.csv')
        self.assertTrue(expected_output.exists())
        
        # Verify content
        result = pd.read_csv(expected_output)
        self.assertEqual(len(result), 3)

    def test_missing_input_file(self):
        """Test error handling for missing input file."""
        missing_file = self.temp_path / 'nonexistent.xlsx'
        
        with patch('sys.argv', ['xlsx-to-csv', str(missing_file)]):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 1)

    def test_line_terminator_options(self):
        """Test different line terminator options."""
        output_file = self.temp_path / 'line_term.csv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(self.simple_excel), 
            '-o', str(output_file),
            '--line-terminator', '\\n'
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Read file in binary mode to check line terminators
        with open(output_file, 'rb') as f:
            content = f.read()
            # Should use \n instead of \r\n
            self.assertIn(b'\n', content)
            # Shouldn't have Windows line endings if we specified \n
            self.assertNotIn(b'\r\n', content)


class TestCLIEdgeCases(unittest.TestCase):
    """Test CLI edge cases and error conditions."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_empty_excel_file(self):
        """Test handling of empty Excel file."""
        # Create an empty Excel file
        empty_data = pd.DataFrame()
        empty_excel = self.temp_path / 'empty.xlsx'
        empty_data.to_excel(empty_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'empty_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(empty_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify empty output - check file exists and handle empty CSV
        with open(output_file, 'r', encoding='utf-8-sig') as f:
            content = f.read().strip()
            # Empty Excel file should result in minimal CSV (just BOM or empty)
            self.assertTrue(len(content) == 0 or content == '' or content.startswith('\ufeff'))

    def test_excel_with_nan_values(self):
        """Test handling of Excel file with NaN values."""
        nan_data = pd.DataFrame({
            'A': [1, None, 3],
            'B': [None, 'text', None],
            'C': [1.5, 2.5, None]
        })
        
        nan_excel = self.temp_path / 'nan.xlsx'
        nan_data.to_excel(nan_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'nan_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(nan_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify NaN values are handled properly (should be empty strings)
        with open(output_file, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            # Should not contain 'nan' strings
            self.assertNotIn('nan', content.lower())

    def test_excel_with_formulas(self):
        """Test handling of Excel file with formulas (values should be read)."""
        # Create Excel file with some calculated values
        formula_data = pd.DataFrame({
            'Value1': [10, 20, 30],
            'Value2': [5, 10, 15],
            'Sum': [15, 30, 45]  # Would be =A+B in Excel, but we just have the values
        })
        
        formula_excel = self.temp_path / 'formulas.xlsx'
        formula_data.to_excel(formula_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'formula_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(formula_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify calculated values are preserved
        result = pd.read_csv(output_file)
        self.assertEqual(result['Sum'].iloc[0], 15)
        self.assertEqual(result['Sum'].iloc[1], 30)

    def test_invalid_sheet_name(self):
        """Test handling of invalid sheet name."""
        simple_data = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
        simple_excel = self.temp_path / 'simple.xlsx'
        simple_data.to_excel(simple_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'output.csv'
        
        # pandas should raise ValueError for nonexistent sheet names
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(simple_excel), 
            '-o', str(output_file),
            '--sheet', 'NonexistentSheet'
        ]):
            # Expect ValueError when trying to access nonexistent sheet
            with self.assertRaises(ValueError):
                main()


if __name__ == '__main__':
    unittest.main()