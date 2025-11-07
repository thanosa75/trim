"""
TRIM Format - Token-efficient Indented Notation for Data

A data serialization format optimized for token efficiency in Large Language Model (LLM) contexts.
Reduces token count by 50-70% compared to JSON while maintaining human readability.

Version: 0.9.0
Specification: TRIM Format Specification v0.9

Features:
- Field name compression via dictionary mappings
- Word-level value compression for text-heavy documents
- Nested objects and arrays support
- Type inference for primitives

Basic Usage:
    >>> import trim_format as trim
    >>>
    >>> # Encode Python dict to TRIM
    >>> data = {"name": "John", "age": 30}
    >>> trim_str = trim.encode(data)
    >>>
    >>> # Decode TRIM to Python dict
    >>> decoded = trim.decode(trim_str)
    >>>
    >>> # Word-level compression for legal/technical documents
    >>> legal_doc = {"contract": "This agreement is entered into..."}
    >>> compressed = trim.encode(legal_doc, use_word_dict=True)
    >>>
    >>> # JSON conversion helpers
    >>> json_str = '{"name": "John", "age": 30}'
    >>> trim_str = trim.json_to_trim(json_str, use_word_dict=True)
    >>> json_str = trim.trim_to_json(trim_str)
"""

from .decoder import decode, decode_file, decode_stream
from .encoder import encode, encode_file, encode_stream
from .json_helpers import json_to_trim, trim_to_json, json_file_to_trim_file, trim_file_to_json_file
from .exceptions import TRIMDecodeError, TRIMEncodeError, TRIMError
from .word_dict import (
    analyze_word_frequency,
    generate_abbreviations,
    encode_text_with_word_dict,
    decode_text_with_word_dict,
    format_word_dict_line,
    parse_word_dict_line
)

__version__ = "0.9.0"
__all__ = [
    # Core functions
    "encode",
    "decode",
    
    # File operations
    "encode_file",
    "decode_file",
    
    # Stream operations
    "encode_stream",
    "decode_stream",
    
    # JSON helpers
    "json_to_trim",
    "trim_to_json",
    "json_file_to_trim_file",
    "trim_file_to_json_file",
    
    # Word dictionary functions
    "analyze_word_frequency",
    "generate_abbreviations",
    "encode_text_with_word_dict",
    "decode_text_with_word_dict",
    "format_word_dict_line",
    "parse_word_dict_line",
    
    # Exceptions
    "TRIMError",
    "TRIMEncodeError",
    "TRIMDecodeError",
]