# Python Tools Collection

A collection of useful Python command-line tools for data processing and automation.

## Available Tools

### 📊 [xlsx-to-csv](./tools/xlsx-to-csv/)
Convert Excel (.xlsx) files to CSV format with advanced options for data cleaning and formatting.

**Features:**
- Convert Excel files to CSV with customizable output options
- Support for multiple sheets and data cleaning
- Command-line interface with extensive options

**Installation:**
```bash
pip install ./tools/xlsx-to-csv
```

### 🌐 [network-capture](./tools/network-capture/)
Capture network requests from a Playwright browser session with pattern filtering and security features. Safer alternative to browser extensions.

**Features:**
- Isolated Playwright browser session for safe network capture
- Pattern-based filtering with regex support
- Built-in security features (redaction, domain blocking, size limits)
- HTML capture option for visited pages
- Export to JSON format
- Headless and headful modes

**Installation:**
```bash
pip install ./tools/network-capture
playwright install chromium
```

### 🔍 [json-extract](./tools/json-extract/)
Extract all values for a specific key from JSON files with recursive search through nested objects, arrays, and JSON strings.

**Features:**
- Recursive search through complex JSON structures
- Automatically parses JSON strings within data
- Multiple output formats (JSON, list, CSV, count)
- Unique values and path display options
- No external dependencies

**Installation:**
```bash
pip install ./tools/json-extract
```

### 🔗 [html-product-link-extract](./tools/html-product-link-extract/)
Extract hyperlinks from HTML files with advanced filtering and export capabilities. Perfect for analyzing captured web pages and extracting product links.

**Features:**
- Extract links from single files or entire directories
- Advanced filtering by domain patterns, path patterns, and exclusion rules
- Support for anchors, images, scripts, and stylesheets
- Multiple export formats (TXT, JSON, CSV)
- Relative URL resolution with base URL
- Deduplication and HTTPS filtering options

**Installation:**
```bash
pip install ./tools/html-product-link-extract
```

## Quick Start

1. Clone this repository:
```bash
git clone https://dev.azure.com/buildertrend/BuildertrendProjects/_git/GlobalProductCatalogService
cd cli-tools
```

2. Install a specific tool:
```bash
pip install ./tools/xlsx-to-csv
```

3. Or install all tools at once:
```bash
python scripts/install-all.py
```

4. For development (includes testing tools):
```bash
python scripts/install-all.py --dev
```

## Development

### Quick Start for Developers
```bash
# Install all tools with development dependencies
python scripts/install-all.py --dev

# Run all tests
python scripts/test-all.py

# Pre-commit validation (recommended before committing)
python scripts/pre-commit.py
```

Each tool is self-contained with its own:
- `README.md` - Tool-specific documentation
- `pyproject.toml` - Dependencies and configuration
- `tests/` - Unit tests
- Source code in its own package directory

## Repository Structure

```
cli-tools/
├── README.md              # This file
├── LICENSE
├── tools/                      # Individual tools
│   ├── xlsx-to-csv/           # Excel to CSV converter
│   ├── network-capture/       # Playwright network request capture
│   ├── json-extract/          # JSON key value extraction
│   ├── html-product-link-extract/  # HTML link extraction
│   └── ...
├── scripts/              # Repository utilities
│   ├── install-all.py   # Install all tools
│   └── test-all.py      # Run all tests
└── docs/                 # Shared documentation
    ├── COMMON_ISSUES.md  # Code quality issues to avoid
    └── ...
```

## Contributing

1. Each tool should be self-contained in its own directory under `tools/`
2. Include a detailed README.md for each tool
3. Use `pyproject.toml` for tool-specific dependencies
4. Add tests in a `tests/` directory within each tool
5. Update this main README when adding new tools

## Adding a New Tool

1. Create a new directory under `tools/`:
```bash
mkdir tools/my-new-tool
cd tools/my-new-tool
```

2. Set up the basic structure:
```bash
mkdir my_new_tool tests
touch README.md pyproject.toml
touch my_new_tool/__init__.py my_new_tool/cli.py
```

3. Configure `pyproject.toml` with tool-specific settings
4. Document the tool in its README.md
5. Update this main README to include the new tool

## License

Copyright (c) 2025 Buildertrend. All rights reserved.

This software is proprietary and confidential. See [LICENSE](../LICENSE) for details.