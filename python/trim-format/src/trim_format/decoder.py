"""
TRIM Format Decoder

Decodes TRIM format strings into Python dictionaries.
Supports dictionary mappings, nested objects, arrays, and all TRIM data types.
"""

from typing import Any, Dict, List, Optional, TextIO, Union
from .exceptions import TRIMDecodeError


def _unescape_value(value: str) -> str:
    """
    Unescape special characters in TRIM values.
    
    Processing order (as per spec):
    1. \\\\ → \\ (backslash)
    2. \\: → : (colon)
    3. \\, → , (comma)
    4. \\n → newline
    
    Important: \\n in TRIM file means newline, \\\\n means literal \\n
    
    Args:
        value: The escaped string value
        
    Returns:
        The unescaped string
    """
    # Use temporary placeholders to avoid double-processing
    value = value.replace('\\\\', '\x00')  # Temp placeholder for backslash
    value = value.replace('\\:', ':')
    value = value.replace('\\,', '\x01')   # Temp placeholder for comma
    value = value.replace('\\n', '\n')
    value = value.replace('\x00', '\\')    # Restore backslash
    value = value.replace('\x01', ',')     # Restore comma
    return value


def _parse_value(value: str) -> Any:
    """
    Parse a TRIM value and infer its type.
    
    Type inference rules:
    - 'true' → True
    - 'false' → False
    - 'null' → None
    - "E'string" → "" (empty string)
    - "E'object" → {} (empty object)
    - "E'array" → [] (empty array)
    - digits only → int
    - digits with decimal → float
    - contains unescaped comma (and not http://) → array
    - otherwise → string
    
    Args:
        value: The raw value string
        
    Returns:
        The parsed value with appropriate Python type
    """
    if not value:
        return ""
    
    # Check for empty type markers
    if value == "E'string":
        return ""
    if value == "E'object":
        return {}
    if value == "E'array":
        return []
    
    # Check for boolean and null
    if value == 'true':
        return True
    if value == 'false':
        return False
    if value == 'null':
        return None
    
    # Check if this is an array (has unescaped commas)
    # Replace escaped commas temporarily to check for real commas
    temp_value = value.replace('\\,', '\x01')
    
    # Special case: URLs with http:// or https:// are not arrays
    if ',' in temp_value and not value.startswith('http://') and not value.startswith('https://'):
        # This is an array - split on unescaped commas and unescape each element
        parts = temp_value.split(',')
        array_elements = []
        for part in parts:
            unescaped = _unescape_value(part.replace('\x01', ',').strip())
            # Try to infer type for each element
            if unescaped == 'true':
                array_elements.append(True)
            elif unescaped == 'false':
                array_elements.append(False)
            elif unescaped == 'null':
                array_elements.append(None)
            else:
                try:
                    if '.' in unescaped or 'e' in unescaped.lower():
                        array_elements.append(float(unescaped))
                    else:
                        array_elements.append(int(unescaped))
                except ValueError:
                    array_elements.append(unescaped)
        return array_elements
    
    # Try to parse as number
    try:
        if '.' in value or 'e' in value.lower():
            return float(value)
        else:
            return int(value)
    except ValueError:
        pass
    
    # It's a string - unescape and restore commas
    return _unescape_value(value.replace('\x01', ','))


def _parse_dictionary_line(line: str) -> Dict[str, str]:
    """
    Parse the #TRIM-DICT: line into a mapping dictionary.
    
    Format: #TRIM-DICT:full_name:abbrev;another:ab
    
    Args:
        line: The dictionary line (must start with #TRIM-DICT:)
        
    Returns:
        Dictionary mapping abbreviations to full field names
        
    Raises:
        TRIMDecodeError: If dictionary line format is invalid
    """
    if not line.startswith('#TRIM-DICT:'):
        raise TRIMDecodeError(f"Invalid dictionary line: {line}")
    
    dict_content = line[11:]  # Remove '#TRIM-DICT:' prefix
    field_map = {}
    
    if not dict_content.strip():
        return field_map
    
    for mapping in dict_content.split(';'):
        mapping = mapping.strip()
        if not mapping:
            continue
            
        if ':' not in mapping:
            raise TRIMDecodeError(f"Invalid dictionary mapping (missing colon): {mapping}")
        
        parts = mapping.split(':', 1)
        if len(parts) != 2:
            raise TRIMDecodeError(f"Invalid dictionary mapping: {mapping}")
        
        full_name, abbrev = parts
        full_name = full_name.strip()
        abbrev = abbrev.strip()
        
        if not full_name or not abbrev:
            raise TRIMDecodeError(f"Empty field name or abbreviation in: {mapping}")
        
        if abbrev in field_map:
            raise TRIMDecodeError(f"Duplicate abbreviation: {abbrev}")
        
        field_map[abbrev] = full_name
    
    return field_map


def decode(text: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Decode a TRIM format string into Python dict(s).
    
    Supports:
    - Optional dictionary mappings (#TRIM-DICT:)
    - Nested objects (indentation-based)
    - Simple arrays (comma-separated)
    - Object arrays (numeric indices)
    - All TRIM data types (string, int, float, bool, null)
    - Proper escape sequence handling
    - Multiple records (separated by blank lines)
    
    Args:
        text: TRIM format string
        
    Returns:
        Single dict if one record, list of dicts if multiple records
        
    Raises:
        TRIMDecodeError: If the TRIM format is invalid
        
    Examples:
        >>> decode("name:John\\nage:30")
        {'name': 'John', 'age': 30}
        
        >>> decode("#TRIM-DICT:name:n\\nn:John\\nage:30")
        {'name': 'John', 'age': 30}
    """
    if not text or not text.strip():
        return {}
    
    lines = text.split('\n')
    
    # Parse dictionary if present
    field_map = {}
    start_line = 0
    
    if lines and lines[0].startswith('#TRIM-DICT:'):
        field_map = _parse_dictionary_line(lines[0])
        start_line = 1
    
    # Parse records (separated by blank lines)
    records = []
    current_record_lines = []
    
    for line in lines[start_line:]:
        if not line.strip():
            # Blank line - end of record
            if current_record_lines:
                records.append(current_record_lines)
                current_record_lines = []
        else:
            current_record_lines.append(line)
    
    # Don't forget the last record
    if current_record_lines:
        records.append(current_record_lines)
    
    if not records:
        return {}
    
    # Parse each record
    parsed_records = []
    for record_lines in records:
        parsed_record = _parse_record(record_lines, field_map)
        parsed_records.append(parsed_record)
    
    # Return single dict or list of dicts
    if len(parsed_records) == 1:
        return parsed_records[0]
    return parsed_records


def _parse_record(lines: List[str], field_map: Dict[str, str]) -> Dict[str, Any]:
    """
    Parse a single TRIM record into a Python dict.
    
    Args:
        lines: Lines belonging to this record
        field_map: Dictionary mapping abbreviations to full names
        
    Returns:
        Parsed dictionary
        
    Raises:
        TRIMDecodeError: If record format is invalid
    """
    root = {}
    stack = [(root, -1)]  # (current_dict, indent_level)
    
    for line_num, line in enumerate(lines, 1):
        if not line.strip():
            continue
        
        # Calculate indent level (number of leading spaces)
        indent = len(line) - len(line.lstrip(' '))
        line = line.strip()
        
        if ':' not in line:
            raise TRIMDecodeError(f"Line {line_num}: Missing colon in key-value pair: {line}")
        
        # Split on first colon only
        colon_idx = line.index(':')
        key = line[:colon_idx].strip()
        value = line[colon_idx + 1:]
        
        if not key:
            raise TRIMDecodeError(f"Line {line_num}: Empty key in: {line}")
        
        # Apply dictionary mapping
        key = field_map.get(key, key)
        
        # Pop stack to correct indentation level
        while stack and stack[-1][1] >= indent:
            stack.pop()
        
        if not stack:
            raise TRIMDecodeError(f"Line {line_num}: Invalid indentation")
        
        current = stack[-1][0]
        
        # Check if this is a numeric index (for object arrays)
        is_array_index = key.isdigit()
        
        if not value:
            # Empty value - need to determine if it's a nested object or empty value
            # Look ahead to see if next line is indented more
            is_nested = False
            if line_num < len(lines):
                # Check if there's a next line and if it's indented more
                for next_line in lines[line_num:]:
                    if next_line.strip():
                        next_indent = len(next_line) - len(next_line.lstrip(' '))
                        if next_indent > indent:
                            is_nested = True
                        break
            
            if is_nested:
                # This is a nested object
                new_dict = {}
            else:
                # This is an empty string
                current[key] = ""
                continue
            
            if is_array_index:
                # Convert parent to list if needed
                parent_key = None
                if len(stack) >= 2:
                    # Find the key in parent that points to current dict
                    parent_dict = stack[-2][0]
                    for k, v in parent_dict.items():
                        if v is current:
                            parent_key = k
                            break
                    
                    if parent_key and not isinstance(current, list):
                        # Convert to list
                        parent_dict[parent_key] = []
                        current = parent_dict[parent_key]
                        stack[-1] = (current, stack[-1][1])
                
                if isinstance(current, list):
                    current.append(new_dict)
                else:
                    current[int(key)] = new_dict
            else:
                current[key] = new_dict
            
            stack.append((new_dict, indent))
        else:
            # Has a value
            parsed_value = _parse_value(value)
            
            if is_array_index:
                # This is an array element
                if not isinstance(current, list):
                    # This shouldn't happen in well-formed TRIM
                    current[int(key)] = parsed_value
                else:
                    current.append(parsed_value)
            else:
                current[key] = parsed_value
    
    return root


def decode_file(filepath: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Decode a TRIM format file into Python dict(s).
    
    Args:
        filepath: Path to the TRIM file
        
    Returns:
        Single dict if one record, list of dicts if multiple records
        
    Raises:
        TRIMDecodeError: If the TRIM format is invalid
        FileNotFoundError: If file doesn't exist
        
    Examples:
        >>> decode_file("data.trim")
        {'name': 'John', 'age': 30}
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return decode(f.read())
    except FileNotFoundError:
        raise
    except Exception as e:
        raise TRIMDecodeError(f"Error reading file {filepath}: {e}")


def decode_stream(stream: TextIO) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Decode a TRIM format from a text stream.
    
    Args:
        stream: Text stream (file-like object)
        
    Returns:
        Single dict if one record, list of dicts if multiple records
        
    Raises:
        TRIMDecodeError: If the TRIM format is invalid
        
    Examples:
        >>> with open("data.trim") as f:
        ...     data = decode_stream(f)
    """
    try:
        return decode(stream.read())
    except Exception as e:
        raise TRIMDecodeError(f"Error reading stream: {e}")