"""
Test escaping rules for special characters.

Tests all escape sequences as per TRIM specification:
- \\ → \ (backslash)
- \: → : (colon)
- \, → , (comma)
- \n → newline

Processing order is critical for correct escaping/unescaping.
"""

import pytest
import trim_format as trim


class TestColonEscaping:
    """Test colon escaping in values."""
    
    def test_url_with_protocol(self):
        """Test URL with protocol (https://)."""
        data = {"url": "https://example.com"}
        encoded = trim.encode(data)
        assert encoded == "url:https\\://example.com"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["url"] == "https://example.com"
    
    def test_time_value(self):
        """Test time value with colons."""
        data = {"time": "14:30:00"}
        encoded = trim.encode(data)
        assert encoded == "time:14\\:30\\:00"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["time"] == "14:30:00"
    
    def test_multiple_colons(self):
        """Test value with multiple colons."""
        data = {"path": "C:\\Users\\Documents"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_colon_at_start(self):
        """Test colon at start of value."""
        data = {"text": ":start"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_colon_at_end(self):
        """Test colon at end of value."""
        data = {"text": "end:"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestCommaEscaping:
    """Test comma escaping in values."""
    
    def test_comma_in_string(self):
        """Test comma in string value (not array)."""
        data = {"description": "Hello, world, how are you?"}
        encoded = trim.encode(data)
        assert encoded == "description:Hello\\, world\\, how are you?"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["description"], str)
    
    def test_address_with_comma(self):
        """Test address with comma."""
        data = {"address": "123 Main St, Apt 4B"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["address"], str)
    
    def test_array_with_commas_in_elements(self):
        """Test array where elements contain commas."""
        data = {"cities": ["San Francisco, CA", "New York, NY", "Austin, TX"]}
        encoded = trim.encode(data)
        assert "San Francisco\\, CA" in encoded
        decoded = trim.decode(encoded)
        assert decoded == data
        assert len(decoded["cities"]) == 3
        assert decoded["cities"][0] == "San Francisco, CA"
    
    def test_multiple_commas(self):
        """Test value with multiple commas."""
        data = {"text": "one, two, three, four"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["text"], str)


class TestNewlineEscaping:
    """Test newline escaping in values."""
    
    def test_single_newline(self):
        """Test single newline in value."""
        data = {"text": "Line 1\nLine 2"}
        encoded = trim.encode(data)
        assert encoded == "text:Line 1\\nLine 2"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["text"] == "Line 1\nLine 2"
    
    def test_multiple_newlines(self):
        """Test multiple newlines."""
        data = {"text": "Line 1\nLine 2\nLine 3"}
        encoded = trim.encode(data)
        assert encoded == "text:Line 1\\nLine 2\\nLine 3"
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_newline_at_start(self):
        """Test newline at start of value."""
        data = {"text": "\nStart"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_newline_at_end(self):
        """Test newline at end of value."""
        data = {"text": "End\n"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestBackslashEscaping:
    """Test backslash escaping in values."""
    
    def test_single_backslash(self):
        """Test single backslash."""
        data = {"path": "C:\\Users"}
        encoded = trim.encode(data)
        assert encoded == "path:C\\:\\\\Users"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["path"] == "C:\\Users"
    
    def test_double_backslash(self):
        """Test double backslash."""
        data = {"path": "C:\\\\Users"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_windows_path(self):
        """Test Windows file path."""
        data = {"path": "C:\\Users\\Documents\\file.txt"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["path"] == "C:\\Users\\Documents\\file.txt"
    
    def test_regex_pattern(self):
        """Test regex pattern with backslashes."""
        data = {"regex": "\\d+\\.\\d+"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["regex"] == "\\d+\\.\\d+"


class TestCombinedEscaping:
    """Test combinations of escape sequences."""
    
    def test_url_with_query_params(self):
        """Test URL with query parameters (colon and comma)."""
        data = {"url": "https://example.com?a=1,b=2"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_all_escapes(self):
        """Test value with all escape sequences."""
        data = {"text": "Path: C:\\Users\nURL: https://example.com\nList: a, b, c"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_backslash_before_colon(self):
        """Test backslash immediately before colon."""
        data = {"text": "test\\:value"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["text"] == "test\\:value"
    
    def test_backslash_before_comma(self):
        """Test backslash immediately before comma."""
        data = {"text": "test\\,value"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["text"] == "test\\,value"
    
    def test_backslash_before_newline(self):
        """Test backslash before newline escape."""
        data = {"text": "test\\\nvalue"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestEscapeProcessingOrder:
    """Test that escape processing order is correct."""
    
    def test_backslash_then_colon(self):
        """Test that \\ is processed before \:"""
        # Input: "test\\:value" should become "test\:value" (literal backslash-colon)
        trim_str = "key:test\\\\\\:value"
        decoded = trim.decode(trim_str)
        assert decoded["key"] == "test\\:value"
    
    def test_backslash_then_comma(self):
        """Test that \\ is processed before \,"""
        trim_str = "key:test\\\\\\,value"
        decoded = trim.decode(trim_str)
        assert decoded["key"] == "test\\,value"
    
    def test_backslash_then_newline(self):
        """Test that \\n means newline and \\\\n means literal \\n"""
        # \\n in TRIM file → newline character
        trim_str = "key:test\\nvalue"
        decoded = trim.decode(trim_str)
        assert decoded["key"] == "test\nvalue"  # Actual newline
        
        # \\\\n in TRIM file → literal \n (backslash + n)
        trim_str2 = "key:test\\\\nvalue"
        decoded2 = trim.decode(trim_str2)
        assert decoded2["key"] == "test\\nvalue"  # Literal backslash + n
    
    def test_complex_escape_sequence(self):
        """Test complex escape sequence."""
        # Multiple backslashes and other escapes
        data = {"path": "C:\\\\Users\\\\test\\nNew line"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestEdgeCases:
    """Test edge cases in escaping."""
    
    def test_only_backslash(self):
        """Test value that is only a backslash."""
        data = {"value": "\\"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_only_colon(self):
        """Test value that is only a colon."""
        data = {"value": ":"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_only_comma(self):
        """Test value that is only a comma."""
        data = {"value": ","}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_empty_after_escaping(self):
        """Test that empty values remain empty."""
        data = {"value": ""}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_many_backslashes(self):
        """Test many consecutive backslashes."""
        data = {"value": "\\\\\\\\"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["value"] == "\\\\\\\\"