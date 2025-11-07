"""
TRIM Format JSON Conversion Helpers

Utilities for converting between JSON and TRIM formats.
Supports both string and file-based conversions.
"""

import json
from typing import Any, Dict, Optional, Union
from .encoder import encode
from .decoder import decode
from .exceptions import TRIMEncodeError, TRIMDecodeError


def json_to_trim(
    json_str: str,
    use_dictionary: bool = False,
    abbrev_map: Optional[Dict[str, str]] = None,
    use_word_dict: bool = False,
    min_word_occurrences: int = 3,
    max_words: int = 200
) -> str:
    """
    Convert a JSON string to TRIM format.
    
    Args:
        json_str: JSON format string
        use_dictionary: Whether to use dictionary abbreviations for field names
        abbrev_map: Optional mapping of full field names to abbreviations
        use_word_dict: Whether to use word-level value compression
        min_word_occurrences: Minimum occurrences for word compression (default: 3)
        max_words: Maximum number of words to compress (default: 200)
        
    Returns:
        TRIM format string
        
    Raises:
        TRIMEncodeError: If conversion fails
        json.JSONDecodeError: If JSON is invalid
        
    Examples:
        >>> json_to_trim('{"name": "John", "age": 30}')
        'name:John\\nage:30'
        
        >>> json_to_trim('{"text": "the agreement is binding"}', use_word_dict=True)
        '#TRIM-DICT:$the:the_;agreement:agmt\\ntext:the_ agmt is binding'
    """
    try:
        obj = json.loads(json_str)
        return encode(obj, use_dictionary, abbrev_map, use_word_dict,
                     min_word_occurrences, max_words)
    except json.JSONDecodeError as e:
        raise TRIMEncodeError(f"Invalid JSON: {e}")
    except Exception as e:
        raise TRIMEncodeError(f"Error converting JSON to TRIM: {e}")


def trim_to_json(
    trim_str: str,
    indent: Optional[int] = None,
    ensure_ascii: bool = False
) -> str:
    """
    Convert a TRIM format string to JSON.
    
    Args:
        trim_str: TRIM format string
        indent: Number of spaces for JSON indentation (None for compact)
        ensure_ascii: If True, escape non-ASCII characters
        
    Returns:
        JSON format string
        
    Raises:
        TRIMDecodeError: If TRIM format is invalid
        
    Examples:
        >>> trim_to_json('name:John\\nage:30')
        '{"name": "John", "age": 30}'
        
        >>> trim_to_json('name:John\\nage:30', indent=2)
        '{\\n  "name": "John",\\n  "age": 30\\n}'
    """
    try:
        obj = decode(trim_str)
        return json.dumps(obj, indent=indent, ensure_ascii=ensure_ascii)
    except Exception as e:
        raise TRIMDecodeError(f"Error converting TRIM to JSON: {e}")


def json_file_to_trim_file(
    json_filepath: str,
    trim_filepath: str,
    use_dictionary: bool = False,
    abbrev_map: Optional[Dict[str, str]] = None,
    use_word_dict: bool = False,
    min_word_occurrences: int = 3,
    max_words: int = 200
) -> None:
    """
    Convert a JSON file to TRIM format file.
    
    Args:
        json_filepath: Path to input JSON file
        trim_filepath: Path to output TRIM file
        use_dictionary: Whether to use dictionary abbreviations for field names
        abbrev_map: Optional mapping of full field names to abbreviations
        use_word_dict: Whether to use word-level value compression
        min_word_occurrences: Minimum occurrences for word compression (default: 3)
        max_words: Maximum number of words to compress (default: 200)
        
    Raises:
        TRIMEncodeError: If conversion fails
        FileNotFoundError: If JSON file doesn't exist
        
    Examples:
        >>> json_file_to_trim_file('data.json', 'data.trim')
        >>> json_file_to_trim_file('legal.json', 'legal.trim', use_word_dict=True)
    """
    try:
        with open(json_filepath, 'r', encoding='utf-8') as f:
            json_str = f.read()
        
        trim_str = json_to_trim(json_str, use_dictionary, abbrev_map,
                               use_word_dict, min_word_occurrences, max_words)
        
        with open(trim_filepath, 'w', encoding='utf-8') as f:
            f.write(trim_str)
    except FileNotFoundError:
        raise
    except Exception as e:
        raise TRIMEncodeError(f"Error converting JSON file to TRIM: {e}")


def trim_file_to_json_file(
    trim_filepath: str,
    json_filepath: str,
    indent: Optional[int] = 2,
    ensure_ascii: bool = False
) -> None:
    """
    Convert a TRIM format file to JSON file.
    
    Args:
        trim_filepath: Path to input TRIM file
        json_filepath: Path to output JSON file
        indent: Number of spaces for JSON indentation (None for compact)
        ensure_ascii: If True, escape non-ASCII characters
        
    Raises:
        TRIMDecodeError: If TRIM format is invalid
        FileNotFoundError: If TRIM file doesn't exist
        
    Examples:
        >>> trim_file_to_json_file('data.trim', 'data.json')
    """
    try:
        with open(trim_filepath, 'r', encoding='utf-8') as f:
            trim_str = f.read()
        
        json_str = trim_to_json(trim_str, indent, ensure_ascii)
        
        with open(json_filepath, 'w', encoding='utf-8') as f:
            f.write(json_str)
    except FileNotFoundError:
        raise
    except Exception as e:
        raise TRIMDecodeError(f"Error converting TRIM file to JSON: {e}")