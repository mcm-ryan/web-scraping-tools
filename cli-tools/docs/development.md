# Development Guide

This guide covers development workflows for working with the cli-tools repository.

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://dev.azure.com/buildertrend/BuildertrendProjects/_git/GlobalProductCatalogService
   cd cli-tools
   ```

2. **Install all tools in development mode:**
   ```bash
   python scripts/install-all.py
   ```

## Working with Individual Tools

Each tool is independent and can be developed separately:

```bash
# Navigate to a specific tool
cd tools/xlsx-to-csv

# Install in development mode
pip install -e .

# Run tests
pytest tests/

# Build the package
python -m build
```

## Repository-Wide Operations

Use the provided scripts for operations across all tools:

### Install All Tools
```bash
python scripts/install-all.py
```

### Run All Tests
```bash
python scripts/test-all.py
```

### Build All Packages
```bash
python scripts/build-all.py
```

## Adding Dependencies

When adding dependencies to a tool:

1. **Update `pyproject.toml`** in the tool's directory:
   ```toml
   dependencies = [
       "existing-dep>=1.0.0",
       "new-dependency>=2.0.0",
   ]
   ```

2. **Reinstall in development mode:**
   ```bash
   pip install -e ./tools/your-tool
   ```

## Testing Strategy

### Unit Tests
- Each tool should have comprehensive unit tests
- Use pytest as the testing framework
- Place tests in the `tests/` directory within each tool
- Test both success and error cases

### Integration Testing
- Test command-line interfaces
- Verify actual file operations where applicable
- Use temporary directories for file-based tests

### Example Test Structure
```python
import pytest
from pathlib import Path
from your_tool.core import main_function

def test_basic_functionality():
    result = main_function("input")
    assert result == "expected_output"

def test_error_handling():
    with pytest.raises(ValueError):
        main_function("invalid_input")
```

## Release Process

### For Individual Tools

1. Update version in `pyproject.toml`
2. Update CHANGELOG or release notes in README
3. Run tests: `pytest tests/`
4. Build package: `python -m build`
5. Tag release: `git tag tool-name-v1.0.0`

### For Repository

1. Ensure all tools are working
2. Run full test suite: `python scripts/test-all.py`
3. Update main README if needed
4. Tag repository: `git tag v1.0.0`

## Debugging

### Common Issues

1. **Import errors after installation:**
   - Reinstall in development mode: `pip install -e .`
   - Check PYTHONPATH and virtual environment

2. **Tests not finding modules:**
   - Ensure `__init__.py` files exist
   - Check test import paths

3. **Command not found after installation:**
   - Verify `[project.scripts]` in `pyproject.toml`
   - Check that pip install completed successfully

### Development Tools

- **pytest**: For running tests
- **black**: For code formatting (optional)
- **mypy**: For type checking (optional)
- **flake8**: For linting (optional)

## Git Workflow

1. Create feature branches for new tools or major changes
2. Use descriptive commit messages
3. Keep commits focused and atomic
4. Test changes before pushing
5. Use pull requests for code review

## Directory Cleanup

To clean build artifacts across all tools:

```bash
# PowerShell
Get-ChildItem -Path tools -Recurse -Directory -Name "build","dist","*.egg-info" | ForEach-Object { Remove-Item "tools\$_" -Recurse -Force }

# Or manually clean each tool as needed
```