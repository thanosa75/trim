# TRIM Format - Python Library

**Token-efficient Indented Notation for Data**

A Python library for encoding and decoding TRIM format - a data serialization format optimized for token efficiency in Large Language Model (LLM) contexts. Reduces token count by **50-70%** compared to JSON while maintaining human readability.

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-CC0--1.0-green.svg)](LICENSE)

## Features

- 🚀 **50-70% fewer tokens** than equivalent JSON
- 📝 **Human-readable** format with simple syntax
- 🔄 **Bidirectional conversion** between JSON and TRIM
- 📦 **Dictionary optimization** for repetitive field names
- 🎯 **Type preservation** (strings, numbers, booleans, null)
- 🌳 **Nested objects** and arrays support
- 🔒 **Proper escaping** for special characters
- 📂 **File and stream** operations
- ✅ **Comprehensive test suite** with 100+ tests

## Installation

```bash
# Using uv (recommended)
uv pip install trim-format

# Using pip
pip install trim-format
```

## Quick Start

### Basic Usage

```python
import trim_format as trim

# Encode Python dict to TRIM
data = {
    "name": "John Smith",
    "age": 30,
    "active": True
}
trim_str = trim.encode(data)
print(trim_str)
# Output:
# name:John Smith
# age:30
# active:true

# Decode TRIM to Python dict
decoded = trim.decode(trim_str)
print(decoded)
# Output: {'name': 'John Smith', 'age': 30, 'active': True}
```

### JSON Conversion

```python
import trim_format as trim

# Convert JSON string to TRIM
json_str = '{"name": "John", "age": 30}'
trim_str = trim.json_to_trim(json_str)

# Convert TRIM string to JSON
json_str = trim.trim_to_json(trim_str, indent=2)
```

### Dictionary Optimization

For datasets with repetitive field names, use dictionary optimization to save even more tokens:

```python
import trim_format as trim

data = {
    "stargazers_count": 112458,
    "forks_count": 41234,
    "created_at": "2014-06-06"
}

# Define abbreviations
abbrev_map = {
    "stargazers_count": "sc",
    "forks_count": "fc",
    "created_at": "ca"
}

# Encode with dictionary
trim_str = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
print(trim_str)
# Output:
# #TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca
# sc:112458
# fc:41234
# ca:2014-06-06

# Decode automatically handles dictionary
decoded = trim.decode(trim_str)
# Output: {'stargazers_count': 112458, 'forks_count': 41234, 'created_at': '2014-06-06'}
```

### File Operations

```python
import trim_format as trim

# Encode to file
data = {"name": "John", "age": 30}
trim.encode_file(data, "output.trim")

# Decode from file
data = trim.decode_file("output.trim")

# Convert JSON file to TRIM file
trim.json_file_to_trim_file("data.json", "data.trim")

# Convert TRIM file to JSON file
trim.trim_file_to_json_file("data.trim", "data.json")
```

### Stream Operations

```python
import trim_format as trim

# Encode to stream
with open("output.trim", "w") as f:
    trim.encode_stream(data, f)

# Decode from stream
with open("input.trim", "r") as f:
    data = trim.decode_stream(f)
```

## Data Types

TRIM supports all common data types:

```python
data = {
    "string": "Hello, World!",
    "integer": 42,
    "float": 3.14,
    "boolean_true": True,
    "boolean_false": False,
    "null_value": None,
    "empty_string": ""
}
```

## Nested Structures

### Nested Objects

```python
data = {
    "person": {
        "name": "John",
        "address": {
            "city": "San Francisco",
            "state": "CA"
        }
    }
}

trim_str = trim.encode(data)
# Output:
# person:
#  name:John
#  address:
#   city:San Francisco
#   state:CA
```

### Arrays

```python
# Simple arrays (comma-separated)
data = {
    "tags": ["web", "mobile", "desktop"],
    "scores": [85, 90, 95]
}

# Object arrays (numeric indices)
data = {
    "users": [
        {"name": "Alice", "role": "Engineer"},
        {"name": "Bob", "role": "Designer"}
    ]
}
```

## Escaping Special Characters

TRIM automatically handles escaping for special characters:

```python
data = {
    "url": "https://example.com",           # Colons escaped
    "time": "14:30:00",                      # Colons escaped
    "description": "Hello, world!",          # Commas escaped
    "multiline": "Line 1\nLine 2",          # Newlines escaped
    "path": "C:\\Users\\Documents"           # Backslashes escaped
}

trim_str = trim.encode(data)
# Escaping is handled automatically

decoded = trim.decode(trim_str)
# Original values are restored
```

## Multiple Records

Encode multiple records separated by blank lines:

```python
data = [
    {"id": 1, "name": "Alice"},
    {"id": 2, "name": "Bob"},
    {"id": 3, "name": "Carol"}
]

trim_str = trim.encode(data)
# Output:
# id:1
# name:Alice
#
# id:2
# name:Bob
#
# id:3
# name:Carol

decoded = trim.decode(trim_str)
# Returns list of dicts
```

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/trim-format.git
cd trim-format/python/trim-format

# Install dependencies
uv sync
```

### Running Tests

```bash
# Run all tests
./scripts/test.sh

# Or use uv directly
uv run pytest tests/ -v
```

### Building

```bash
# Build wheel package
./scripts/build.sh

# Or use uv directly
uv build
```

### Test and Build

```bash
# Run tests and build if tests pass
./scripts/test-and-build.sh
```

## API Reference

### Core Functions

- `encode(obj, use_dictionary=False, abbrev_map=None)` - Encode dict to TRIM string
- `decode(text)` - Decode TRIM string to dict
- `encode_file(obj, filepath, ...)` - Encode dict to TRIM file
- `decode_file(filepath)` - Decode TRIM file to dict
- `encode_stream(obj, stream, ...)` - Encode dict to stream
- `decode_stream(stream)` - Decode stream to dict

### JSON Helpers

- `json_to_trim(json_str, ...)` - Convert JSON string to TRIM
- `trim_to_json(trim_str, indent=None)` - Convert TRIM string to JSON
- `json_file_to_trim_file(json_path, trim_path, ...)` - Convert JSON file to TRIM
- `trim_file_to_json_file(trim_path, json_path, ...)` - Convert TRIM file to JSON

### Exceptions

- `TRIMError` - Base exception for all TRIM errors
- `TRIMEncodeError` - Raised when encoding fails
- `TRIMDecodeError` - Raised when decoding fails

## Performance

Token count comparison for a typical GitHub repository record:

| Format | Tokens | Savings |
|--------|--------|---------|
| JSON | 487 | - |
| TRIM Basic | 189 | 61% |
| TRIM + Dict | 156 | 68% |

For 10,000 records:
- **JSON**: 4,870,000 tokens ($48.70 on GPT-4)
- **TRIM + Dict**: 1,560,047 tokens ($15.60 on GPT-4)
- **Savings**: $33.10 (68%)

## Specification

This library implements [TRIM Format Specification v0.8](../../TRIM-SPEC.md).

## License

This project is released under **CC0 1.0 Universal (Public Domain)**.

You are free to:
- Use in commercial and non-commercial projects
- Modify and extend
- Create derivative works

Attribution is appreciated but not required.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## Links

- [TRIM Specification](../../TRIM-SPEC.md)
- [GitHub Repository](https://github.com/yourusername/trim-format)
- [Issue Tracker](https://github.com/yourusername/trim-format/issues)

---

**TRIM: Up to 70% fewer tokens, all the data.**

*Optimized for the AI era.*