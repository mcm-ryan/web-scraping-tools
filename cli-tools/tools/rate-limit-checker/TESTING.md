# Testing Guide for rate-limit-checker

This document describes the comprehensive testing suite for the rate-limit-checker tool, including how to run tests, what is tested, and how to add new tests.

## Overview

The testing suite provides comprehensive coverage of the rate-limit-checker functionality, including:

- **Basic functionality tests** - Package imports, URL validation, parameter validation
- **Core functionality tests** - Rate limit detection, HTTP response handling, statistics calculation
- **CLI integration tests** - Command-line interface testing, argument parsing, exit codes
- **Mocked response tests** - Simulated HTTP responses for reliable testing without network calls

## Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── test_basic.py              # Basic functionality and validation tests
├── test_core.py               # Core module tests with mocked HTTP responses
└── test_cli.py                # CLI integration and argument parsing tests
```

## Running Tests

### Method 1: PowerShell Script (Recommended for Windows)

The easiest way to run tests is using the PowerShell script:

```powershell
# Run quick tests (no network calls)
.\test.ps1 quick

# Run all tests including mocked HTTP responses
.\test.ps1 all

# Run specific test suite
.\test.ps1 basic
.\test.ps1 core
.\test.ps1 cli

# Run with coverage report
.\test.ps1 coverage

# Show help
.\test.ps1 -Help
```

### Method 2: pytest (Direct)

Use pytest directly for more control:

```bash
# Install testing dependencies
pip install pytest pytest-mock responses

# Run all tests
pytest tests/ -v

# Run specific test categories
pytest tests/test_basic.py -v
pytest tests/test_core.py -v
pytest tests/test_cli.py -v

# Run with coverage
pytest tests/ --cov=rate_limit_checker --cov-report=html

# Run tests matching pattern
pytest tests/ -k "test_url" -v
```

### Method 3: Standard unittest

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
- URL validation and normalization
- Parameter validation (num_requests, delay, timeout)
- Input sanitization and error handling
- **Duration**: ~2 seconds
- **Use case**: Quick validation of core functionality

### Core Tests (`test_core.py`)
- Rate limit detection with various HTTP status codes (429, 503, 509)
- Rate limit header parsing and extraction
- Response time calculation and statistics
- Mixed response handling
- **Duration**: ~5 seconds
- **Use case**: Comprehensive core functionality testing with mocked responses

### CLI Tests (`test_cli.py`)
- Command-line argument parsing
- All CLI options and combinations
- Exit code validation
- Error handling (invalid arguments, network errors)
- **Duration**: ~3 seconds
- **Use case**: Command-line interface validation

## Test Coverage

The test suite covers:

### Functional Areas
- ✅ URL validation and normalization
- ✅ HTTP request handling (mocked)
- ✅ Rate limit detection (status codes and headers)
- ✅ Response time calculation
- ✅ Statistics generation and reporting
- ✅ Command-line argument processing
- ✅ Error handling and validation
- ✅ Exit code behavior

### Code Coverage
The tests provide comprehensive coverage of:
- All public functions in `core.py`
- All CLI argument combinations
- Error paths and exception handling
- Rate limit detection logic

## Mocked Testing

The core tests use the `responses` library to mock HTTP responses, allowing for:
- **Reliable testing** without depending on external services
- **Predictable scenarios** for rate limiting detection
- **Fast execution** without network delays
- **Comprehensive coverage** of different response patterns

Example mocked scenarios:
- Successful requests (200 OK)
- Rate limited requests (429 Too Many Requests)
- Service unavailable (503)
- Mixed response patterns
- Various rate limit headers

## Adding New Tests

### Test File Organization

When adding new tests, follow this organization:

```python
# tests/test_new_feature.py
import pytest
import responses
from rate_limit_checker.core import your_function


class TestNewFeature:
    """Test new feature functionality."""
    
    def test_your_feature(self):
        """Test your specific feature."""
        # Test implementation
        pass

    @responses.activate
    def test_with_mocked_response(self):
        """Test feature with mocked HTTP response."""
        responses.add(responses.GET, "https://example.com", 
                     status=200, json={"test": "data"})
        # Test implementation
        pass
```

### Test Naming Conventions

- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`
- Use descriptive names: `test_rate_limit_detection_429`

### Test Categories

Mark tests with appropriate categories using pytest markers:

```python
import pytest

@pytest.mark.basic
def test_simple_validation():
    pass

@pytest.mark.core
def test_rate_limit_detection():
    pass

@pytest.mark.cli
def test_command_line_interface():
    pass

@pytest.mark.network
def test_real_network_call():
    pass
```

### Best Practices

1. **Use mocked responses**: Prefer `@responses.activate` for HTTP tests
2. **Test edge cases**: Include None, empty, and malformed inputs
3. **Verify output**: Check both success and failure conditions
4. **Error testing**: Verify proper error messages and exit codes
5. **No network calls**: Avoid real network calls in unit tests

## Dependencies

The test suite requires:

```
# Runtime dependencies
requests>=2.25.0

# Testing dependencies
pytest>=6.0
pytest-mock>=3.0
responses>=0.18.0

# Development dependencies (optional)
black
flake8
mypy
types-requests
```

## Continuous Integration

The test suite is designed to work in CI environments:

```yaml
# Example GitHub Actions workflow
- name: Install dependencies
  run: |
    pip install -e ".[dev]"
    
- name: Run tests
  run: |
    pytest tests/ -v --tb=short
    
# Or with coverage
- name: Run tests with coverage
  run: |
    pytest tests/ --cov=rate_limit_checker --cov-report=xml
```

## Test Configuration

The test suite uses pytest configuration from `pyproject.toml`:

```toml
[tool.pytest.ini_options]
minversion = "6.0"
testpaths = ["tests"]
addopts = [
    "-v",                    # Verbose output
    "--tb=short",           # Short traceback format
    "--strict-markers",     # Strict marker usage
]
markers = [
    "basic: Basic functionality tests",
    "core: Core module tests", 
    "cli: Command-line interface tests",
    "network: Tests requiring network access"
]
```

## Troubleshooting

### Common Issues

1. **Import errors**: Ensure you're running from the correct directory
2. **Missing dependencies**: Run `pip install -e ".[dev]"`
3. **Network-dependent tests**: Use `pytest -m "not network"` to skip
4. **Mocking issues**: Verify `responses` library is installed

### Debug Mode

For detailed debugging:

```bash
# Maximum verbosity
pytest tests/ -v -s

# Stop on first failure
pytest tests/ -x

# Run single test
pytest tests/test_core.py::TestRateLimitDetection::test_rate_limit_detection_429 -v
```

## Performance

Expected test execution times:

| Test Suite | Duration | Description |
|------------|----------|-------------|
| Basic | ~2 seconds | Validation and basic functionality |
| Core | ~5 seconds | Mocked HTTP response testing |
| CLI | ~3 seconds | Command-line interface testing |
| All | ~10 seconds | Complete test suite |

## Contributing

When contributing new features:

1. Add corresponding tests to appropriate test file
2. Use mocked responses for HTTP-related tests
3. Ensure all existing tests pass
4. Follow existing naming conventions
5. Update this documentation if needed

The comprehensive test suite ensures that rate-limit-checker remains reliable and maintainable as it evolves, while avoiding dependencies on external network services.