/**
 * TRIM Format Decoder
 * 
 * Decodes TRIM format strings into JavaScript objects.
 * Supports dictionary mappings, nested objects, arrays, and all TRIM data types.
 */

import { TRIMDecodeError } from './exceptions';

/**
 * Unescape special characters in TRIM values.
 * 
 * Processing order (as per spec):
 * 1. \\\\ → \\ (backslash)
 * 2. \\: → : (colon)
 * 3. \\, → , (comma)
 * 4. \\n → newline
 * 
 * Important: \\n in TRIM file means newline, \\\\n means literal \\n
 */
function unescapeValue(value: string): string {
  // Use temporary placeholders to avoid double-processing
  let unescaped = value.replace(/\\\\/g, '\x00');  // Temp placeholder for backslash
  unescaped = unescaped.replace(/\\:/g, ':');
  unescaped = unescaped.replace(/\\,/g, '\x01');   // Temp placeholder for comma
  unescaped = unescaped.replace(/\\n/g, '\n');
  unescaped = unescaped.replace(/\x00/g, '\\');    // Restore backslash
  unescaped = unescaped.replace(/\x01/g, ',');     // Restore comma
  return unescaped;
}

/**
 * Parse a TRIM value and infer its type.
 * 
 * Type inference rules:
 * - 'true' → true
 * - 'false' → false
 * - 'null' → null
 * - "E'string" → "" (empty string)
 * - "E'object" → {} (empty object)
 * - "E'array" → [] (empty array)
 * - digits only → number
 * - digits with decimal → number
 * - contains unescaped comma (and not http://) → array
 * - otherwise → string
 */
function parseValue(value: string): any {
  if (!value) {
    return '';
  }
  
  // Check for empty type markers
  if (value === "E'string") {
    return '';
  }
  if (value === "E'object") {
    return {};
  }
  if (value === "E'array") {
    return [];
  }
  
  // Check for boolean and null
  if (value === 'true') {
    return true;
  }
  if (value === 'false') {
    return false;
  }
  if (value === 'null') {
    return null;
  }
  
  // Check if this is an array (has unescaped commas)
  // Replace escaped commas temporarily to check for real commas
  const tempValue = value.replace(/\\,/g, '\x01');
  
  // Special case: URLs with http:// or https:// are not arrays
  if (tempValue.includes(',') && !value.startsWith('http://') && !value.startsWith('https://')) {
    // This is an array - split on unescaped commas and unescape each element
    const parts = tempValue.split(',');
    const arrayElements: any[] = [];
    
    for (const part of parts) {
      const unescaped = unescapeValue(part.replace(/\x01/g, ',').trim());
      
      // Try to infer type for each element
      if (unescaped === 'true') {
        arrayElements.push(true);
      } else if (unescaped === 'false') {
        arrayElements.push(false);
      } else if (unescaped === 'null') {
        arrayElements.push(null);
      } else {
        // Try to parse as number
        const num = Number(unescaped);
        if (!isNaN(num) && unescaped.trim() !== '') {
          arrayElements.push(num);
        } else {
          arrayElements.push(unescaped);
        }
      }
    }
    return arrayElements;
  }
  
  // Try to parse as number
  const num = Number(value);
  if (!isNaN(num) && value.trim() !== '') {
    return num;
  }
  
  // It's a string - unescape and restore commas
  return unescapeValue(value.replace(/\x01/g, ','));
}

/**
 * Parse the #TRIM-DICT: line into a mapping dictionary.
 * 
 * Format: #TRIM-DICT:full_name:abbrev;another:ab
 */
function parseDictionaryLine(line: string): Record<string, string> {
  if (!line.startsWith('#TRIM-DICT:')) {
    throw new TRIMDecodeError(`Invalid dictionary line: ${line}`);
  }
  
  const dictContent = line.substring(11);  // Remove '#TRIM-DICT:' prefix
  const fieldMap: Record<string, string> = {};
  
  if (!dictContent.trim()) {
    return fieldMap;
  }
  
  for (const mapping of dictContent.split(';')) {
    const trimmedMapping = mapping.trim();
    if (!trimmedMapping) {
      continue;
    }
    
    if (!trimmedMapping.includes(':')) {
      throw new TRIMDecodeError(`Invalid dictionary mapping (missing colon): ${trimmedMapping}`);
    }
    
    const colonIndex = trimmedMapping.indexOf(':');
    const fullName = trimmedMapping.substring(0, colonIndex).trim();
    const abbrev = trimmedMapping.substring(colonIndex + 1).trim();
    
    if (!fullName || !abbrev) {
      throw new TRIMDecodeError(`Empty field name or abbreviation in: ${trimmedMapping}`);
    }
    
    if (abbrev in fieldMap) {
      throw new TRIMDecodeError(`Duplicate abbreviation: ${abbrev}`);
    }
    
    fieldMap[abbrev] = fullName;
  }
  
  return fieldMap;
}

/**
 * Parse a single TRIM record into a JavaScript object.
 */
function parseRecord(lines: string[], fieldMap: Record<string, string>): Record<string, any> {
  const root: Record<string, any> = {};
  const stack: Array<[any, number]> = [[root, -1]];  // [current_object, indent_level]
  
  for (let lineNum = 0; lineNum < lines.length; lineNum++) {
    const line = lines[lineNum];
    if (!line || !line.trim()) {
      continue;
    }
    
    // Calculate indent level (number of leading spaces)
    const indent = line.length - line.trimStart().length;
    const trimmedLine = line.trim();
    
    if (!trimmedLine.includes(':')) {
      throw new TRIMDecodeError(`Line ${lineNum + 1}: Missing colon in key-value pair: ${trimmedLine}`);
    }
    
    // Split on first colon only
    const colonIdx = trimmedLine.indexOf(':');
    let key = trimmedLine.substring(0, colonIdx).trim();
    const value = trimmedLine.substring(colonIdx + 1);
    
    if (!key) {
      throw new TRIMDecodeError(`Line ${lineNum + 1}: Empty key in: ${trimmedLine}`);
    }
    
    // Apply dictionary mapping
    key = fieldMap[key] || key;
    
    // Pop stack to correct indentation level
    while (stack.length > 0 && stack[stack.length - 1]![1] >= indent) {
      stack.pop();
    }
    
    if (stack.length === 0) {
      throw new TRIMDecodeError(`Line ${lineNum + 1}: Invalid indentation`);
    }
    
    const current = stack[stack.length - 1]![0];
    
    // Check if this is a numeric index (for object arrays)
    const isArrayIndex = /^\d+$/.test(key);
    
    if (!value) {
      // Empty value - need to determine if it's a nested object or empty value
      // Look ahead to see if next line is indented more
      let isNested = false;
      for (let i = lineNum + 1; i < lines.length; i++) {
        const nextLine = lines[i];
        if (nextLine && nextLine.trim()) {
          const nextIndent = nextLine.length - nextLine.trimStart().length;
          if (nextIndent > indent) {
            isNested = true;
          }
          break;
        }
      }
      
      if (isNested) {
        // This is a nested object or array element
        const newDict: Record<string, any> = {};
        
        if (isArrayIndex) {
          // This is an array element - store temporarily as object with numeric keys
          current[parseInt(key)] = newDict;
        } else {
          current[key] = newDict;
        }
        
        stack.push([newDict, indent]);
      } else {
        // This is an empty string
        current[key] = '';
      }
    } else {
      // Has a value
      const parsedValue = parseValue(value);
      
      if (isArrayIndex) {
        // This is an array element - store temporarily with numeric key
        current[parseInt(key)] = parsedValue;
      } else {
        current[key] = parsedValue;
      }
    }
  }
  
  // Post-process: Convert objects with sequential numeric keys to arrays
  convertNumericObjectsToArrays(root);
  
  return root;
}

/**
 * Recursively convert objects with sequential numeric keys (0, 1, 2, ...) to arrays.
 */
function convertNumericObjectsToArrays(obj: any): void {
  if (typeof obj !== 'object' || obj === null) {
    return;
  }
  
  if (Array.isArray(obj)) {
    // Already an array, just recurse into elements
    for (const item of obj) {
      convertNumericObjectsToArrays(item);
    }
    return;
  }
  
  // Check each property
  for (const [key, value] of Object.entries(obj)) {
    if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
      // Check if this object has sequential numeric keys starting from 0
      const keys = Object.keys(value);
      const allNumeric = keys.every(k => /^\d+$/.test(k));
      
      if (allNumeric && keys.length > 0) {
        // Check if keys are sequential starting from 0
        const numericKeys = keys.map(k => parseInt(k)).sort((a, b) => a - b);
        const isSequential = numericKeys.every((num, idx) => num === idx);
        
        if (isSequential) {
          // Convert to array
          const arr: any[] = [];
          for (let i = 0; i < numericKeys.length; i++) {
            arr.push((value as any)[i]);
          }
          obj[key] = arr;
          
          // Recurse into array elements
          for (const item of arr) {
            convertNumericObjectsToArrays(item);
          }
        } else {
          // Not sequential, just recurse
          convertNumericObjectsToArrays(value);
        }
      } else {
        // Not all numeric keys, just recurse
        convertNumericObjectsToArrays(value);
      }
    }
  }
}

/**
 * Decode a TRIM format string into JavaScript object(s).
 * 
 * Supports:
 * - Optional dictionary mappings (#TRIM-DICT:)
 * - Nested objects (indentation-based)
 * - Simple arrays (comma-separated)
 * - Object arrays (numeric indices)
 * - All TRIM data types (string, number, boolean, null)
 * - Proper escape sequence handling
 * - Multiple records (separated by blank lines)
 * 
 * @param text - TRIM format string
 * @returns Single object if one record, array of objects if multiple records
 * @throws {TRIMDecodeError} If the TRIM format is invalid
 * 
 * @example
 * ```typescript
 * decode("name:John\nage:30")
 * // Returns: { name: 'John', age: 30 }
 * 
 * decode("#TRIM-DICT:name:n\nn:John\nage:30")
 * // Returns: { name: 'John', age: 30 }
 * ```
 */
export function decode(text: string): Record<string, any> | Record<string, any>[] {
  if (!text || !text.trim()) {
    return {};
  }
  
  const lines = text.split('\n');
  
  // Parse dictionary if present
  let fieldMap: Record<string, string> = {};
  let startLine = 0;
  
  if (lines.length > 0 && lines[0] && lines[0].startsWith('#TRIM-DICT:')) {
    fieldMap = parseDictionaryLine(lines[0]);
    startLine = 1;
  }
  
  // Parse records (separated by blank lines)
  const records: string[][] = [];
  let currentRecordLines: string[] = [];
  
  for (let i = startLine; i < lines.length; i++) {
    const line = lines[i];
    if (!line || !line.trim()) {
      // Blank line - end of record
      if (currentRecordLines.length > 0) {
        records.push(currentRecordLines);
        currentRecordLines = [];
      }
    } else {
      currentRecordLines.push(line);
    }
  }
  
  // Don't forget the last record
  if (currentRecordLines.length > 0) {
    records.push(currentRecordLines);
  }
  
  if (records.length === 0) {
    return {};
  }
  
  // Parse each record
  const parsedRecords: Record<string, any>[] = [];
  for (const recordLines of records) {
    const parsedRecord = parseRecord(recordLines, fieldMap);
    
    // Remove the special empty object marker if present
    if (Object.keys(parsedRecord).length === 1 && '__trim_empty__' in parsedRecord) {
      parsedRecords.push({});
    } else {
      parsedRecords.push(parsedRecord);
    }
  }
  
  // Return single object or array of objects
  // Special case: if input ends with newline after content, it indicates a single-element array
  const trimmedText = text.trim();
  const endsWithNewline = text.length > trimmedText.length && text.endsWith('\n');
  
  if (parsedRecords.length === 1 && !endsWithNewline) {
    return parsedRecords[0]!;
  }
  return parsedRecords;
}

/**
 * Decode a TRIM format file into JavaScript object(s).
 * 
 * @param filepath - Path to the TRIM file
 * @returns Single object if one record, array of objects if multiple records
 * @throws {TRIMDecodeError} If the TRIM format is invalid
 */
export async function decodeFile(filepath: string): Promise<Record<string, any> | Record<string, any>[]> {
  try {
    const fs = await import('fs/promises');
    const text = await fs.readFile(filepath, 'utf-8');
    return decode(text);
  } catch (error: any) {
    if (error.code === 'ENOENT') {
      throw error;  // Re-throw file not found
    }
    throw new TRIMDecodeError(`Error reading file ${filepath}: ${error}`);
  }
}