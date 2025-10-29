/**
 * Test nested objects and arrays.
 * 
 * Tests:
 * - Nested objects (indentation-based)
 * - Simple arrays (comma-separated)
 * - Object arrays (numeric indices)
 * - Mixed nesting
 * - Empty structures
 */

import { encode, decode } from '../src/index';

describe('Nested Objects', () => {
  test('single level nesting', () => {
    const data = {
      person: {
        name: 'John',
        age: 30
      }
    };
    const encoded = encode(data);
    expect(encoded).toBe('person:\n name:John\n age:30');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('two level nesting', () => {
    const data = {
      company: {
        department: {
          name: 'Engineering',
          code: 'ENG-01'
        }
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('three level nesting', () => {
    const data = {
      root: {
        level1: {
          level2: {
            value: 'deep'
          }
        }
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('multiple nested objects at same level', () => {
    const data = {
      address: {
        street: '123 Main St',
        city: 'San Francisco'
      },
      contacts: {
        email: 'john@example.com',
        phone: '+1-555-0123'
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('empty nested object', () => {
    const data = { metadata: {} };
    const encoded = encode(data);
    expect(encoded).toBe("metadata:E'object");
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Simple Arrays', () => {
  test('array of strings', () => {
    const data = { tags: ['web', 'mobile', 'desktop'] };
    const encoded = encode(data);
    expect(encoded).toBe('tags:web,mobile,desktop');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(Array.isArray(decoded.tags)).toBe(true);
    expect(decoded.tags).toHaveLength(3);
  });

  test('array of numbers', () => {
    const data = { scores: [85, 90, 95] };
    const encoded = encode(data);
    expect(encoded).toBe('scores:85,90,95');
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('single element array', () => {
    // Note: Single element arrays without commas are decoded as strings in TRIM
    const data = { tags: ['only'] };
    const encoded = encode(data);
    expect(encoded).toBe('tags:only');
    const decoded = decode(encoded);
    // Single element becomes a string (no comma to indicate array)
    expect(decoded).toEqual({ tags: 'only' });
    expect(typeof decoded.tags).toBe('string');
  });

  test('empty array', () => {
    const data = { tags: [] };
    const encoded = encode(data);
    expect(encoded).toBe("tags:E'array");
    const decoded = decode(encoded);
    expect(decoded).toEqual({ tags: [] });
    expect(Array.isArray(decoded.tags)).toBe(true);
  });

  test('array elements with spaces', () => {
    const data = { items: ['item one', 'item two', 'item three'] };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Object Arrays', () => {
  test('array of simple objects', () => {
    const data = {
      employees: [
        { name: 'Alice', role: 'Engineer' },
        { name: 'Bob', role: 'Designer' }
      ]
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded.employees).toHaveLength(2);
    expect(decoded.employees[0].name).toBe('Alice');
  });

  test('array of nested objects', () => {
    const data = {
      users: [
        {
          name: 'Alice',
          address: {
            city: 'SF',
            state: 'CA'
          }
        },
        {
          name: 'Bob',
          address: {
            city: 'NY',
            state: 'NY'
          }
        }
      ]
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('array with single object', () => {
    const data = {
      items: [
        { name: 'Item A', price: 10 }
      ]
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Mixed Structures', () => {
  test('object with both nested objects and arrays', () => {
    const data = {
      name: 'John',
      age: 30,
      address: {
        street: '123 Main St',
        city: 'SF'
      },
      skills: ['Python', 'JavaScript', 'Go']
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('nested object containing arrays', () => {
    const data = {
      person: {
        name: 'John',
        skills: ['Python', 'Go'],
        scores: [85, 90, 95]
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('array inside nested object', () => {
    const data = {
      company: {
        name: 'TechCorp',
        departments: ['Engineering', 'Sales', 'Marketing']
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('complex GitHub example from spec', () => {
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
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Multiple Records', () => {
  test('two records', () => {
    const data = [
      { id: 1, name: 'Alice' },
      { id: 2, name: 'Bob' }
    ];
    const encoded = encode(data);
    expect(encoded).toContain('\n\n'); // Blank line separator
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(Array.isArray(decoded)).toBe(true);
    expect(decoded).toHaveLength(2);
  });

  test('three records', () => {
    const data = [
      { id: 1, name: 'Alice' },
      { id: 2, name: 'Bob' },
      { id: 3, name: 'Carol' }
    ];
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
    expect(decoded).toHaveLength(3);
  });

  test('records with nested objects', () => {
    const data = [
      {
        id: 1,
        person: {
          name: 'Alice',
          age: 30
        }
      },
      {
        id: 2,
        person: {
          name: 'Bob',
          age: 25
        }
      }
    ];
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});

describe('Real World Examples', () => {
  test('simple contact from spec', () => {
    const data = {
      name: 'John Smith',
      email: 'john@example.com',
      phone: '+1-555-0123',
      active: true
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });

  test('nested address from spec', () => {
    const data = {
      name: 'Sarah Johnson',
      title: 'Senior Software Engineer',
      company: 'TechCorp Inc',
      address: {
        street: '456 Oak Avenue',
        city: 'San Francisco',
        state: 'CA',
        zip: '94102-1234'
      },
      contacts: {
        email: 'sarah@techcorp.com',
        mobile: '+1-415-555-0123'
      }
    };
    const encoded = encode(data);
    const decoded = decode(encoded);
    expect(decoded).toEqual(data);
  });
});