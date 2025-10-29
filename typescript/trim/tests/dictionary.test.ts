/**
 * Test dictionary feature for field abbreviations.
 * 
 * Tests:
 * - Dictionary line parsing
 * - Field abbreviation mapping
 * - Dictionary with encoding/decoding
 * - Multiple records with dictionary
 * - Edge cases
 */

import { encode, decode, TRIMEncodeError, TRIMDecodeError } from '../src/index';

describe('Dictionary Parsing', () => {
  test('simple dictionary line', () => {
    const trimStr = '#TRIM-DICT:name:n;age:a\nn:John\na:30';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({ name: 'John', age: 30 });
  });

  test('multiple mappings', () => {
    const trimStr = '#TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca\nsc:112458\nfc:41234\nca:2014-06-06';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({
      stargazers_count: 112458,
      forks_count: 41234,
      created_at: '2014-06-06'
    });
  });

  test('dictionary with nested objects', () => {
    const trimStr = '#TRIM-DICT:address:a;city:c;state:s\na:\n c:San Francisco\n s:CA';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({
      address: {
        city: 'San Francisco',
        state: 'CA'
      }
    });
  });

  test('empty dictionary line', () => {
    const trimStr = '#TRIM-DICT:\nname:John';
    const decoded = decode(trimStr);
    expect(decoded).toEqual({ name: 'John' });
  });
});

describe('Dictionary Encoding', () => {
  test('simple encoding with dictionary', () => {
    const data = { name: 'John', age: 30 };
    const abbrevMap = { name: 'n', age: 'a' };
    const encoded = encode(data, true, abbrevMap);
    expect(encoded).toContain('#TRIM-DICT:');
    expect(encoded).toContain('n:John');
    expect(encoded).toContain('a:30');

    // Verify round-trip
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('nested object with dictionary', () => {
    const data = {
      person: {
        name: 'John',
        age: 30
      }
    };
    const abbrevMap = { person: 'p', name: 'n', age: 'a' };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('partial abbreviation', () => {
    const data = { name: 'John', age: 30, city: 'SF' };
    const abbrevMap = { name: 'n' }; // Only abbreviate 'name'
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Dictionary with Arrays', () => {
  test('simple array with dictionary', () => {
    const data = { tags: ['web', 'mobile', 'desktop'] };
    const abbrevMap = { tags: 't' };
    const encoded = encode(data, true, abbrevMap);
    expect(encoded).toContain('t:web,mobile,desktop');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('object array with dictionary', () => {
    const data = {
      users: [
        { name: 'Alice', role: 'Engineer' },
        { name: 'Bob', role: 'Designer' }
      ]
    };
    const abbrevMap = { users: 'u', name: 'n', role: 'r' };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Dictionary with Multiple Records', () => {
  test('two records with dictionary', () => {
    const data = [
      { name: 'Alice', age: 30 },
      { name: 'Bob', age: 25 }
    ];
    const abbrevMap = { name: 'n', age: 'a' };
    const encoded = encode(data, true, abbrevMap);

    // Dictionary should appear only once at the top
    const dictCount = (encoded.match(/#TRIM-DICT:/g) || []).length;
    expect(dictCount).toBe(1);

    // Should have blank line separator
    expect(encoded).toContain('\n\n');

    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('multiple complex records with dictionary', () => {
    const data = [
      {
        id: 1,
        person: {
          name: 'Alice',
          email: 'alice@example.com'
        }
      },
      {
        id: 2,
        person: {
          name: 'Bob',
          email: 'bob@example.com'
        }
      }
    ];
    const abbrevMap = { person: 'p', name: 'n', email: 'e' };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Dictionary Edge Cases', () => {
  test('duplicate abbreviations raise error', () => {
    const data = { name: 'John', age: 30 };
    const abbrevMap = { name: 'n', age: 'n' }; // Duplicate!

    expect(() => {
      encode(data, true, abbrevMap);
    }).toThrow(TRIMEncodeError);
  });

  test('abbreviation same as full name', () => {
    const data = { name: 'John', n: 'value' };
    const abbrevMap = { name: 'n' };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    // This should work - 'name' becomes 'n', and 'n' stays 'n'
    expect('name' in decoded || 'n' in decoded).toBe(true);
  });

  test('long field names', () => {
    const data = {
      very_long_field_name_that_should_be_abbreviated: 'value1',
      another_extremely_long_field_name: 'value2'
    };
    const abbrevMap = {
      very_long_field_name_that_should_be_abbreviated: 'v1',
      another_extremely_long_field_name: 'v2'
    };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('single character abbreviations', () => {
    const data = { name: 'John', age: 30, email: 'john@example.com' };
    const abbrevMap = { name: 'n', age: 'a', email: 'e' };
    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('GitHub Example', () => {
  test('GitHub repo with dictionary', () => {
    const data = {
      id: 28457823,
      name: 'kubernetes',
      full_name: 'kubernetes/kubernetes',
      owner: {
        login: 'kubernetes',
        id: 13629408,
        type: 'Organization'
      },
      description: 'Production-Grade Container Orchestration',
      language: 'Go',
      stargazers_count: 112458,
      forks_count: 41234,
      topics: ['kubernetes', 'containers', 'orchestration'],
      top_contributors: [
        {
          login: 'k8s-bot',
          contributions: 8234
        }
      ]
    };

    const abbrevMap = {
      full_name: 'fn',
      owner: 'o',
      description: 'd',
      language: 'lg',
      stargazers_count: 'sc',
      forks_count: 'fc',
      topics: 'tp',
      top_contributors: 'tc',
      login: 'ln',
      contributions: 'cn'
    };

    const encoded = encode(data, true, abbrevMap);

    // Verify dictionary line exists
    expect(encoded).toContain('#TRIM-DICT:');

    // Verify abbreviations are used
    expect(encoded).toContain('fn:');
    expect(encoded).toContain('sc:');
    expect(encoded).toContain('fc:');

    // Verify round-trip
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('multiple GitHub repos with dictionary', () => {
    const data = [
      {
        id: 1,
        name: 'kubernetes',
        stargazers_count: 112458,
        forks_count: 41234
      },
      {
        id: 2,
        name: 'docker',
        stargazers_count: 98765,
        forks_count: 32100
      }
    ];

    const abbrevMap = {
      stargazers_count: 'sc',
      forks_count: 'fc'
    };

    const encoded = encode(data, true, abbrevMap);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(Array.isArray(decoded)).toBe(true);
    expect(decoded).toHaveLength(2);
  });
});

describe('Dictionary Without Use Flag', () => {
  test('no dictionary when flag is false', () => {
    const data = { name: 'John', age: 30 };
    const abbrevMap = { name: 'n', age: 'a' };
    const encoded = encode(data, false, abbrevMap);

    // Should not have dictionary line
    expect(encoded).not.toContain('#TRIM-DICT:');

    // Should use full field names
    expect(encoded).toContain('name:John');
    expect(encoded).toContain('age:30');
  });

  test('no dictionary when abbrev_map is undefined', () => {
    const data = { name: 'John', age: 30 };
    const encoded = encode(data, true, undefined);

    // Should not have dictionary line
    expect(encoded).not.toContain('#TRIM-DICT:');
  });
});