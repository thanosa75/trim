/**
 * TRIM Format JSON Conversion Helpers
 * 
 * Utilities for converting between JSON and TRIM formats.
 * Supports both string and file-based conversions.
 */

import { encode } from './encoder';
import { decode } from './decoder';
import { TRIMEncodeError, TRIMDecodeError } from './exceptions';

/**
 * Convert a JSON string to TRIM format.
 * 
 * @param jsonStr - JSON format string
 * @param useDictionary - Whether to use dictionary abbreviations
 * @param abbrevMap - Optional mapping of full field names to abbreviations
 * @returns TRIM format string
 * @throws {TRIMEncodeError} If conversion fails
 * 
 * @example
 * ```typescript
 * jsonToTrim('{"name": "John", "age": 30}')
 * // Returns: 'name:John\nage:30'
 * ```
 */
export function jsonToTrim(
  jsonStr: string,
  useDictionary: boolean = false,
  abbrevMap?: Record<string, string>
): string {
  try {
    const obj = JSON.parse(jsonStr);
    return encode(obj, useDictionary, abbrevMap);
  } catch (error: any) {
    if (error instanceof SyntaxError) {
      throw new TRIMEncodeError(`Invalid JSON: ${error.message}`);
    }
    throw new TRIMEncodeError(`Error converting JSON to TRIM: ${error}`);
  }
}

/**
 * Convert a TRIM format string to JSON.
 * 
 * @param trimStr - TRIM format string
 * @param indent - Number of spaces for JSON indentation (undefined for compact)
 * @returns JSON format string
 * @throws {TRIMDecodeError} If TRIM format is invalid
 * 
 * @example
 * ```typescript
 * trimToJson('name:John\nage:30')
 * // Returns: '{"name":"John","age":30}'
 * 
 * trimToJson('name:John\nage:30', 2)
 * // Returns: '{\n  "name": "John",\n  "age": 30\n}'
 * ```
 */
export function trimToJson(
  trimStr: string,
  indent?: number
): string {
  try {
    const obj = decode(trimStr);
    return JSON.stringify(obj, null, indent);
  } catch (error) {
    throw new TRIMDecodeError(`Error converting TRIM to JSON: ${error}`);
  }
}

/**
 * Convert a JSON file to TRIM format file.
 * 
 * @param jsonFilepath - Path to input JSON file
 * @param trimFilepath - Path to output TRIM file
 * @param useDictionary - Whether to use dictionary abbreviations
 * @param abbrevMap - Optional mapping of full field names to abbreviations
 * @throws {TRIMEncodeError} If conversion fails
 * 
 * @example
 * ```typescript
 * await jsonFileToTrimFile('data.json', 'data.trim')
 * ```
 */
export async function jsonFileToTrimFile(
  jsonFilepath: string,
  trimFilepath: string,
  useDictionary: boolean = false,
  abbrevMap?: Record<string, string>
): Promise<void> {
  try {
    const fs = await import('fs/promises');
    const jsonStr = await fs.readFile(jsonFilepath, 'utf-8');
    const trimStr = jsonToTrim(jsonStr, useDictionary, abbrevMap);
    await fs.writeFile(trimFilepath, trimStr, 'utf-8');
  } catch (error: any) {
    if (error.code === 'ENOENT') {
      throw error;  // Re-throw file not found
    }
    throw new TRIMEncodeError(`Error converting JSON file to TRIM: ${error}`);
  }
}

/**
 * Convert a TRIM format file to JSON file.
 * 
 * @param trimFilepath - Path to input TRIM file
 * @param jsonFilepath - Path to output JSON file
 * @param indent - Number of spaces for JSON indentation (2 by default)
 * @throws {TRIMDecodeError} If TRIM format is invalid
 * 
 * @example
 * ```typescript
 * await trimFileToJsonFile('data.trim', 'data.json')
 * ```
 */
export async function trimFileToJsonFile(
  trimFilepath: string,
  jsonFilepath: string,
  indent: number = 2
): Promise<void> {
  try {
    const fs = await import('fs/promises');
    const trimStr = await fs.readFile(trimFilepath, 'utf-8');
    const jsonStr = trimToJson(trimStr, indent);
    await fs.writeFile(jsonFilepath, jsonStr, 'utf-8');
  } catch (error: any) {
    if (error.code === 'ENOENT') {
      throw error;  // Re-throw file not found
    }
    throw new TRIMDecodeError(`Error converting TRIM file to JSON: ${error}`);
  }
}