# Testing Guide for xlsx-to-csv

This document describes the comprehensive testing suite for the xlsx-to-csv tool, including how to run tests, what is tested, and how to add new tests.

## Overview

The testing suite has been significantly expanded to provide comprehensive coverage of the xlsx-to-csv functionality, including:

- **Basic functionality tests** - Package imports, version, core functions
- **Core functionality tests** - Data processing, file operations, argument parsing
- **CLI integration tests** - End-to-end command-line interface testing
- **Performance tests** - Large file handling, memory usage, stress conditions
- **Edge case tests** - Error handling, special characters, malformed data

## Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── test_basic.py              # Basic functionality and quick integration
├── test_core.py               # Core module comprehensive tests
├── test_cli.py                # CLI integration and end-to-end tests
├── test_performance.py        # Performance and stress tests
└── run_tests.py              # Custom test runner with enhanced features
```

## Running Tests

### Method 1: PowerShell Script (Recommended for Windows)

The easiest way to run tests is using the PowerShell script:

```powershell
# Run all tests (default)
.\test.ps1

# Run specific test suite
.\test.ps1 basic
.\test.ps1 core
.\test.ps1 cli
.\test.ps1 performance
.\test.ps1 quick

# Run with options
.\test.ps1 core -Verbosity 2
.\test.ps1 all -FailFast
.\test.ps1 -Pytest -Coverage

# Show help
.\test.ps1 -Help
```

### Method 2: Custom Test Runner

Use the custom test runner directly:

```bash
# Run all tests
python tests/run_tests.py

# Run specific suite
python tests/run_tests.py basic
python tests/run_tests.py core -v 2
python tests/run_tests.py quick --failfast

# List available suites
python tests/run_tests.py --list
```

### Method 3: pytest (Alternative)

If you prefer pytest:

```bash
# Install pytest first
pip install pytest pytest-cov

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=xlsx_to_csv --cov-report=html

# Run specific markers
pytest tests/ -m "basic"
pytest tests/ -m "core or cli"
```

### Method 4: Standard unittest

For basic unittest execution:

```bash
# Run individual test files
python -m unittest tests.test_basic
python -m unittest tests.test_core
python -m unittest tests.test_cli

# Run all tests
python -m unittest discover tests/
```

## Test Suites

### Basic Tests (`test_basic.py`)
- Package imports and version verification
- Core function availability
- Simple integration test
- **Duration**: ~5 seconds
- **Use case**: Quick verification during development

### Core Tests (`test_core.py`)
- Data processing functions (normalize_dates, strip_newlines, trim_whitespace)
- File operations (read_sheet, to_csv)
- Argument parsing and validation
- Multi-sheet handling
- Error conditions
- **Duration**: ~30 seconds
- **Use case**: Comprehensive core functionality testing

### CLI Tests (`test_cli.py`)
- End-to-end command-line interface testing
- All CLI options and combinations
- File format options (CSV, TSV)
- Different quoting and encoding strategies
- Multi-sheet processing
- Error handling
- **Duration**: ~60 seconds
- **Use case**: Integration testing and user workflow validation

### Performance Tests (`test_performance.py`)
- Large file handling (10,000+ rows)
- Wide files (100+ columns)
- Multi-sheet performance
- Memory usage monitoring
- Special character handling
- Numeric edge cases
- **Duration**: ~5-10 minutes
- **Use case**: Performance regression testing and optimization

### Quick Suite
A subset of basic and core tests for rapid development cycles:
- **Duration**: ~10 seconds
- **Use case**: Pre-commit testing

## Test Coverage

The test suite covers:

### Functional Areas
- ✅ Data type handling (text, numeric, dates, mixed)
- ✅ Excel file reading (single/multi-sheet, various formats)
- ✅ CSV output generation (all quoting options, encodings)
- ✅ Data cleaning (newline stripping, whitespace trimming, date normalization)
- ✅ Command-line argument processing
- ✅ Error handling and validation
- ✅ Performance with large files
- ✅ Special characters and Unicode
- ✅ Edge cases (empty files, NaN values, formulas)

### Code Coverage
The tests provide comprehensive coverage of:
- All public functions in `core.py`
- All CLI argument combinations
- Error paths and exception handling
- Data processing edge cases

## Adding New Tests

### Test File Organization

When adding new tests, follow this organization:

```python
# tests/test_new_feature.py
import unittest
import tempfile
import sys
import os
from pathlib import Path

# Add package to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from xlsx_to_csv.core import your_function


class TestNewFeature(unittest.TestCase):
    """Test new feature functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
    
    def tearDown(self):
        """Clean up test files."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_your_feature(self):
        """Test your specific feature."""
        # Test implementation
        pass


if __name__ == '__main__':
    unittest.main()
```

### Test Naming Conventions

- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`
- Use descriptive names: `test_excel_with_unicode_characters`

### Test Categories

Mark tests with appropriate categories:

```python
import pytest

@pytest.mark.basic
def test_simple_function():
    pass

@pytest.mark.performance
@pytest.mark.slow
def test_large_file_processing():
    pass
```

### Best Practices

1. **Use temporary files**: Always use `tempfile` for file operations
2. **Clean up resources**: Implement proper setUp/tearDown
3. **Test edge cases**: Include None, empty, and malformed inputs
4. **Verify output**: Check both success and failure conditions
5. **Performance awareness**: Mark slow tests appropriately
6. **Error testing**: Verify proper error messages and exit codes

## Dependencies

The test suite requires:

```
# Runtime dependencies
pandas>=1.3.0
openpyxl>=3.0.0
numpy>=1.20.0

# Testing dependencies (optional)
pytest>=6.0
pytest-cov
psutil  # For memory usage testing
```

## Continuous Integration

The test suite is designed to work in CI environments:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  run: |
    pip install -e .
    python tests/run_tests.py all -v 2
    
# Or with pytest
- name: Run tests with coverage
  run: |
    pip install pytest pytest-cov
    pytest tests/ --cov=xlsx_to_csv --cov-report=xml
```

## Performance Benchmarks

Expected performance for common operations:

| Operation | File Size | Expected Time |
|-----------|-----------|---------------|
| Basic conversion | 1,000 rows × 10 cols | <2 seconds |
| Large file | 10,000 rows × 10 cols | <10 seconds |
| Wide file | 1,000 rows × 100 cols | <5 seconds |
| Multi-sheet (10 sheets) | 1,000 rows × 5 cols each | <15 seconds |

Tests will fail if performance degrades significantly beyond these benchmarks.

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure you're running from the correct directory
2. **Missing dependencies**: Run `pip install pandas openpyxl numpy`
3. **Permission errors**: Check write permissions in temp directories
4. **Memory errors**: Reduce test data size or skip performance tests
5. **Timeout errors**: Increase timeout values in test configuration

### Debug Mode

For detailed debugging:

```bash
# Maximum verbosity
python tests/run_tests.py core -v 2

# Stop on first failure
python tests/run_tests.py all --failfast

# Run single test
python -m unittest tests.test_core.TestDataProcessing.test_normalize_dates -v
```

## Contributing

When contributing new features:

1. Add corresponding tests to appropriate test file
2. Ensure all existing tests pass
3. Add performance tests for significant features
4. Update this documentation if needed
5. Run the full test suite before submitting

The comprehensive test suite ensures that xlsx-to-csv remains reliable, performant, and maintainable as it evolves.