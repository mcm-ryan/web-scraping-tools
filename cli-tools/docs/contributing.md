# Contributing to Python Tools

Thank you for your interest in contributing to this collection of Python tools!

## Repository Structure

This is a monorepo containing multiple independent Python tools. Each tool is self-contained in its own directory under `tools/`.

## Adding a New Tool

1. **Create the tool directory structure:**
   ```bash
   mkdir tools/my-new-tool
   cd tools/my-new-tool
   mkdir my_new_tool tests
   ```

2. **Create the basic files:**
   ```bash
   touch README.md pyproject.toml
   touch my_new_tool/__init__.py my_new_tool/cli.py
   ```

3. **Set up `pyproject.toml`:**
   ```toml
   [build-system]
   requires = ["setuptools>=61.0", "wheel"]
   build-backend = "setuptools.build_meta"

   [project]
   name = "my-new-tool"
   version = "1.0.0"
   description = "Brief description of your tool"
   readme = "README.md"
   requires-python = ">=3.7"
   license = {text = "MIT"}
   dependencies = [
       # Add your dependencies here
   ]

   [project.scripts]
   my-new-tool = "my_new_tool.cli:main"
   ```

4. **Write comprehensive documentation in `README.md`:**
   - Clear description of what the tool does
   - Installation instructions
   - Usage examples
   - Command-line options
   - Requirements

5. **Add tests in the `tests/` directory**

6. **Update the main repository README** to include your new tool

## Development Guidelines

### Code Quality
- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write docstrings for all public functions and classes
- Keep functions focused and single-purpose

### Testing
- Add unit tests for all functionality
- Use pytest for testing framework
- Aim for good test coverage
- Test edge cases and error conditions

### Documentation
- Each tool must have its own comprehensive README
- Include usage examples
- Document all command-line options
- Keep documentation up to date with code changes

### Dependencies
- Keep dependencies minimal and well-justified
- Pin major versions to avoid breaking changes
- Consider compatibility with older Python versions

## Tool Structure Template

```
tools/my-new-tool/
├── README.md                 # Tool documentation
├── pyproject.toml           # Tool configuration and dependencies
├── my_new_tool/             # Source code package
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # Command-line interface
│   ├── core.py              # Core functionality
│   └── utils.py             # Utility functions
└── tests/                   # Test suite
    ├── __init__.py
    ├── test_cli.py
    ├── test_core.py
    └── test_utils.py
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch for your tool or changes
3. Follow the development guidelines above
4. Ensure all tests pass: `python scripts/test-all.py`
5. Update documentation as needed
6. Submit a pull request with a clear description

## Questions?

If you have questions about contributing, please open an issue for discussion.