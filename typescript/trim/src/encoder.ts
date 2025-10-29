/**
 * TRIM Format Encoder
 * 
 * Encodes JavaScript objects into TRIM format strings.
 * Supports dictionary mappings, nested objects, arrays, and all JavaScript data types.
 */

import { TRIMEncodeError } from './exceptions';

/**
 * Escape special characters in TRIM values.
 * 
 * Escaping order (as per spec):
 * 1. \ → \\ (backslash first!)
 * 2. : → \: (colon)
 * 3. , → \, (comma)
 * 4. newline → \n
 */
function escapeValue(value: string): string {
  let escaped = String(value);
  escaped = escaped.replace(/\\/g, '\\\\');  // Backslash first!
  escaped = escaped.replace(/:/g, '\\:');
  escaped = escaped.replace(/,/g, '\\,');
  escaped = escaped.replace(/\n/g, '\\n');
  return escaped;
}

/**
 * Generate the #TRIM-DICT: line from abbreviation mapping.
 */
function generateDictionaryLine(abbrevMap: Record<string, string>): string {
  if (!abbrevMap || Object.keys(abbrevMap).length === 0) {
    return '';
  }
  
  // Validate abbreviations are unique
  const abbrevs = Object.values(abbrevMap);
  const uniqueAbbrevs = new Set(abbrevs);
  if (abbrevs.length !== uniqueAbbrevs.size) {
    throw new TRIMEncodeError('Duplicate abbreviations in dictionary mapping');
  }
  
  // Format: full_name:abbrev;another:ab
  const mappings = Object.entries(abbrevMap).map(([full, abbrev]) => `${full}:${abbrev}`);
  return `#TRIM-DICT:${mappings.join(';')}`;
}

/**
 * Encode a single object into TRIM format.
 */
function encodeObject(
  obj: Record<string, any>,
  indent: number,
  abbrevMap: Record<string, string>
): string {
  const lines: string[] = [];
  const prefix = ' '.repeat(indent);
  
  for (const [key, value] of Object.entries(obj)) {
    // Apply abbreviation if available
    const displayKey = abbrevMap[key] || key;
    
    if (value === null) {
      lines.push(`${prefix}${displayKey}:null`);
    } else if (typeof value === 'boolean') {
      // Must check boolean before number (in JS, typeof true is 'boolean')
      lines.push(`${prefix}${displayKey}:${value}`);
    } else if (typeof value === 'number') {
      lines.push(`${prefix}${displayKey}:${value}`);
    } else if (typeof value === 'string') {
      const escaped = escapeValue(value);
      lines.push(`${prefix}${displayKey}:${escaped}`);
    } else if (typeof value === 'object' && !Array.isArray(value)) {
      // Nested object
      if (Object.keys(value).length > 0) {
        lines.push(`${prefix}${displayKey}:`);
        lines.push(encodeObject(value, indent + 1, abbrevMap));
      } else {
        // Empty object - use E'object marker
        lines.push(`${prefix}${displayKey}:E'object`);
      }
    } else if (Array.isArray(value)) {
      if (value.length === 0) {
        // Empty array - use E'array marker
        lines.push(`${prefix}${displayKey}:E'array`);
      } else if (typeof value[0] === 'object' && value[0] !== null && !Array.isArray(value[0])) {
        // Object array - use numeric indices
        lines.push(`${prefix}${displayKey}:`);
        for (let i = 0; i < value.length; i++) {
          lines.push(`${prefix} ${i}:`);
          lines.push(encodeObject(value[i], indent + 2, abbrevMap));
        }
      } else {
        // Simple array - comma-separated
        // Escape each element
        const escapedItems = value.map(item => escapeValue(String(item)));
        lines.push(`${prefix}${displayKey}:${escapedItems.join(',')}`);
      }
    } else {
      // Fallback for other types - convert to string
      const escaped = escapeValue(String(value));
      lines.push(`${prefix}${displayKey}:${escaped}`);
    }
  }
  
  return lines.join('\n');
}

/**
 * Encode a JavaScript object (or array of objects) into TRIM format.
 * 
 * Supports:
 * - Optional dictionary mappings for token optimization
 * - Nested objects (indentation-based)
 * - Simple arrays (comma-separated)
 * - Object arrays (numeric indices)
 * - All JavaScript data types (string, number, boolean, null)
 * - Proper escape sequence handling
 * - Multiple records (separated by blank lines)
 * 
 * @param obj - JavaScript object or array of objects to encode
 * @param useDictionary - Whether to use dictionary abbreviations
 * @param abbrevMap - Optional mapping of full field names to abbreviations
 * @returns TRIM format string
 * @throws {TRIMEncodeError} If encoding fails
 * 
 * @example
 * ```typescript
 * encode({ name: "John", age: 30 })
 * // Returns: 'name:John\nage:30'
 * 
 * encode({ name: "John" }, true, { name: "n" })
 * // Returns: '#TRIM-DICT:name:n\nn:John'
 * ```
 */
export function encode(
  obj: Record<string, any> | Record<string, any>[],
  useDictionary: boolean = false,
  abbrevMap?: Record<string, string>
): string {
  if (obj === null || obj === undefined) {
    throw new TRIMEncodeError('Cannot encode null or undefined');
  }
  
  // Handle array of records
  if (Array.isArray(obj)) {
    if (obj.length === 0) {
      return '';
    }
    
    // Validate all items are objects
    if (!obj.every(item => typeof item === 'object' && item !== null && !Array.isArray(item))) {
      throw new TRIMEncodeError('Array must contain only objects');
    }
    
    const lines: string[] = [];
    
    // Add dictionary line if requested
    if (useDictionary && abbrevMap) {
      const dictLine = generateDictionaryLine(abbrevMap);
      if (dictLine) {
        lines.push(dictLine);
      }
    }
    
    // Only use abbreviations if useDictionary is true AND abbrevMap is provided
    const activeAbbrevMap = (useDictionary && abbrevMap) ? abbrevMap : {};
    
    // For single-element arrays, we need to add a trailing blank line to indicate it's an array
    const needsArrayMarker = obj.length === 1;
    
    for (let i = 0; i < obj.length; i++) {
      if (i > 0) {
        lines.push('');  // Blank line separator
      }
      const encoded = encodeObject(obj[i], 0, activeAbbrevMap);
      // Handle empty objects in arrays - they need a marker to be detected as separate records
      if (encoded === '') {
        // Use a special marker that decodes back to empty object
        lines.push("__trim_empty__:E'object");
      } else {
        lines.push(encoded);
      }
    }
    
    // Add trailing blank line for single-element arrays to distinguish from single objects
    if (needsArrayMarker) {
      lines.push('');
    }
    
    return lines.join('\n');
  }
  
  // Handle single record
  if (typeof obj !== 'object' || obj === null) {
    throw new TRIMEncodeError(`Expected object or array of objects, got ${typeof obj}`);
  }
  
  const lines: string[] = [];
  
  // Add dictionary line if requested
  if (useDictionary && abbrevMap) {
    const dictLine = generateDictionaryLine(abbrevMap);
    if (dictLine) {
      lines.push(dictLine);
    }
  }
  
  // Only use abbreviations if useDictionary is true AND abbrevMap is provided
  const activeAbbrevMap = (useDictionary && abbrevMap) ? abbrevMap : {};
  lines.push(encodeObject(obj, 0, activeAbbrevMap));
  
  return lines.join('\n');
}

/**
 * Encode a JavaScript object (or array of objects) into a TRIM format file.
 *
 * @param obj - JavaScript object or array of objects to encode
 * @param filepath - Path to write the TRIM file
 * @param useDictionary - Whether to use dictionary abbreviations
 * @param abbrevMap - Optional mapping of full field names to abbreviations
 * @throws {TRIMEncodeError} If encoding fails
 */
export async function encodeFile(
  obj: Record<string, any> | Record<string, any>[],
  filepath: string,
  useDictionary: boolean = false,
  abbrevMap?: Record<string, string>
): Promise<void> {
  try {
    const trimStr = encode(obj, useDictionary, abbrevMap);
    const fs = await import('fs/promises');
    const path = await import('path');
    
    // Create parent directories if they don't exist
    const dir = path.dirname(filepath);
    await fs.mkdir(dir, { recursive: true });
    
    await fs.writeFile(filepath, trimStr, 'utf-8');
  } catch (error) {
    throw new TRIMEncodeError(`Error writing file ${filepath}: ${error}`);
  }
}