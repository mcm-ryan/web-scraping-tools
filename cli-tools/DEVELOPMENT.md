# Development Guide

## Quick Start for Developers

### Install all tools with development dependencies
```bash
python scripts/install-all.py --dev
```

### Run all tests
```bash
# Requires dev dependencies to be installed first
python scripts/test-all.py
```

## Development Dependencies

When installing with `--dev` flag, you get these additional tools:

- **pytest** - Advanced test runner with better reporting and plugins
- **black** - Code formatter for consistent Python style  
- **flake8** - Code linter to catch style and logic issues
- **mypy** - Static type checker for better code quality
- **psutil** - System monitoring library for performance tests

## Tool-Specific Development

### xlsx-to-csv

#### Install for development
```bash
cd tools/xlsx-to-csv
pip install -e ".[dev]"
```

#### Run tests
```bash
# Use the PowerShell test runner (recommended for Windows)
.\test.ps1 all

# Or use unittest directly
python tests/run_tests.py all -v 2

# Or use pytest (if available)
pytest tests/ -v
```

#### Test options available
- `core` - Core functionality tests
- `cli` - Command-line interface tests  
- `performance` - Performance and stress tests
- `all` - All test suites

#### Memory usage tests
The performance test suite includes memory usage tests that require `psutil`. With development dependencies installed, these tests will run automatically. Without `psutil`, the memory tests are skipped.

## Pre-Commit Checklist

**Before committing code, developers should run:**

### Option 1: Automated Pre-commit Script (Recommended)
```bash
# Install dev dependencies (if not already done)
python scripts/install-all.py --dev

# Run comprehensive pre-commit validation
python scripts/pre-commit.py
```

### Option 2: Manual Testing
```bash
# 1. Install with development dependencies (if not already done)
python scripts/install-all.py --dev

# 2. Run all tests to ensure nothing is broken
python scripts/test-all.py

# 3. For xlsx-to-csv specifically, you can also run:
cd tools/xlsx-to-csv
.\test.ps1 all

# 4. Check code style (optional but recommended)
python -m flake8 xlsx_to_csv/ --max-line-length=120
python -m black xlsx_to_csv/ --check
```

**Expected results:**
- All tests should pass (40/40 for xlsx-to-csv)
- No critical flake8 errors
- Code follows established patterns

## Code Quality Standards

This project follows strict code quality standards:

- **SonarQube compliance** - All code passes SonarQube quality gates
- **Type hints** - Use type annotations where appropriate
- **Exception handling** - Proper exception handling with reraising when needed
- **Import hygiene** - Use specific imports instead of wildcard imports
- **Modern Python patterns** - Use modern APIs (e.g., numpy.random.Generator vs legacy numpy.random)

📖 **See [docs/COMMON_ISSUES.md](../docs/COMMON_ISSUES.md) for detailed examples of issues to avoid.**

## Testing Standards

- **Comprehensive coverage** - Tests cover happy path, edge cases, and error conditions
- **Performance testing** - Large file handling and memory usage validation
- **Cross-platform compatibility** - Tests work on Windows, macOS, and Linux
- **Development dependencies** - All tests require dev dependencies to be installed

### Testing Workflow

**Repository Level (All Tools):**
```bash
python scripts/test-all.py
# Expected: "All tests passed! 🎉"
```

**Tool-Specific Testing (xlsx-to-csv):**
```bash
cd tools/xlsx-to-csv

# Quick test (recommended)
.\test.ps1 all

# Individual test suites
.\test.ps1 core        # Core functionality (19 tests)
.\test.ps1 cli         # Command-line interface (13 tests)  
.\test.ps1 performance # Performance & stress (8 tests)

# Using pytest directly
pytest tests/ -v

# Using custom test runner
python tests/run_tests.py all -v 2
```

**What to expect:**
- xlsx-to-csv: 40 tests total (100% should pass)
- Performance tests include memory usage validation
- Test run time: ~1-5 seconds depending on system

## Troubleshooting

### "pytest not found!" error
```bash
# Solution: Install development dependencies
python scripts/install-all.py --dev
```

### Tests fail after code changes
```bash
# 1. Check what specific tests are failing
python scripts/test-all.py

# 2. Run individual test categories to isolate issues
cd tools/xlsx-to-csv
.\test.ps1 core        # Test core functionality first
.\test.ps1 cli         # Then CLI interface
.\test.ps1 performance # Finally performance tests

# 3. Run with more verbose output
python tests/run_tests.py all -v 2 --fail-fast
```

### Command-line tool issues
```bash
# If xlsx-to-csv command fails, use module approach:
python -m xlsx_to_csv.core --help

# Or from the tool directory:
cd tools/xlsx-to-csv
python -m xlsx_to_csv.core input.xlsx -o output.csv
```

### Code style issues

**Most issues can be automatically fixed:**
```bash
cd tools/xlsx-to-csv

# 1. Auto-fix formatting (fixes most issues):
python -m black xlsx_to_csv/

# 2. Check for remaining issues:
python -m flake8 xlsx_to_csv/ --max-line-length=120

# 3. Run pre-commit validation to verify:
cd ../..
python scripts/pre-commit.py
```

**Manual fixes needed for:**
- Unused imports (remove manually)
- Complex line length issues (break lines at logical points)
- Variable naming issues