# Tool Template

This directory serves as a template for adding new tools to the cli-tools repository.

## Creating a New Tool

1. **Copy this template structure:**
   ```bash
   cp -r docs/tool-template tools/your-new-tool
   cd tools/your-new-tool
   ```

2. **Update the directory and file names:**
   - Rename `your_tool/` to match your tool name
   - Update `pyproject.toml` with your tool's information
   - Update `README.md` with your tool's documentation

3. **Required files for each tool:**
   ```
   tools/your-new-tool/
   ├── README.md              # Tool documentation
   ├── pyproject.toml         # Tool configuration
   ├── your_new_tool/         # Source code package
   │   ├── __init__.py        # Package initialization
   │   ├── cli.py             # Command-line interface
   │   └── core.py            # Core functionality
   └── tests/                 # Test suite
       └── test_basic.py      # Basic tests
   ```

4. **Update the main repository README** to include your new tool

## Checklist

- [ ] Tool has descriptive README.md
- [ ] pyproject.toml is properly configured
- [ ] Command-line interface is implemented
- [ ] Basic tests are included
- [ ] Tool is added to main README.md
- [ ] Tool follows Buildertrend coding standards