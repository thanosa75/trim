# TRIM Format - TypeScript Library

**Token-efficient Indented Notation for Data**

A TypeScript/JavaScript implementation of the TRIM data serialization format, optimized for token efficiency in Large Language Model (LLM) contexts. Reduces token count by **50-70%** compared to JSON while maintaining human readability.

[![Version](https://img.shields.io/badge/version-0.8.0-blue.svg)](https://github.com/yourusername/trim-format)
[![License](https://img.shields.io/badge/license-CC0--1.0-green.svg)](LICENSE)

## 📊 Key Benefits

- **50-70% fewer tokens** than equivalent JSON
- **Human-readable** and easy to edit
- **Simple parsing** - no complex tokenizer needed
- **Streaming-friendly** for incremental processing
- **Full TypeScript support** with type definitions
- **Zero dependencies** (core library)

## 🚀 Installation

```bash
npm install @trim-format/trim
```

## 📖 Quick Start

### Basic Usage

```typescript
import * as trim from '@trim-format/trim';

// Encode JavaScript object to TRIM
const data = {
  name: "John Smith",
  age: 30,
  active: true
};

const trimStr = trim.encode(data);
console.log(trimStr);
// Output:
// name:John Smith
// age:30
// active:true

// Decode TRIM back to JavaScript object
const decoded = trim.decode(trimStr);
console.log(decoded);
// { name: 'John Smith', age: 30, active: true }
```

### Nested Objects

```typescript
const data = {
  name: "Sarah Johnson",
  address: {
    street: "456 Oak Avenue",
    city: "San Francisco",
    state: "CA"
  }
};

const trimStr = trim.encode(data);
// Output:
// name:Sarah Johnson
// address:
//  street:456 Oak Avenue
//  city:San Francisco
//  state:CA
```

### Arrays

```typescript
// Simple arrays (comma-separated)
const data = {
  tags: ["web", "mobile", "desktop"],
  scores: [95, 87, 92]
};

const trimStr = trim.encode(data);
// Output:
// tags:web,mobile,desktop
// scores:95,87,92

// Object arrays (numeric indices)
const users = {
  employees: [
    { name: "Alice", role: "Engineer" },
    { name: "Bob", role: "Designer" }
  ]
};

const trimStr = trim.encode(users);
// Output:
// employees:
//  0:
//   name:Alice
//   role:Engineer
//  1:
//   name:Bob
//   role:Designer
```

### Dictionary Optimization

For datasets with repetitive field names, use dictionary mappings to reduce tokens further:

```typescript
const repos = [
  {
    stargazers_count: 112458,
    forks_count: 41234,
    created_at: "2014-06-06"
  },
  {
    stargazers_count: 98234,
    forks_count: 35678,
    created_at: "2015-03-15"
  }
];

// Define abbreviations
const abbrevMap = {
  stargazers_count: "sc",
  forks_count: "fc",
  created_at: "ca"
};

const trimStr = trim.encode(repos, true, abbrevMap);
// Output:
// #TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca
// sc:112458
// fc:41234
// ca:2014-06-06
//
// sc:98234
// fc:35678
// ca:2015-03-15
```

## 🔧 API Reference

### Core Functions

#### `encode(obj, useDictionary?, abbrevMap?)`

Encode a JavaScript object (or array of objects) into TRIM format.

**Parameters:**
- `obj`: Object or array of objects to encode
- `useDictionary` (optional): Whether to use dictionary abbreviations (default: `false`)
- `abbrevMap` (optional): Mapping of full field names to abbreviations

**Returns:** TRIM format string

**Example:**
```typescript
const trimStr = trim.encode({ name: "John", age: 30 });
```

#### `decode(text)`

Decode a TRIM format string into JavaScript object(s).

**Parameters:**
- `text`: TRIM format string

**Returns:** Single object if one record, array of objects if multiple records

**Example:**
```typescript
const obj = trim.decode("name:John\nage:30");
// { name: 'John', age: 30 }
```

### File Operations

#### `encodeFile(obj, filepath, useDictionary?, abbrevMap?)`

Encode and write to a file.

```typescript
await trim.encodeFile(data, 'output.trim');
```

#### `decodeFile(filepath)`

Read and decode from a file.

```typescript
const data = await trim.decodeFile('input.trim');
```

### JSON Conversion Helpers

#### `jsonToTrim(jsonStr, useDictionary?, abbrevMap?)`

Convert JSON string to TRIM format.

```typescript
const jsonStr = '{"name": "John", "age": 30}';
const trimStr = trim.jsonToTrim(jsonStr);
```

#### `trimToJson(trimStr, indent?)`

Convert TRIM format to JSON string.

```typescript
const trimStr = "name:John\nage:30";
const jsonStr = trim.trimToJson(trimStr, 2);
// '{\n  "name": "John",\n  "age": 30\n}'
```

#### `jsonFileToTrimFile(jsonPath, trimPath, useDictionary?, abbrevMap?)`

Convert JSON file to TRIM file.

```typescript
await trim.jsonFileToTrimFile('data.json', 'data.trim');
```

#### `trimFileToJsonFile(trimPath, jsonPath, indent?)`

Convert TRIM file to JSON file.

```typescript
await trim.trimFileToJsonFile('data.trim', 'data.json', 2);
```

## 📝 Data Types

TRIM supports all JavaScript data types:

```typescript
const data = {
  string: "hello world",
  number: 42,
  float: 3.14,
  boolean: true,
  null_value: null,
  empty_string: "",
  empty_object: {},
  empty_array: []
};

const trimStr = trim.encode(data);
// Output:
// string:hello world
// number:42
// float:3.14
// boolean:true
// null_value:null
// empty_string:
// empty_object:E'object
// empty_array:E'array
```

## 🔐 Escaping Special Characters

TRIM automatically escapes special characters:

```typescript
const data = {
  url: "https://example.com",
  time: "14:30:00",
  description: "Hello, world",
  multiline: "Line 1\nLine 2",
  path: "C:\\Users\\Documents"
};

const trimStr = trim.encode(data);
// Output:
// url:https\://example.com
// time:14\:30\:00
// description:Hello\, world
// multiline:Line 1\nLine 2
// path:C\:\\Users\\Documents
```

## 📦 Multiple Records

Separate multiple records with blank lines:

```typescript
const records = [
  { id: 1, name: "Alice" },
  { id: 2, name: "Bob" },
  { id: 3, name: "Carol" }
];

const trimStr = trim.encode(records);
// Output:
// id:1
// name:Alice
//
// id:2
// name:Bob
//
// id:3
// name:Carol

const decoded = trim.decode(trimStr);
// Returns array: [{ id: 1, name: 'Alice' }, ...]
```

## 🎯 Use Cases

- **LLM Data Pipelines**: Reduce token costs when processing data through LLMs
- **RAG Systems**: Fit more documents in context windows
- **AI Agent Memory**: Store longer conversation histories
- **Prompt Caching**: Optimize static data in prompts
- **Configuration Files**: Human-editable config for AI apps
- **Data Streaming**: Incremental processing of large datasets

## 📊 Performance Comparison

| Dataset | JSON Tokens | TRIM Tokens | Savings |
|---------|-------------|-------------|---------|
| Simple (4 fields) | 73 | 32 | **56%** |
| Nested (2 levels) | 167 | 82 | **51%** |
| Complex (arrays) | 487 | 189 | **61%** |
| With Dictionary | 487 | 156 | **68%** |

## 🔍 Error Handling

```typescript
import { TRIMEncodeError, TRIMDecodeError } from '@trim-format/trim';

try {
  const trimStr = trim.encode(data);
} catch (error) {
  if (error instanceof TRIMEncodeError) {
    console.error('Encoding failed:', error.message);
  }
}

try {
  const obj = trim.decode(trimStr);
} catch (error) {
  if (error instanceof TRIMDecodeError) {
    console.error('Decoding failed:', error.message);
  }
}
```

## 🏗️ Building from Source

```bash
# Clone the repository
git clone https://github.com/yourusername/trim-format.git
cd trim-format/typescript/trim

# Install dependencies
npm install

# Build
npm run build

# Output will be in ./dist
```

## 📄 Specification

This library implements [TRIM Format Specification v0.8](../../TRIM-SPEC.md).

## 🤝 Contributing

Contributions are welcome! Please see the main repository for contribution guidelines.

## 📜 License

This library is released under **CC0 1.0 Universal (Public Domain)**.

You are free to:
- Use in commercial and non-commercial projects
- Modify and extend
- Create derivative works

Attribution is appreciated but not required.

## 🔗 Related

- [Python Implementation](../../python/trim-format/)
- [TRIM Specification](../../TRIM-SPEC.md)
- [GitHub Repository](https://github.com/yourusername/trim-format)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/trim-format/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/trim-format/discussions)

---

**TRIM: Up to 70% fewer tokens, all the data.**

*Optimized for the AI era.*