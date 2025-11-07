"""
TRIM Format Encoder

Encodes Python dictionaries into TRIM format strings.
Supports dictionary mappings, nested objects, arrays, and all Python data types.
Includes word-level value compression for text optimization.
"""

from typing import Any, Dict, List, Optional, TextIO, Union
from .exceptions import TRIMEncodeError
from .word_dict import (
    analyze_word_frequency,
    generate_abbreviations,
    encode_text_with_word_dict,
    format_word_dict_line
)


def _escape_value(value: str) -> str:
    """
    Escape special characters in TRIM values.
    
    Escaping order (as per spec):
    1. \ → \\ (backslash first!)
    2. : → \: (colon)
    3. , → \, (comma)
    4. newline → \n
    
    Args:
        value: The raw string value
        
    Returns:
        The escaped string
    """
    value = str(value)
    value = value.replace('\\', '\\\\')  # Backslash first!
    value = value.replace(':', '\\:')
    value = value.replace(',', '\\,')
    value = value.replace('\n', '\\n')
    return value


def _generate_dictionary_line(
    abbrev_map: Dict[str, str],
    word_dict: Optional[Dict[str, str]] = None
) -> str:
    """
    Generate the #TRIM-DICT: line from abbreviation mapping and optional word dictionary.
    
    Format: #TRIM-DICT:field1:f1;field2:f2$word1:w1_;word2:w2_
    
    Args:
        abbrev_map: Dictionary mapping full field names to abbreviations
                   e.g., {"stargazers_count": "sc", "forks_count": "fc"}
        word_dict: Optional dictionary mapping words to abbreviations
                  e.g., {"agreement": "agmt", "the": "the_"}
        
    Returns:
        The dictionary line string
        
    Raises:
        TRIMEncodeError: If abbreviation map is invalid
    """
    if not abbrev_map and not word_dict:
        return ""
    
    parts = []
    
    # Field dictionary part
    if abbrev_map:
        # Validate abbreviations are unique
        abbrevs = list(abbrev_map.values())
        if len(abbrevs) != len(set(abbrevs)):
            raise TRIMEncodeError("Duplicate abbreviations in dictionary mapping")
        
        # Format: full_name:abbrev;another:ab
        mappings = [f"{full}:{abbrev}" for full, abbrev in abbrev_map.items()]
        parts.append(';'.join(mappings))
    
    # Word dictionary part (after $ separator)
    if word_dict:
        word_dict_str = format_word_dict_line(word_dict)
        if word_dict_str:
            # Always use $ separator for word dictionary
            if parts:
                # Field dict exists, append with $
                parts.append('$' + word_dict_str)
            else:
                # No field dict, word dict only - still need $ prefix
                parts.append('$' + word_dict_str)
    
    if not parts:
        return ""
    
    return f"#TRIM-DICT:{''.join(parts)}"


def encode(
    obj: Union[Dict[str, Any], List[Dict[str, Any]]],
    use_dictionary: bool = False,
    abbrev_map: Optional[Dict[str, str]] = None,
    use_word_dict: bool = False,
    min_word_occurrences: int = 3,
    max_words: int = 200
) -> str:
    """
    Encode a Python dict (or list of dicts) into TRIM format.
    
    Supports:
    - Optional dictionary mappings for token optimization
    - Optional word-level value compression
    - Nested objects (indentation-based)
    - Simple arrays (comma-separated)
    - Object arrays (numeric indices)
    - All Python data types (str, int, float, bool, None)
    - Proper escape sequence handling
    - Multiple records (separated by blank lines)
    
    Args:
        obj: Python dictionary or list of dictionaries to encode
        use_dictionary: Whether to use dictionary abbreviations for field names
        abbrev_map: Optional mapping of full field names to abbreviations
                   e.g., {"stargazers_count": "sc", "forks_count": "fc"}
        use_word_dict: Whether to use word-level value compression
        min_word_occurrences: Minimum occurrences for word compression (default: 3)
        max_words: Maximum number of words to compress (default: 200)
        
    Returns:
        TRIM format string
        
    Raises:
        TRIMEncodeError: If encoding fails
        
    Examples:
        >>> encode({"name": "John", "age": 30})
        'name:John\\nage:30'
        
        >>> encode({"name": "John"}, use_dictionary=True,
        ...        abbrev_map={"name": "n"})
        '#TRIM-DICT:name:n\\nn:John'
        
        >>> encode({"text": "the agreement is the contract"}, use_word_dict=True)
        '#TRIM-DICT:$the:the_;agreement:agmt;contract:cntr\\ntext:the_ agmt is the_ cntr'
    """
    if obj is None:
        raise TRIMEncodeError("Cannot encode None")
    
    # Generate word dictionary if requested
    word_dict: Optional[Dict[str, str]] = None
    if use_word_dict:
        word_freq = analyze_word_frequency(obj, min_word_occurrences)
        if word_freq:
            word_dict = generate_abbreviations(word_freq, max_words)
            # generate_abbreviations now includes cost/benefit analysis
            # Only use dict if it has entries
            if not word_dict:
                word_dict = None
    
    # Handle list of records
    if isinstance(obj, list):
        if not obj:
            return ""
        
        # Validate all items are dicts
        if not all(isinstance(item, dict) for item in obj):
            raise TRIMEncodeError("List must contain only dictionaries")
        
        lines = []
        
        # Add dictionary line if requested
        if (use_dictionary and abbrev_map) or (use_word_dict and word_dict):
            dict_line = _generate_dictionary_line(
                abbrev_map if use_dictionary else {},
                word_dict if use_word_dict else None
            )
            if dict_line:
                lines.append(dict_line)
        
        # Only use abbreviations if use_dictionary is True AND abbrev_map is provided
        active_abbrev_map = abbrev_map if (use_dictionary and abbrev_map) else {}
        active_word_dict = word_dict if (use_word_dict and word_dict) else {}
        
        for i, record in enumerate(obj):
            if i > 0:
                lines.append("")  # Blank line separator
            lines.append(_encode_object(record, 0, active_abbrev_map, active_word_dict))
        
        return '\n'.join(lines)
    
    # Handle single record
    if not isinstance(obj, dict):
        raise TRIMEncodeError(f"Expected dict or list of dicts, got {type(obj)}")
    
    lines = []
    
    # Add dictionary line if requested
    if (use_dictionary and abbrev_map) or (use_word_dict and word_dict):
        dict_line = _generate_dictionary_line(
            abbrev_map if use_dictionary else {},
            word_dict if use_word_dict else None
        )
        if dict_line:
            lines.append(dict_line)
    
    # Only use abbreviations if use_dictionary is True AND abbrev_map is provided
    active_abbrev_map = abbrev_map if (use_dictionary and abbrev_map) else {}
    active_word_dict = word_dict if (use_word_dict and word_dict) else {}
    lines.append(_encode_object(obj, 0, active_abbrev_map, active_word_dict))
    
    return '\n'.join(lines)


def _encode_object(
    obj: Dict[str, Any],
    indent: int,
    abbrev_map: Dict[str, str],
    word_dict: Optional[Dict[str, str]] = None
) -> str:
    """
    Encode a single object into TRIM format.
    
    Args:
        obj: Dictionary to encode
        indent: Current indentation level (number of spaces)
        abbrev_map: Mapping from full field names to abbreviations
        word_dict: Optional mapping from words to abbreviations for value compression
        
    Returns:
        TRIM format string for this object
    """
    lines = []
    prefix = ' ' * indent
    word_dict = word_dict or {}
    
    for key, value in obj.items():
        # Apply abbreviation if available
        display_key = abbrev_map.get(key, key)
        
        if value is None:
            lines.append(f"{prefix}{display_key}:null")
        
        elif isinstance(value, bool):
            # Must check bool before int (bool is subclass of int)
            lines.append(f"{prefix}{display_key}:{str(value).lower()}")
        
        elif isinstance(value, (int, float)):
            lines.append(f"{prefix}{display_key}:{value}")
        
        elif isinstance(value, str):
            # Apply word dictionary compression if available
            if word_dict:
                value = encode_text_with_word_dict(value, word_dict)
            escaped = _escape_value(value)
            lines.append(f"{prefix}{display_key}:{escaped}")
        
        elif isinstance(value, dict):
            # Nested object
            if value:  # Non-empty dict
                lines.append(f"{prefix}{display_key}:")
                lines.append(_encode_object(value, indent + 1, abbrev_map, word_dict))
            else:  # Empty dict - use E'object marker
                lines.append(f"{prefix}{display_key}:E'object")
        
        elif isinstance(value, list):
            if not value:
                # Empty array - use E'array marker
                lines.append(f"{prefix}{display_key}:E'array")
            elif isinstance(value[0], dict):
                # Object array - use numeric indices
                lines.append(f"{prefix}{display_key}:")
                for i, item in enumerate(value):
                    lines.append(f"{prefix} {i}:")
                    lines.append(_encode_object(item, indent + 2, abbrev_map, word_dict))
            else:
                # Simple array - comma-separated
                # Apply word dict to string elements, escape all
                processed_items = []
                for item in value:
                    if isinstance(item, str) and word_dict:
                        item = encode_text_with_word_dict(item, word_dict)
                    processed_items.append(_escape_value(str(item)))
                lines.append(f"{prefix}{display_key}:{','.join(processed_items)}")
        
        else:
            # Fallback for other types - convert to string
            value_str = str(value)
            if word_dict:
                value_str = encode_text_with_word_dict(value_str, word_dict)
            escaped = _escape_value(value_str)
            lines.append(f"{prefix}{display_key}:{escaped}")
    
    return '\n'.join(lines)


def encode_file(
    obj: Union[Dict[str, Any], List[Dict[str, Any]]],
    filepath: str,
    use_dictionary: bool = False,
    abbrev_map: Optional[Dict[str, str]] = None,
    use_word_dict: bool = False,
    min_word_occurrences: int = 3,
    max_words: int = 200
) -> None:
    """
    Encode a Python dict (or list of dicts) into a TRIM format file.
    
    Args:
        obj: Python dictionary or list of dictionaries to encode
        filepath: Path to write the TRIM file
        use_dictionary: Whether to use dictionary abbreviations for field names
        abbrev_map: Optional mapping of full field names to abbreviations
        use_word_dict: Whether to use word-level value compression
        min_word_occurrences: Minimum occurrences for word compression (default: 3)
        max_words: Maximum number of words to compress (default: 200)
        
    Raises:
        TRIMEncodeError: If encoding fails
        
    Examples:
        >>> encode_file({"name": "John", "age": 30}, "data.trim")
        >>> encode_file({"text": "the agreement..."}, "data.trim", use_word_dict=True)
    """
    try:
        trim_str = encode(obj, use_dictionary, abbrev_map, use_word_dict,
                         min_word_occurrences, max_words)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(trim_str)
    except Exception as e:
        raise TRIMEncodeError(f"Error writing file {filepath}: {e}")


def encode_stream(
    obj: Union[Dict[str, Any], List[Dict[str, Any]]],
    stream: TextIO,
    use_dictionary: bool = False,
    abbrev_map: Optional[Dict[str, str]] = None,
    use_word_dict: bool = False,
    min_word_occurrences: int = 3,
    max_words: int = 200
) -> None:
    """
    Encode a Python dict (or list of dicts) into a TRIM format stream.
    
    Args:
        obj: Python dictionary or list of dictionaries to encode
        stream: Text stream (file-like object) to write to
        use_dictionary: Whether to use dictionary abbreviations for field names
        abbrev_map: Optional mapping of full field names to abbreviations
        use_word_dict: Whether to use word-level value compression
        min_word_occurrences: Minimum occurrences for word compression (default: 3)
        max_words: Maximum number of words to compress (default: 200)
        
    Raises:
        TRIMEncodeError: If encoding fails
        
    Examples:
        >>> with open("data.trim", "w") as f:
        ...     encode_stream({"name": "John", "age": 30}, f)
    """
    try:
        trim_str = encode(obj, use_dictionary, abbrev_map, use_word_dict,
                         min_word_occurrences, max_words)
        stream.write(trim_str)
    except Exception as e:
        raise TRIMEncodeError(f"Error writing stream: {e}")