/**
 * Test escaping rules for special characters.
 * 
 * Tests all escape sequences as per TRIM specification:
 * - \\ → \ (backslash)
 * - \: → : (colon)
 * - \, → , (comma)
 * - \n → newline
 * 
 * Processing order is critical for correct escaping/unescaping.
 */

import { encode, decode } from '../src/index';

describe('Colon Escaping', () => {
  test('URL with protocol (https://)', () => {
    const data = { url: 'https://example.com' };
    const encoded = encode(data);
    expect(encoded).toBe('url:https\\://example.com');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.url).toBe('https://example.com');
  });

  test('time value with colons', () => {
    const data = { time: '14:30:00' };
    const encoded = encode(data);
    expect(encoded).toBe('time:14\\:30\\:00');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.time).toBe('14:30:00');
  });

  test('value with multiple colons', () => {
    const data = { path: 'C:\\Users\\Documents' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('colon at start of value', () => {
    const data = { text: ':start' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('colon at end of value', () => {
    const data = { text: 'end:' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Comma Escaping', () => {
  test('comma in string value (not array)', () => {
    const data = { description: 'Hello, world, how are you?' };
    const encoded = encode(data);
    expect(encoded).toBe('description:Hello\\, world\\, how are you?');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.description).toBe('string');
  });

  test('address with comma', () => {
    const data = { address: '123 Main St, Apt 4B' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.address).toBe('string');
  });

  test('array where elements contain commas', () => {
    const data = { cities: ['San Francisco, CA', 'New York, NY', 'Austin, TX'] };
    const encoded = encode(data);
    expect(encoded).toContain('San Francisco\\, CA');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.cities).toHaveLength(3);
    expect(decoded.cities[0]).toBe('San Francisco, CA');
  });

  test('value with multiple commas', () => {
    const data = { text: 'one, two, three, four' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.text).toBe('string');
  });
});

describe('Newline Escaping', () => {
  test('single newline in value', () => {
    const data = { text: 'Line 1\nLine 2' };
    const encoded = encode(data);
    expect(encoded).toBe('text:Line 1\\nLine 2');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.text).toBe('Line 1\nLine 2');
  });

  test('multiple newlines', () => {
    const data = { text: 'Line 1\nLine 2\nLine 3' };
    const encoded = encode(data);
    expect(encoded).toBe('text:Line 1\\nLine 2\\nLine 3');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('newline at start of value', () => {
    const data = { text: '\nStart' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('newline at end of value', () => {
    const data = { text: 'End\n' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Backslash Escaping', () => {
  test('single backslash', () => {
    const data = { path: 'C:\\Users' };
    const encoded = encode(data);
    expect(encoded).toBe('path:C\\:\\\\Users');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.path).toBe('C:\\Users');
  });

  test('double backslash', () => {
    const data = { path: 'C:\\\\Users' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('Windows file path', () => {
    const data = { path: 'C:\\Users\\Documents\\file.txt' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.path).toBe('C:\\Users\\Documents\\file.txt');
  });

  test('regex pattern with backslashes', () => {
    const data = { regex: '\\d+\\.\\d+' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.regex).toBe('\\d+\\.\\d+');
  });
});

describe('Combined Escaping', () => {
  test('URL with query parameters (colon and comma)', () => {
    const data = { url: 'https://example.com?a=1,b=2' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('value with all escape sequences', () => {
    const data = { text: 'Path: C:\\Users\nURL: https://example.com\nList: a, b, c' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('backslash immediately before colon', () => {
    const data = { text: 'test\\:value' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.text).toBe('test\\:value');
  });

  test('backslash immediately before comma', () => {
    const data = { text: 'test\\,value' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.text).toBe('test\\,value');
  });

  test('backslash before newline escape', () => {
    const data = { text: 'test\\\nvalue' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Escape Processing Order', () => {
  test('backslash then colon', () => {
    // Input: "test\\:value" should become "test\:value" (literal backslash-colon)
    const trimStr = 'key:test\\\\\\:value';
    const decoded = decode(trimStr);
    expect(decoded.key).toBe('test\\:value');
  });

  test('backslash then comma', () => {
    const trimStr = 'key:test\\\\\\,value';
    const decoded = decode(trimStr);
    expect(decoded.key).toBe('test\\,value');
  });

  test('backslash then newline', () => {
    // \\n in TRIM file → newline character
    const trimStr = 'key:test\\nvalue';
    const decoded = decode(trimStr);
    expect(decoded.key).toBe('test\nvalue'); // Actual newline

    // \\\\n in TRIM file → literal \n (backslash + n)
    const trimStr2 = 'key:test\\\\nvalue';
    const decoded2 = decode(trimStr2);
    expect(decoded2.key).toBe('test\\nvalue'); // Literal backslash + n
  });

  test('complex escape sequence', () => {
    const data = { path: 'C:\\\\Users\\\\test\\nNew line' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Edge Cases', () => {
  test('value that is only a backslash', () => {
    const data = { value: '\\' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('value that is only a colon', () => {
    const data = { value: ':' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('value that is only a comma', () => {
    const data = { value: ',' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('empty values remain empty', () => {
    const data = { value: '' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('many consecutive backslashes', () => {
    const data = { value: '\\\\\\\\' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.value).toBe('\\\\\\\\');
  });
});