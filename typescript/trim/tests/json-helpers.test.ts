/**
 * Test JSON conversion helpers.
 * 
 * Tests:
 * - JSON string to TRIM string
 * - TRIM string to JSON string
 * - JSON file to TRIM file
 * - TRIM file to JSON file
 * - Error handling
 */

import { 
  jsonToTrim, 
  trimToJson, 
  jsonFileToTrimFile, 
  trimFileToJsonFile,
  decode,
  TRIMEncodeError,
  TRIMDecodeError
} from '../src/index';
import * as fs from 'fs/promises';
import * as path from 'path';
import * as os from 'os';

describe('JSON to TRIM', () => {
  test('simple JSON to TRIM conversion', () => {
    const jsonStr = '{"name": "John", "age": 30}';
    const trimStr = jsonToTrim(jsonStr);
    expect(trimStr).toContain('name:John');
    expect(trimStr).toContain('age:30');
  });

  test('nested JSON to TRIM conversion', () => {
    const jsonStr = '{"person": {"name": "John", "age": 30}}';
    const trimStr = jsonToTrim(jsonStr);
    expect(trimStr).toContain('person:');
    expect(trimStr).toContain(' name:John');
  });

  test('JSON array to TRIM conversion', () => {
    const jsonStr = '{"tags": ["web", "mobile", "desktop"]}';
    const trimStr = jsonToTrim(jsonStr);
    expect(trimStr).toContain('tags:web,mobile,desktop');
  });

  test('JSON to TRIM with dictionary', () => {
    const jsonStr = '{"name": "John", "age": 30}';
    const abbrevMap = { name: 'n', age: 'a' };
    const trimStr = jsonToTrim(jsonStr, true, abbrevMap);
    expect(trimStr).toContain('#TRIM-DICT:');
    expect(trimStr).toContain('n:John');
  });

  test('invalid JSON raises error', () => {
    const jsonStr = '{"name": "John", invalid}';
    expect(() => {
      jsonToTrim(jsonStr);
    }).toThrow(TRIMEncodeError);
  });
});

describe('TRIM to JSON', () => {
  test('simple TRIM to JSON conversion', () => {
    const trimStr = 'name:John\nage:30';
    const jsonStr = trimToJson(trimStr);
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ name: 'John', age: 30 });
  });

  test('nested TRIM to JSON conversion', () => {
    const trimStr = 'person:\n name:John\n age:30';
    const jsonStr = trimToJson(trimStr);
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ person: { name: 'John', age: 30 } });
  });

  test('TRIM to JSON compact format', () => {
    const trimStr = 'name:John\nage:30';
    const jsonStr = trimToJson(trimStr);
    expect(jsonStr).not.toContain('\n'); // Compact format by default
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ name: 'John', age: 30 });
  });

  test('TRIM to JSON with indentation', () => {
    const trimStr = 'name:John\nage:30';
    const jsonStr = trimToJson(trimStr, 2);
    expect(jsonStr).toContain('\n'); // Indented format
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ name: 'John', age: 30 });
  });

  test('TRIM with dictionary to JSON', () => {
    const trimStr = '#TRIM-DICT:name:n;age:a\nn:John\na:30';
    const jsonStr = trimToJson(trimStr);
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ name: 'John', age: 30 });
  });
});

describe('File Conversions', () => {
  let tmpDir: string;

  beforeEach(async () => {
    tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), 'trim-test-'));
  });

  afterEach(async () => {
    await fs.rm(tmpDir, { recursive: true, force: true });
  });

  test('JSON file to TRIM file conversion', async () => {
    const jsonPath = path.join(tmpDir, 'test.json');
    const trimPath = path.join(tmpDir, 'test.trim');

    // Write JSON file
    const data = { name: 'John', age: 30 };
    await fs.writeFile(jsonPath, JSON.stringify(data));

    // Convert to TRIM
    await jsonFileToTrimFile(jsonPath, trimPath);

    // Verify TRIM file
    const trimContent = await fs.readFile(trimPath, 'utf-8');
    expect(trimContent).toContain('name:John');
  });

  test('TRIM file to JSON file conversion', async () => {
    const trimPath = path.join(tmpDir, 'test.trim');
    const jsonPath = path.join(tmpDir, 'test.json');

    // Write TRIM file
    await fs.writeFile(trimPath, 'name:John\nage:30');

    // Convert to JSON
    await trimFileToJsonFile(trimPath, jsonPath);

    // Verify JSON file
    const jsonContent = await fs.readFile(jsonPath, 'utf-8');
    const data = JSON.parse(jsonContent);
    expect(data).toEqual({ name: 'John', age: 30 });
  });

  test('JSON file to TRIM file with dictionary', async () => {
    const jsonPath = path.join(tmpDir, 'test.json');
    const trimPath = path.join(tmpDir, 'test.trim');

    // Write JSON file
    const data = { name: 'John', age: 30 };
    await fs.writeFile(jsonPath, JSON.stringify(data));

    // Convert to TRIM with dictionary
    const abbrevMap = { name: 'n', age: 'a' };
    await jsonFileToTrimFile(jsonPath, trimPath, true, abbrevMap);

    // Verify TRIM file has dictionary
    const trimContent = await fs.readFile(trimPath, 'utf-8');
    expect(trimContent).toContain('#TRIM-DICT:');
  });

  test('round-trip file conversion (JSON -> TRIM -> JSON)', async () => {
    const json1Path = path.join(tmpDir, 'original.json');
    const trimPath = path.join(tmpDir, 'converted.trim');
    const json2Path = path.join(tmpDir, 'final.json');

    // Original data
    const originalData = {
      name: 'John',
      age: 30,
      address: {
        city: 'SF',
        state: 'CA'
      },
      tags: ['web', 'mobile']
    };

    // Write original JSON
    await fs.writeFile(json1Path, JSON.stringify(originalData));

    // Convert to TRIM
    await jsonFileToTrimFile(json1Path, trimPath);

    // Convert back to JSON
    await trimFileToJsonFile(trimPath, json2Path);

    // Verify data is preserved
    const finalContent = await fs.readFile(json2Path, 'utf-8');
    const finalData = JSON.parse(finalContent);
    expect(finalData).toEqual(originalData);
  });
});

describe('Error Handling', () => {
  test('JSON file not found', async () => {
    await expect(
      jsonFileToTrimFile('nonexistent.json', 'output.trim')
    ).rejects.toThrow();
  });

  test('TRIM file not found', async () => {
    await expect(
      trimFileToJsonFile('nonexistent.trim', 'output.json')
    ).rejects.toThrow();
  });

  test('invalid TRIM to JSON', () => {
    const trimStr = 'invalid trim format without colon';
    expect(() => {
      trimToJson(trimStr);
    }).toThrow(TRIMDecodeError);
  });
});

describe('Unicode Handling', () => {
  test('Unicode in JSON to TRIM conversion', () => {
    const jsonStr = '{"name": "张伟", "emoji": "🚀"}';
    const trimStr = jsonToTrim(jsonStr);
    const decoded = decode(trimStr);
    expect(decoded).toEqual({ name: '张伟', emoji: '🚀' });
  });

  test('Unicode in TRIM to JSON conversion', () => {
    const trimStr = 'name:张伟\nemoji:🚀';
    const jsonStr = trimToJson(trimStr);
    const data = JSON.parse(jsonStr);
    expect(data).toEqual({ name: '张伟', emoji: '🚀' });
  });

  test('Unicode in file conversions', async () => {
    const tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), 'trim-test-'));
    try {
      const jsonPath = path.join(tmpDir, 'test.json');
      const trimPath = path.join(tmpDir, 'test.trim');

      const data = { name: '张伟', city: '北京' };
      await fs.writeFile(jsonPath, JSON.stringify(data));

      await jsonFileToTrimFile(jsonPath, trimPath);

      const trimContent = await fs.readFile(trimPath, 'utf-8');
      const decoded = decode(trimContent);
      expect(decoded).toEqual(data);
    } finally {
      await fs.rm(tmpDir, { recursive: true, force: true });
    }
  });
});