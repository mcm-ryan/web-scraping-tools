# xlsx-to-csv

A robust Excel to CSV converter with advanced options for data cleaning and formatting.

## Features

- Convert Excel (.xlsx) files to CSV format
- Support for multiple sheets (export all or specific sheet)
- Customizable CSV output options:
  - Field delimiters (comma, tab, custom)
  - Quoting strategies (all, minimal, nonnumeric, none)
  - Encoding options (UTF-8, UTF-8-BOM, etc.)
  - Line terminators (Windows, Unix, custom)
- Data cleaning options:
  - Strip embedded newlines from cells
  - Trim whitespace from text fields
  - Normalize datetime columns to ISO 8601 format
  - Preserve text formatting (leading zeros, etc.)

## Installation

### From the parent repository
```bash
cd python-tools
pip install ./tools/xlsx-to-csv
```

### Development installation
```bash
cd python-tools/tools/xlsx-to-csv
pip install -e ".[dev]"
```

The development installation includes additional tools:
- `pytest` - Advanced test runner with better reporting
- `black` - Code formatter
- `flake8` - Code linter
- `mypy` - Static type checker
- `psutil` - System monitoring for performance tests

## Testing

This package includes a comprehensive test suite with multiple testing options:

### Quick Testing (Recommended)
```bash
# Windows PowerShell (recommended)
.\test.ps1 quick

# Or using Python directly
python tests/run_tests.py quick
```

### Full Test Suite
```bash
# Run all test categories
.\test.ps1 all

# Run specific test categories
.\test.ps1 basic    # Basic functionality
.\test.ps1 core     # Core data processing
.\test.ps1 cli      # Command-line interface
.\test.ps1 performance  # Performance tests

# With additional options
.\test.ps1 core -Verbosity 2    # Verbose output
.\test.ps1 all -FailFast        # Stop on first failure
```

### Using pytest (Alternative)
```bash
pip install pytest pytest-cov
.\test.ps1 -Pytest -Coverage
```

For detailed testing information, see [TESTING.md](TESTING.md).

## Usage

After installation, you can use the `xlsx-to-csv` command from anywhere:

```bash
# Basic usage - convert first sheet to CSV
xlsx-to-csv input.xlsx

# Specify output file
xlsx-to-csv input.xlsx -o output.csv

# Convert specific sheet
xlsx-to-csv input.xlsx -s "Sheet2"

# Convert all sheets to separate CSV files
xlsx-to-csv input.xlsx --all-sheets -o output_directory/

# Create TSV (tab-separated) file
xlsx-to-csv input.xlsx --delimiter "\t"

# Advanced options
xlsx-to-csv input.xlsx --trim --iso-dates --quoting minimal
```

## Command-line Options

- `input`: Path to Excel (.xlsx) file
- `-o, --output`: Output CSV path (or directory if --all-sheets)
- `-s, --sheet`: Sheet name or index (0-based)
- `--all-sheets`: Export each sheet to its own CSV
- `--delimiter`: Field delimiter (default: ',', use '\t' for TSV)
- `--quoting`: CSV quoting strategy (all, minimal, nonnumeric, none)
- `--encoding`: File encoding (default: utf-8-sig for Excel compatibility)
- `--line-terminator`: Line terminator (default: \r\n for Windows)
- `--no-strip-newlines`: Disable stripping embedded CR/LF within cells
- `--trim`: Trim leading/trailing whitespace from text cells
- `--iso-dates`: Normalize datetime columns to ISO 8601 strings
- `--as-text`: Read all cells as text to preserve formatting/leading zeros

## Examples

```bash
# Convert Excel file to CSV with all fields quoted
xlsx-to-csv data.xlsx -o data.csv

# Convert to TSV with minimal quoting
xlsx-to-csv data.xlsx --delimiter "\t" --quoting minimal -o data.tsv

# Convert all sheets, clean data, normalize dates
xlsx-to-csv workbook.xlsx --all-sheets --trim --iso-dates -o output/

# Preserve text formatting (useful for IDs with leading zeros)
xlsx-to-csv data.xlsx --as-text -o data.csv
```

## Requirements

- Python 3.7+
- pandas >= 1.3.0
- openpyxl >= 3.0.0
- numpy >= 1.20.0

## License

Copyright (c) 2025 Buildertrend. All rights reserved.

This software is proprietary and confidential. See [LICENSE](../../../LICENSE) for details.