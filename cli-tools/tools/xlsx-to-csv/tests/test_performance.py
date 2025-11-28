#!/usr/bin/env python3
"""Performance and stress tests for xlsx-to-csv."""

import unittest
import tempfile
import sys
import os
import time
from pathlib import Path
import pandas as pd
import numpy as np
from unittest.mock import patch

# Add the package to the path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from xlsx_to_csv.core import main, read_sheet, to_csv


class TestPerformance(unittest.TestCase):
    """Test performance with various file sizes and complexities."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_large_file_performance(self):
        """Test performance with a moderately large Excel file."""
        # Create a file with 10,000 rows and 10 columns
        rng = np.random.default_rng(42)  # For reproducible results
        
        large_data = pd.DataFrame({
            f'Column_{i}': rng.integers(0, 1000, 10000) if i % 2 == 0 
                          else [f'Text_{j}_{i}' for j in range(10000)]
            for i in range(10)
        })
        
        large_excel = self.temp_path / 'large.xlsx'
        print(f"Creating large Excel file with {len(large_data)} rows...")
        
        start_time = time.time()
        large_data.to_excel(large_excel, index=False, engine='openpyxl')
        creation_time = time.time() - start_time
        print(f"Excel file creation took {creation_time:.2f} seconds")
        
        # Test conversion performance
        output_file = self.temp_path / 'large_output.csv'
        
        start_time = time.time()
        with patch('sys.argv', ['xlsx-to-csv', str(large_excel), '-o', str(output_file)]):
            main()
        conversion_time = time.time() - start_time
        
        print(f"Conversion took {conversion_time:.2f} seconds")
        
        # Verify the output
        self.assertTrue(output_file.exists())
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 10000)
        self.assertEqual(len(result.columns), 10)
        
        # Performance assertion (should complete within reasonable time)
        self.assertLess(conversion_time, 30.0, "Conversion took too long")

    def test_wide_file_performance(self):
        """Test performance with a file having many columns."""
        # Create a file with 100 columns and 1,000 rows
        rng = np.random.default_rng(42)  # For reproducible results
        wide_data = pd.DataFrame({
            f'Col_{i:03d}': rng.integers(0, 100, 1000)
            for i in range(100)
        })
        
        wide_excel = self.temp_path / 'wide.xlsx'
        print(f"Creating wide Excel file with {len(wide_data.columns)} columns...")
        
        start_time = time.time()
        wide_data.to_excel(wide_excel, index=False, engine='openpyxl')
        creation_time = time.time() - start_time
        print(f"Wide Excel file creation took {creation_time:.2f} seconds")
        
        # Test conversion performance
        output_file = self.temp_path / 'wide_output.csv'
        
        start_time = time.time()
        with patch('sys.argv', ['xlsx-to-csv', str(wide_excel), '-o', str(output_file)]):
            main()
        conversion_time = time.time() - start_time
        
        print(f"Wide file conversion took {conversion_time:.2f} seconds")
        
        # Verify the output
        self.assertTrue(output_file.exists())
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 1000)
        self.assertEqual(len(result.columns), 100)
        
        # Performance assertion
        self.assertLess(conversion_time, 20.0, "Wide file conversion took too long")

    def test_multi_sheet_performance(self):
        """Test performance with multiple sheets."""
        # Create Excel file with 10 sheets
        multi_sheet_excel = self.temp_path / 'multi_perf.xlsx'
        
        rng = np.random.default_rng(42)  # For reproducible results
        start_time = time.time()
        with pd.ExcelWriter(multi_sheet_excel, engine='openpyxl') as writer:
            for i in range(10):
                sheet_data = pd.DataFrame({
                    'ID': range(1000),
                    'Value': rng.standard_normal(1000),
                    'Category': [f'Cat_{j % 5}' for j in range(1000)],
                    'Description': [f'Description for row {j} in sheet {i}' for j in range(1000)]
                })
                sheet_data.to_excel(writer, sheet_name=f'Sheet_{i+1}', index=False)
        
        creation_time = time.time() - start_time
        print(f"Multi-sheet Excel creation took {creation_time:.2f} seconds")
        
        # Test converting all sheets
        output_dir = self.temp_path / 'multi_output'
        
        start_time = time.time()
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(multi_sheet_excel), 
            '-o', str(output_dir),
            '--all-sheets'
        ]):
            main()
        conversion_time = time.time() - start_time
        
        print(f"Multi-sheet conversion took {conversion_time:.2f} seconds")
        
        # Verify all sheets were converted
        self.assertTrue(output_dir.exists())
        csv_files = list(output_dir.glob('*.csv'))
        self.assertEqual(len(csv_files), 10)
        
        # Verify content of first sheet
        first_sheet = output_dir / 'multi_perf__Sheet_1.csv'
        self.assertTrue(first_sheet.exists())
        
        result = pd.read_csv(first_sheet)
        self.assertEqual(len(result), 1000)
        
        # Performance assertion
        self.assertLess(conversion_time, 45.0, "Multi-sheet conversion took too long")


class TestStressConditions(unittest.TestCase):
    """Test edge cases and stress conditions."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_very_long_strings(self):
        """Test handling of very long strings in cells."""
        # Create data with very long strings
        long_strings = [
            'A' * 1000,  # 1000 character string
            'B' * 5000,  # 5000 character string
            'C' * 10000, # 10000 character string
        ]
        
        long_string_data = pd.DataFrame({
            'ID': [1, 2, 3],
            'LongText': long_strings,
            'Normal': ['short', 'text', 'here']
        })
        
        long_excel = self.temp_path / 'long_strings.xlsx'
        long_string_data.to_excel(long_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'long_strings_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(long_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify long strings were preserved
        result = pd.read_csv(output_file)
        self.assertEqual(len(result['LongText'].iloc[0]), 1000)
        self.assertEqual(len(result['LongText'].iloc[1]), 5000)
        self.assertEqual(len(result['LongText'].iloc[2]), 10000)

    def test_special_characters(self):
        """Test handling of special characters and Unicode."""
        special_data = pd.DataFrame({
            'Unicode': ['Hello 世界', 'Café ☕', '🚀 Rocket', 'Ñoño'],
            'Quotes': ['"Double quotes"', "'Single quotes'", 'Mix"ed\'quotes', '""Multiple""'],
            'Delimiters': ['Contains,comma', 'Contains\ttab', 'Contains;semicolon', 'Contains|pipe'],
            'Newlines': ['Line1\nLine2', 'CR\rChar', 'Both\r\nTypes', 'None here'],
            'Special': ['&<>{}[]', '~!@#$%^&*()', '+=_-|\\/?', '`´¨^°']
        })
        
        special_excel = self.temp_path / 'special_chars.xlsx'
        special_data.to_excel(special_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'special_output.csv'
        
        with patch('sys.argv', [
            'xlsx-to-csv', 
            str(special_excel), 
            '-o', str(output_file),
            '--trim'  # Test with cleaning option
        ]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify special characters were handled
        result = pd.read_csv(output_file)
        self.assertEqual(result['Unicode'].iloc[0], 'Hello 世界')
        self.assertIn('Café', result['Unicode'].iloc[1])
        
        # Verify newlines were stripped (default behavior)
        self.assertNotIn('\n', result['Newlines'].iloc[0])
        self.assertNotIn('\r', result['Newlines'].iloc[1])

    def test_numeric_edge_cases(self):
        """Test handling of numeric edge cases."""
        numeric_data = pd.DataFrame({
            'Integers': [0, -1, 999999999999999999, -999999999999999999],
            'Floats': [0.0, -0.0, 1.234567890123456, 9.876543210987654e-10],
            'Scientific': [1e10, 1e-10, 1.23e15, -4.56e-20],
            'Special': ['inf', '-inf', np.nan, None]  # Use string representation of inf to avoid Excel conversion issues
        })
        
        numeric_excel = self.temp_path / 'numeric_edge.xlsx'
        numeric_data.to_excel(numeric_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'numeric_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(numeric_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify the file can be read back
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 4)
        
        # Check that inf values are handled properly (could be string or float inf)
        special_val = result['Special'].iloc[0]
        self.assertTrue(str(special_val).lower() == 'inf' or np.isinf(special_val))

    def test_mixed_data_types(self):
        """Test handling of mixed data types in same column."""
        mixed_data = pd.DataFrame({
            'Mixed': [
                'Text',
                123,
                45.67,
                pd.Timestamp('2023-01-01'),
                True,
                None,
                'More text',
                -89
            ],
            'Consistent': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
        })
        
        mixed_excel = self.temp_path / 'mixed_types.xlsx'
        mixed_data.to_excel(mixed_excel, index=False, engine='openpyxl')
        
        output_file = self.temp_path / 'mixed_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(mixed_excel), '-o', str(output_file)]):
            main()
        
        self.assertTrue(output_file.exists())
        
        # Verify mixed types are handled consistently
        result = pd.read_csv(output_file)
        self.assertEqual(len(result), 8)
        self.assertEqual(result['Consistent'].iloc[0], 'A')

    def test_memory_usage(self):
        """Test memory usage with moderately large file."""
        import psutil
        import gc
        
        # Get initial memory usage
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create moderately large dataset (50,000 rows, 20 columns)
        rng = np.random.default_rng(42)  # For reproducible results
        large_data = pd.DataFrame({
            f'Col_{i}': [f'Value_{j}_{i}' if i % 3 == 0 else j * i + rng.integers(0, 1000)
                        for j in range(5000)]  # Reduced size for faster testing
            for i in range(20)
        })
        
        large_excel = self.temp_path / 'memory_test.xlsx'
        large_data.to_excel(large_excel, index=False, engine='openpyxl')
        
        # Clear DataFrame from memory
        del large_data
        gc.collect()
        
        # Test conversion
        output_file = self.temp_path / 'memory_output.csv'
        
        with patch('sys.argv', ['xlsx-to-csv', str(large_excel), '-o', str(output_file)]):
            main()
        
        # Check final memory usage
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        print(f"Memory usage increased by {memory_increase:.2f} MB")
        
        # Verify output was created
        self.assertTrue(output_file.exists())
        
        # Memory increase should be reasonable (less than 1GB for this test)
        self.assertLess(memory_increase, 1024, "Memory usage increase is too high")


if __name__ == '__main__':
    # Run tests with increased verbosity for performance info
    unittest.main(verbosity=2)