"""
TRIM Format Exceptions

Custom exception classes for TRIM encoding and decoding errors.
"""


class TRIMError(Exception):
    """Base exception for all TRIM-related errors."""
    pass


class TRIMEncodeError(TRIMError):
    """Exception raised when encoding to TRIM format fails."""
    pass


class TRIMDecodeError(TRIMError):
    """Exception raised when decoding from TRIM format fails."""
    pass