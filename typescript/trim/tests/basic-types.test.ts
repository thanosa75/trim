/**
 * Test basic data type encoding and decoding.
 * 
 * Tests all supported TRIM data types:
 * - Strings
 * - Numbers (integers and floats)
 * - Booleans
 * - Null values
 * - Empty values
 */

import { encode, decode } from '../src/index';

describe('Strings', () => {
  test('simple string value', () => {
    const data = { name: 'John Smith' };
    const encoded = encode(data);
    expect(encoded).toBe('name:John Smith');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('empty string value', () => {
    const data = { name: '' };
    const encoded = encode(data);
    expect(encoded).toBe('name:');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('string with multiple spaces', () => {
    const data = { text: 'Hello   World' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('Unicode characters', () => {
    const data = { name: '张伟', emoji: '🚀' };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Numbers', () => {
  test('positive integer', () => {
    const data = { age: 30 };
    const encoded = encode(data);
    expect(encoded).toBe('age:30');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.age).toBe('number');
  });

  test('negative integer', () => {
    const data = { temp: -5 };
    const encoded = encode(data);
    expect(encoded).toBe('temp:-5');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.temp).toBe('number');
  });

  test('zero value', () => {
    const data = { count: 0 };
    const encoded = encode(data);
    expect(encoded).toBe('count:0');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('large integer (64-bit)', () => {
    const data = { bigint: 9223372036854775807 };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('positive float', () => {
    const data = { price: 19.99 };
    const encoded = encode(data);
    expect(encoded).toBe('price:19.99');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(typeof decoded.price).toBe('number');
  });

  test('negative float', () => {
    const data = { temp: -3.14 };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('scientific notation', () => {
    const data = { value: 1.5e10 };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Booleans', () => {
  test('true value', () => {
    const data = { active: true };
    const encoded = encode(data);
    expect(encoded).toBe('active:true');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.active).toBe(true);
  });

  test('false value', () => {
    const data = { verified: false };
    const encoded = encode(data);
    expect(encoded).toBe('verified:false');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.verified).toBe(false);
  });

  test('multiple booleans', () => {
    const data = { active: true, verified: false, premium: true };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Null', () => {
  test('null value', () => {
    const data = { middleName: null };
    const encoded = encode(data);
    expect(encoded).toBe('middleName:null');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.middleName).toBeNull();
  });

  test('multiple nulls', () => {
    const data = { field1: null, field2: null };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Mixed Types', () => {
  test('object with all data types', () => {
    const data = {
      name: 'John Smith',
      age: 30,
      price: 19.99,
      active: true,
      verified: false,
      middleName: null,
      empty: ''
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('type preservation', () => {
    const data = {
      text: 'hello',
      int: 123,
      float: 123.0,
      bool: true,
      null: null
    };
    const encoded = encode(data);
    const decoded = decode(encoded);

    expect(decoded.text).toBe('hello');
    expect(typeof decoded.text).toBe('string');

    expect(decoded.int).toBe(123);
    expect(typeof decoded.int).toBe('number');

    expect(decoded.float).toBe(123.0);
    expect(typeof decoded.float).toBe('number');

    expect(decoded.bool).toBe(true);
    expect(typeof decoded.bool).toBe('boolean');

    expect(decoded.null).toBeNull();
  });
});