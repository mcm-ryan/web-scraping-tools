"""Enhanced basic tests for xlsx-to-csv functionality."""
import unittest
import sys
import os
import tempfile
from pathlib import Path
import pandas as pd

# Add the package to the path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from xlsx_to_csv import __version__
    from xlsx_to_csv import cli, core
except ImportError:
    __version__ = None
    cli = None
    core = None


class TestBasicFunctionality(unittest.TestCase):
    """Basic functionality tests."""

    def test_version(self):
        """Test that version is defined."""
        self.assertIsNotNone(__version__)
        self.assertEqual(__version__, "1.0.0")

    def test_package_imports(self):
        """Test that core modules can be imported."""
        self.assertIsNotNone(cli, "Failed to import CLI module")
        self.assertIsNotNone(core, "Failed to import core module")

    def test_core_functions_exist(self):
        """Test that core functions are available."""
        # Test that key functions exist
        self.assertTrue(hasattr(core, 'normalize_dates'))
        self.assertTrue(hasattr(core, 'strip_newlines'))  
        self.assertTrue(hasattr(core, 'trim_whitespace'))
        self.assertTrue(hasattr(core, 'read_sheet'))
        self.assertTrue(hasattr(core, 'to_csv'))
        self.assertTrue(hasattr(core, 'create_parser'))
        self.assertTrue(hasattr(core, 'main'))

    def test_parser_creation(self):
        """Test that argument parser can be created."""
        parser = core.create_parser()
        self.assertIsNotNone(parser)
        
        # Test that parser has expected arguments
        help_text = parser.format_help()
        self.assertIn('input', help_text)
        self.assertIn('--output', help_text)
        self.assertIn('--sheet', help_text)
        self.assertIn('--all-sheets', help_text)

    def test_data_processing_functions_callable(self):
        """Test that data processing functions are callable."""
        # Create a simple test DataFrame
        test_df = pd.DataFrame({
            'text': ['  hello  ', 'world\n'],
            'number': [1, 2]
        })
        
        # Test functions don't crash with valid input
        try:
            result1 = core.normalize_dates(test_df.copy())
            self.assertIsInstance(result1, pd.DataFrame)
            
            result2 = core.strip_newlines(test_df.copy())
            self.assertIsInstance(result2, pd.DataFrame)
            
            result3 = core.trim_whitespace(test_df.copy())
            self.assertIsInstance(result3, pd.DataFrame)
            
        except Exception as e:
            self.fail(f"Data processing functions failed: {e}")


class TestQuickIntegration(unittest.TestCase):
    """Quick integration tests."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_simple_excel_to_csv(self):
        """Test basic Excel to CSV conversion functionality."""
        # Create simple test data
        test_data = pd.DataFrame({
            'Name': ['Alice', 'Bob'],
            'Age': [25, 30]
        })
        
        # Create Excel file
        excel_file = self.temp_path / 'test.xlsx'
        test_data.to_excel(excel_file, index=False, engine='openpyxl')
        
        # Test reading (should return dict with sheet names)
        result = core.read_sheet(excel_file, None, False)
        if isinstance(result, dict):
            # Get the first sheet
            sheet_name = list(result.keys())[0]
            df = result[sheet_name]
        else:
            df = result
            
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertEqual(list(df.columns), ['Name', 'Age'])
        
        # Test writing CSV
        csv_file = self.temp_path / 'output.csv'
        core.to_csv(df, csv_file)
        
        self.assertTrue(csv_file.exists())
        
        # Verify CSV content
        csv_result = pd.read_csv(csv_file)
        self.assertEqual(len(csv_result), 2)
        self.assertEqual(csv_result['Name'].iloc[0], 'Alice')


if __name__ == '__main__':
    unittest.main()