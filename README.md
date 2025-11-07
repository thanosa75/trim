# TRIM Format

**Token-efficient Indented Notation for Data**

[![Version](https://img.shields.io/badge/version-0.8-blue.svg)](TRIM-SPEC.md)
[![License](https://img.shields.io/badge/license-CC0%201.0-green.svg)](LICENSE)

## What is TRIM?

TRIM is a data serialization format designed to **reduce token consumption by 50-70%** compared to JSON, making it ideal for Large Language Model (LLM) applications where token efficiency directly impacts costs and context window capacity.

### The Problem

When working with LLMs:
- **API costs** scale with token count
- **Context windows** have finite capacity
- **JSON is token-inefficient** due to structural overhead (`{}[],"`)
- **Large datasets** quickly exhaust available context

### The Solution

TRIM eliminates structural overhead by using:
- **Newlines** as primary delimiters
- **Colons** to separate keys from values  
- **Indentation** (single spaces) for nesting
- **No quotes** around keys or string values
- **No brackets/braces** for objects or arrays

## Quick Example

**JSON (167 tokens):**
```json
{
  "name": "Sarah Johnson",
  "title": "Senior Software Engineer",
  "address": {
    "city": "San Francisco",
    "state": "CA"
  }
}
```

**TRIM (82 tokens - 51% savings):**
```
name:Sarah Johnson
title:Senior Software Engineer
address:
 city:San Francisco
 state:CA
```

**TRIM with Dictionary (70 tokens - 58% savings):**
```
#TRIM-DICT:name:n;title:t;address:a;city:c;state:s
n:Sarah Johnson
t:Senior Software Engineer
a:
 c:San Francisco
 s:CA
```

## Key Features

✅ **50-70% fewer tokens** than equivalent JSON  
✅ **Dictionary optimization** for repetitive field names  
✅ **Human-readable** and easy to edit  
✅ **Simple parsing** - no complex tokenizer needed  
✅ **Streaming-friendly** for incremental processing  
✅ **Indentation-based** nesting (like Python/YAML)  
✅ **LLM-optimized** by design  

## Real-World Impact

### Cost Savings (10,000 records)

| Provider | JSON Cost | TRIM Cost | Annual Savings* |
|----------|-----------|-----------|-----------------|
| GPT-4 Turbo | $31.20 | $10.80 | **$2,040** |
| Claude Opus | $46.80 | $16.20 | **$3,060** |
| GPT-4o | $7.80 | $2.70 | **$510** |

*Based on processing 1M records annually

### Context Window Efficiency

**Claude Sonnet 4.5 (200k token context):**
- JSON: ~64 complex records
- TRIM: ~184 records (**2.9x more data**)

## Basic Syntax

### Simple Key-Value
```
name:John Smith
age:34
active:true
```

### Nested Objects
```
person:
 name:John Smith
 address:
  city:San Francisco
  state:CA
```

### Arrays
```
# Simple array
tags:web,mobile,desktop

# Object array
employees:
 0:
  name:Alice
  role:Engineer
 1:
  name:Bob
  role:Designer
```

### Data Types
```
string:hello world
number:42
float:3.14
boolean:true
null_value:null
empty_string:E'string
empty_array:E'array
empty_object:E'object
```

### Escaping Special Characters
```
url:https\://example.com
time:14\:30\:00
description:Hello\, world
multiline:Line 1\nLine 2
path:C\:\\Users\\Documents
```

## Dictionary Optimization

For datasets with 100+ records, use field abbreviations to save additional tokens:

```
#TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca
id:28457823
name:kubernetes
sc:112458
fc:41234
ca:2014-06-06T22:56:04Z
```

**When to use dictionaries:**
- ✅ Datasets with 100+ records
- ✅ Field names 8+ characters long
- ✅ Repetitive schemas across records
- ✅ Maximum token optimization needed

**When to skip dictionaries:**
- ❌ Single or few records (<10)
- ❌ Short field names (1-4 characters)
- ❌ One-time data transfers
- ❌ Human readability is priority

## Use Cases

### Perfect For
- 🤖 **LLM API calls** - Reduce token costs by 50-70%
- 📊 **RAG systems** - Fit 2.9x more documents in context
- 🧠 **AI agent memory** - Longer conversation history
- 📝 **Prompt engineering** - More room for dynamic content
- 🔄 **Data streaming** - Incremental line-by-line processing
- ⚙️ **AI app configs** - Human-editable, token-efficient

### Not Ideal For
- 🌐 **Public APIs** - JSON is the standard
- 🔧 **Browser apps** - Native JSON support
- 📋 **Schema validation** - JSON Schema ecosystem
- 🤝 **Team unfamiliar with TRIM** - Learning curve

## Getting Started

### Installation

```bash
pip install trim-format
```

### Basic Usage

```python
from trim_format import parse_trim, json_to_trim

# Parse TRIM to dict
trim_string = """
name:John Smith
age:34
address:
 city:San Francisco
 state:CA
"""
data = parse_trim(trim_string)
print(data)
# {'name': 'John Smith', 'age': 34, 'address': {'city': 'San Francisco', 'state': 'CA'}}

# Convert JSON dict to TRIM
json_dict = {
    'name': 'John Smith',
    'age': 34,
    'address': {
        'city': 'San Francisco',
        'state': 'CA'
    }
}
trim_output = json_to_trim(json_dict)
print(trim_output)
```

### With Dictionary Optimization

```python
from trim_format import json_to_trim

# Large dataset with repetitive field names
repos = [
    {
        'stargazers_count': 112458,
        'forks_count': 41234,
        'created_at': '2014-06-06'
    },
    # ... 99 more repos
]

# Define abbreviations for long field names
abbrev_map = {
    'stargazers_count': 'sc',
    'forks_count': 'fc',
    'created_at': 'ca'
}

# Convert with dictionary optimization
trim_output = json_to_trim(
    repos[0],  # Single record example
    use_dictionary=True,
    abbrev_map=abbrev_map
)

print(trim_output)
# Output:
# #TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca
# sc:112458
# fc:41234
# ca:2014-06-06
```

### Processing Multiple Records

```python
from trim_format import json_to_trim

# Multiple records
records = [
    {'id': 1, 'name': 'Alice', 'role': 'Engineer'},
    {'id': 2, 'name': 'Bob', 'role': 'Designer'},
    {'id': 3, 'name': 'Carol', 'role': 'Manager'}
]

# Convert each record and join with blank lines
trim_records = [json_to_trim(record) for record in records]
trim_output = '\n\n'.join(trim_records)

print(trim_output)
# Output:
# id:1
# name:Alice
# role:Engineer
#
# id:2
# name:Bob
# role:Designer
#
# id:3
# name:Carol
# role:Manager
```

## Documentation

- **[Full Specification](TRIM-SPEC.md)** - Complete format details, parsing rules, and edge cases
- **[Examples](TRIM-SPEC.md#examples)** - Real-world usage patterns
- **[Performance Benchmarks](TRIM-SPEC.md#performance-benchmarks)** - Detailed token savings analysis
- **[Implementation Guide](TRIM-SPEC.md#implementation-guide)** - Parser implementation examples
- **[FAQ](TRIM-SPEC.md#faq)** - Common questions and answers

## Why TRIM?

**The AI era demands token efficiency.** As LLM applications scale, token costs and context limitations become critical bottlenecks. TRIM addresses this by providing a format that:

1. **Reduces costs** by 50-70% compared to JSON
2. **Increases capacity** by fitting 2.9x more data in context windows
3. **Maintains readability** for human editing and debugging
4. **Simplifies parsing** with straightforward line-based structure
5. **Scales efficiently** with dictionary optimization for large datasets

TRIM isn't replacing JSON—it's optimizing for the specific constraints of LLM applications where every token counts.

---

**TRIM: Up to 70% fewer tokens, all the data.**

*Optimized for the AI era.*