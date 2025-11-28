# JSON Extract

A simple, powerful Python CLI tool to extract all values for a specific key from JSON files. Recursively searches through nested objects, arrays, and even parses JSON strings to find all occurrences of your target key.

## 🎯 Perfect For

- Extracting URLs from network capture files
- Finding specific fields in large API responses
- Data mining from complex JSON structures
- Quick analysis of JSON data

## ✨ Features

- **Recursive Search** - Finds keys in deeply nested structures
- **JSON String Parsing** - Automatically parses JSON strings within the data
- **Multiple Output Formats** - JSON, list, CSV, or count
- **Unique Values** - Option to deduplicate results
- **Path Display** - Show where each value was found
- **No Dependencies** - Uses only Python standard library

## 📦 Installation

```bash
# Navigate to the tool directory
cd python-tools/tools/json-extract

# Install with pip
pip install .

# For development
pip install -e ".[dev]"
```

## 🚀 Quick Start

```bash
# Extract all 'canonicalUrl' values from a file
json-extract capture.json -k canonicalUrl

# Extract multiple keys at once
json-extract capture.json -k canonicalUrl -k itemId -k price

# Extract unique values only
json-extract capture.json -k canonicalUrl --unique

# Show where each value was found
json-extract capture.json -k canonicalUrl --show-path

# Output as JSON
json-extract capture.json -k canonicalUrl -f json

# Save to file
json-extract capture.json -k canonicalUrl -o urls.txt
```

## 📋 Usage

### Basic Syntax

```bash
json-extract <input-file> -k <key> [options]
```

### Command-Line Options

| Option | Description |
|--------|-------------|
| `input` | Path to JSON file (required) |
| `-k, --key` | Key name to extract values for (required, can specify multiple times) |
| `-o, --output` | Output file path (default: print to stdout) |
| `-f, --format` | Output format: json, list, csv, count (default: list) |
| `--unique` | Return only unique values |
| `--show-path` | Show the JSON path to each found value |
| `--no-parse-json` | Don't parse JSON strings found in values |

## 💡 Examples

### Example 1: Extract URLs from Network Capture

```bash
# Extract all canonical URLs from a network capture file
json-extract network-capture-20251015.json -k canonicalUrl

# Output (one per line):
# https://www.homedepot.com/p/product-1
# https://www.homedepot.com/p/product-2
# https://www.homedepot.com/p/product-3
```

### Example 2: Extract Multiple Keys

```bash
# Extract multiple keys in one pass
json-extract data.json -k name -k email -k phone

# Output (with key labels):
# name @ $.users[0].name: John
# email @ $.users[0].email: john@example.com
# phone @ $.users[0].phone: 555-1234
# name @ $.users[1].name: Jane
# email @ $.users[1].email: jane@example.com
# phone @ $.users[1].phone: 555-5678
```

### Example 3: Get Unique Values

```bash
# Extract unique product IDs
json-extract data.json -k productId --unique

# Useful when the same value appears multiple times
```

### Example 4: Show Paths

```bash
# See where each value was found
json-extract data.json -k price --show-path

# Output:
# price @ $.requests[0].response_body<json>.data.price: 29.99
# price @ $.requests[1].response_body<json>.data.price: 49.99
```

### Example 5: JSON Output

```bash
# Get results as JSON array
json-extract data.json -k name -f json

# Single key output:
# ["Product 1", "Product 2", "Product 3"]

# Multiple keys output:
# [
#   {"key": "name", "path": "$.items[0].name", "value": "Product 1"},
#   {"key": "price", "path": "$.items[0].price", "value": 29.99}
# ]
```

### Example 6: CSV Export

```bash
# Export to CSV format
json-extract data.json -k url -f csv -o urls.csv

# Single key: value
# Multiple keys: key,path,value
```

### Example 7: Count Occurrences

```bash
# Just count how many times a key appears
json-extract data.json -k itemNumber -f count

# Output:
# 42
```

### Example 8: Nested JSON Strings

```bash
# By default, parses JSON strings (like response bodies)
json-extract network-capture.json -k canonicalUrl

# This finds canonicalUrl even if it's inside a JSON string
# stored in response_body field

# Disable parsing with:
json-extract network-capture.json -k canonicalUrl --no-parse-json
```

## 🔧 Real-World Use Cases

### Use Case 1: Analyze Network Captures

After capturing network traffic with `network-capture`:

```bash
# Get all URLs from responses
json-extract capture.json url --unique -o all-urls.txt

# Extract canonical URLs
json-extract capture.json canonicalUrl --unique

# Find all product IDs
json-extract capture.json itemId -f json
```

### Use Case 2: API Response Analysis

```bash
# Extract all error messages from API logs
json-extract api-logs.json errorMessage --unique

# Get all user IDs
json-extract users.json userId -f csv -o user-ids.csv

# Count total products
json-extract products.json productId -f count
```

### Use Case 3: Data Mining

```bash
# Find all email addresses in data
json-extract data.json email --unique --show-path

# Extract nested configuration values
json-extract config.json apiKey
```

## 📊 Output Formats

### List (default)
```
value1
value2
value3
```

### List with Paths
```
$.requests[0].data.url: https://example.com/1
$.requests[1].data.url: https://example.com/2
```

### JSON
```json
[
  "value1",
  "value2",
  "value3"
]
```

### JSON with Paths
```json
[
  {
    "path": "$.requests[0].data.url",
    "value": "https://example.com/1"
  },
  {
    "path": "$.requests[1].data.url",
    "value": "https://example.com/2"
  }
]
```

### CSV
```csv
value
value1
value2
value3
```

### CSV with Paths
```csv
path,value
"$.requests[0].data.url","https://example.com/1"
"$.requests[1].data.url","https://example.com/2"
```

### Count
```
3
```

## 🔍 How It Works

1. **Load JSON** - Reads and parses the input file
2. **Recursive Search** - Walks through all objects and arrays
3. **Key Matching** - Finds all occurrences of the target key
4. **JSON Parsing** - Automatically parses JSON strings (unless disabled)
5. **Deduplication** - Optionally removes duplicates
6. **Format & Output** - Returns results in your chosen format

### Path Notation

When using `--show-path`, paths use JSONPath-like notation:

- `$` - Root
- `.key` - Object key
- `[0]` - Array index
- `<json>` - Parsed from JSON string

Example: `$.requests[0].response_body<json>.data.canonicalUrl`

## 🤝 Integration with Other Tools

### With network-capture

```bash
# Capture network requests
network-capture -p "graphql" -o capture.json

# Extract URLs from the capture
json-extract capture.json canonicalUrl --unique -o urls.txt
```

### With jq (alternative)

`json-extract` is simpler for basic key extraction:

```bash
# json-extract (simple)
json-extract data.json price

# jq equivalent (more complex)
jq -r '.. | objects | select(has("price")) | .price' data.json
```

### Piping and Shell Integration

```bash
# Count unique URLs
json-extract data.json url --unique -f count

# Extract and pipe to other tools
json-extract data.json email --unique | sort | uniq

# Extract and grep for pattern
json-extract data.json url | grep "product"
```

## 📝 Tips & Tricks

### Tip 1: Quick Inspection
```bash
# Quickly see how many times a field appears
json-extract large-file.json fieldName -f count
```

### Tip 2: Find All Keys
While this tool extracts values for a specific key, to find all available keys in a file:
```bash
# Use jq to list all keys
jq -r '.. | objects | keys[]' data.json | sort | uniq
```

### Tip 3: Combine with grep
```bash
# Extract URLs and filter
json-extract capture.json url | grep "homedepot.com"
```

### Tip 4: Large Files
The tool loads the entire JSON file into memory. For very large files (>1GB), consider:
- Using `--no-parse-json` to skip JSON string parsing
- Processing in chunks or using streaming JSON parsers

## 🐛 Troubleshooting

### "Error: Invalid JSON in file"
- Ensure the file contains valid JSON
- Check for trailing commas or other syntax errors
- Verify the file isn't corrupted

### "No values found"
- Check the key name (case-sensitive!)
- Try with `--show-path` to see the structure
- Verify the key exists: `jq 'keys' file.json`

### "Out of memory"
- File may be too large
- Try `--no-parse-json` to reduce memory usage
- Consider splitting the file

## 🔄 Comparison with Alternatives

| Feature | json-extract | jq | grep |
|---------|--------------|-----|------|
| Ease of use | ✅ Simple | ⚠️ Learning curve | ✅ Simple |
| Recursive search | ✅ Automatic | ⚠️ Manual | ❌ No |
| JSON string parsing | ✅ Yes | ❌ No | ❌ No |
| Output formats | ✅ Multiple | ✅ JSON | ❌ Text only |
| Path display | ✅ Yes | ✅ Yes | ❌ No |
| Install | `pip` | System package | Built-in |

**When to use each:**
- **json-extract**: Simple key extraction from complex JSON
- **jq**: Complex queries, transformations, filtering
- **grep**: Quick text search, not JSON-aware

## 📄 License

Copyright (c) 2025 Buildertrend. All rights reserved.

This software is proprietary and confidential. See [LICENSE](../../../LICENSE) for details.

## 🤝 Contributing

This tool follows the python-tools repository standards:
- Use `black` for code formatting
- Add tests for new features
- Update documentation
- Run pre-commit checks before submitting
