/**
 * Test edge cases and error handling.
 * 
 * Tests:
 * - Error conditions
 * - Boundary cases
 * - Invalid inputs
 * - Empty structures
 * - Special scenarios
 */

import { 
  encode, 
  decode, 
  encodeFile,
  decodeFile,
  TRIMEncodeError, 
  TRIMDecodeError 
} from '../src/index';
import * as fs from 'fs/promises';
import * as path from 'path';
import * as os from 'os';

describe('Encoding Errors', () => {
  test('cannot encode null', () => {
    expect(() => {
      encode(null as any);
    }).toThrow(TRIMEncodeError);
  });

  test('cannot encode undefined', () => {
    expect(() => {
      encode(undefined as any);
    }).toThrow(TRIMEncodeError);
  });

  test('cannot encode array of non-objects', () => {
    expect(() => {
      encode([1, 2, 3] as any);
    }).toThrow(TRIMEncodeError);
  });

  test('cannot encode array with mixed types', () => {
    expect(() => {
      encode([{ name: 'John' }, 'string', 123] as any);
    }).toThrow(TRIMEncodeError);
  });

  test('duplicate abbreviations in dictionary', () => {
    const data = { name: 'John', age: 30 };
    const abbrevMap = { name: 'n', age: 'n' }; // Duplicate!
    expect(() => {
      encode(data, true, abbrevMap);
    }).toThrow(TRIMEncodeError);
  });
});

describe('Decoding Errors', () => {
  test('empty string returns empty object', () => {
    const decoded = decode('');
    expect(decoded).toEqual({});
  });

  test('whitespace-only string returns empty object', () => {
    const decoded = decode('   \n  \n  ');
    expect(decoded).toEqual({});
  });

  test('line without colon raises error', () => {
    expect(() => {
      decode('invalid line without colon');
    }).toThrow(TRIMDecodeError);
  });

  test('empty key raises error', () => {
    expect(() => {
      decode(':value');
    }).toThrow(TRIMDecodeError);
  });

  test('invalid dictionary line format', () => {
    expect(() => {
      decode('#TRIM-DICT:invalid_format');
    }).toThrow(TRIMDecodeError);
  });

  test('duplicate abbreviation in dictionary', () => {
    expect(() => {
      decode('#TRIM-DICT:name:n;age:n\nn:John');
    }).toThrow(TRIMDecodeError);
  });
});

describe('Empty Structures', () => {
  test('empty object', () => {
    const data = { metadata: {} };
    const encoded = encode(data);
    expect(encoded).toBe("metadata:E'object");
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.metadata).toBe('object');
  });

  test('empty array', () => {
    const data = { tags: [] };
    const encoded = encode(data);
    expect(encoded).toBe("tags:E'array");
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(Array.isArray(decoded.tags)).toBe(true);
  });

  test('empty string', () => {
    const data = { name: '' };
    const encoded = encode(data);
    expect(encoded).toBe('name:');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('object with all empty values', () => {
    const data = {
      emptyString: '',
      emptyObject: {},
      emptyArray: [],
      nullValue: null
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Empty Array Handling', () => {
  test('empty array list', () => {
    const data: any[] = [];
    const encoded = encode(data);
    expect(encoded).toBe('');
  });

  test('single empty object in array', () => {
    const data = [{}];
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Boundary Cases', () => {
  test('very long string value', () => {
    const longString = 'a'.repeat(10000);
    const data = { text: longString };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('deeply nested object (10 levels)', () => {
    let data: any = { value: 'deep' };
    for (let i = 0; i < 10; i++) {
      data = { level: data };
    }
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('large array (1000 elements)', () => {
    const data = { numbers: Array.from({ length: 1000 }, (_, i) => i) };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('many fields (100 fields)', () => {
    const data: any = {};
    for (let i = 0; i < 100; i++) {
      data[`field${i}`] = `value${i}`;
    }
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Special Characters in Keys', () => {
  test('keys with underscores', () => {
    const data = { user_name: 'John', email_address: 'john@example.com' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('keys with numbers', () => {
    const data = { field1: 'value1', field2: 'value2', field123: 'value123' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('keys with hyphens', () => {
    const data = { 'user-name': 'John', 'email-address': 'john@example.com' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('File Operations Edge Cases', () => {
  let tmpDir: string;

  beforeEach(async () => {
    tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), 'trim-test-'));
  });

  afterEach(async () => {
    await fs.rm(tmpDir, { recursive: true, force: true });
  });

  test('encode to file with nested directories', async () => {
    const nestedPath = path.join(tmpDir, 'nested', 'dir', 'test.trim');
    const data = { name: 'John', age: 30 };
    
    // Should create directories automatically
    await encodeFile(data, nestedPath);
    
    const content = await fs.readFile(nestedPath, 'utf-8');
    expect(content).toContain('name:John');
  });

  test('decode from non-existent file', async () => {
    await expect(
      decodeFile('nonexistent.trim')
    ).rejects.toThrow();
  });

  test('encode to file in non-writable location', async () => {
    // This test is platform-specific and may not work in all environments
    const invalidPath = '/root/test.trim';
    const data = { name: 'John' };
    
    await expect(
      encodeFile(data, invalidPath)
    ).rejects.toThrow();
  });
});

describe('Type Coercion Edge Cases', () => {
  test('number-like strings are parsed as numbers', () => {
    const trimStr = 'value:123';
    const decoded = decode(trimStr);
    expect(decoded.value).toBe(123);
    expect(typeof decoded.value).toBe('number');
  });

  test('boolean-like strings are parsed as booleans', () => {
    const trimStr = 'active:true\nverified:false';
    const decoded = decode(trimStr);
    expect(decoded.active).toBe(true);
    expect(decoded.verified).toBe(false);
  });

  test('null string is parsed as null', () => {
    const trimStr = 'value:null';
    const decoded = decode(trimStr);
    expect(decoded.value).toBeNull();
  });

  test('non-numeric strings remain strings', () => {
    const trimStr = 'value:abc123';
    const decoded = decode(trimStr);
    expect(decoded.value).toBe('abc123');
    expect(typeof decoded.value).toBe('string');
  });
});

describe('Indentation Edge Cases', () => {
  test('inconsistent indentation is handled', () => {
    // TRIM requires consistent single-space indentation
    const trimStr = 'parent:\n child:value';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({ parent: { child: 'value' } });
  });

  test('multiple spaces treated as single indent level', () => {
    const trimStr = 'parent:\n  child:value';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({ parent: { child: 'value' } });
  });
});

describe('Array Detection Edge Cases', () => {
  test('URL with comma is not treated as array', () => {
    const trimStr = 'url:https://example.com?a=1,b=2';
    const decoded = decode(trimStr);
    expect(typeof decoded.url).toBe('string');
    expect(decoded.url).toBe('https://example.com?a=1,b=2');
  });

  test('single value without comma is string', () => {
    const trimStr = 'value:single';
    const decoded = decode(trimStr);
    expect(typeof decoded.value).toBe('string');
    expect(decoded.value).toBe('single');
  });

  test('value with escaped comma is string', () => {
    const trimStr = 'value:hello\\, world';
    const decoded = decode(trimStr);
    expect(typeof decoded.value).toBe('string');
    expect(decoded.value).toBe('hello, world');
  });
});

describe('Multiple Records Edge Cases', () => {
  test('single record returns object not array', () => {
    const data = { name: 'John', age: 30 };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(Array.isArray(decoded)).toBe(false);
    expect(decoded).toEqual(data);
  });

  test('two records returns array', () => {
    const data = [
      { name: 'John' },
      { name: 'Jane' }
    ];
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(Array.isArray(decoded)).toBe(true);
    expect(decoded).toHaveLength(2);
  });

  test('blank lines between records', () => {
    const trimStr = 'name:John\n\nname:Jane';
    const decoded = decode(trimStr);
    expect(Array.isArray(decoded)).toBe(true);
    expect(decoded).toHaveLength(2);
  });

  test('multiple blank lines treated as single separator', () => {
    const trimStr = 'name:John\n\n\n\nname:Jane';
    const decoded = decode(trimStr);
    expect(Array.isArray(decoded)).toBe(true);
    expect(decoded).toHaveLength(2);
  });
});