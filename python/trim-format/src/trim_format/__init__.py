"""
TRIM Format - Token-efficient Indented Notation for Data

A data serialization format optimized for token efficiency in Large Language Model (LLM) contexts.
Reduces token count by 50-70% compared to JSON while maintaining human readability.

Version: 0.8.0
Specification: TRIM Format Specification v0.8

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
    >>> # JSON conversion helpers
    >>> json_str = '{"name": "John", "age": 30}'
    >>> trim_str = trim.json_to_trim(json_str)
    >>> json_str = trim.trim_to_json(trim_str)
"""

from .decoder import decode, decode_file, decode_stream
from .encoder import encode, encode_file, encode_stream
from .json_helpers import json_to_trim, trim_to_json, json_file_to_trim_file, trim_file_to_json_file
from .exceptions import TRIMDecodeError, TRIMEncodeError, TRIMError

__version__ = "0.8.0"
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
    
    # Exceptions
    "TRIMError",
    "TRIMEncodeError",
    "TRIMDecodeError",
]