/**
 * TRIM Format - Token-efficient Indented Notation for Data
 * 
 * A data serialization format optimized for token efficiency in Large Language Model (LLM) contexts.
 * Reduces token count by 50-70% compared to JSON while maintaining human readability.
 * 
 * Version: 0.8.0
 * Specification: TRIM Format Specification v0.8
 * 
 * @example
 * Basic Usage:
 * ```typescript
 * import * as trim from '@trim-format/trim';
 * 
 * // Encode JavaScript object to TRIM
 * const data = { name: "John", age: 30 };
 * const trimStr = trim.encode(data);
 * 
 * // Decode TRIM to JavaScript object
 * const decoded = trim.decode(trimStr);
 * 
 * // JSON conversion helpers
 * const jsonStr = '{"name": "John", "age": 30}';
 * const trimStr = trim.jsonToTrim(jsonStr);
 * const jsonStr = trim.trimToJson(trimStr);
 * ```
 */

// Core functions
export { encode, encodeFile } from './encoder';
export { decode, decodeFile } from './decoder';

// JSON helpers
export {
  jsonToTrim,
  trimToJson,
  jsonFileToTrimFile,
  trimFileToJsonFile
} from './json-helpers';

// Exceptions
export {
  TRIMError,
  TRIMEncodeError,
  TRIMDecodeError
} from './exceptions';

// Version
export const VERSION = '0.8.0';