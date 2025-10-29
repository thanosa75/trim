"""
Test basic data type encoding and decoding.

Tests all supported TRIM data types:
- Strings
- Integers
- Floats
- Booleans
- Null values
- Empty values
"""

import pytest
import trim_format as trim


class TestStrings:
    """Test string encoding and decoding."""
    
    def test_simple_string(self):
        """Test simple string value."""
        data = {"name": "John Smith"}
        encoded = trim.encode(data)
        assert encoded == "name:John Smith"
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_empty_string(self):
        """Test empty string value."""
        data = {"name": ""}
        encoded = trim.encode(data)
        assert encoded == "name:"
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_string_with_spaces(self):
        """Test string with multiple spaces."""
        data = {"text": "Hello   World"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_unicode_string(self):
        """Test Unicode characters."""
        data = {"name": "张伟", "emoji": "🚀"}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestNumbers:
    """Test number encoding and decoding."""
    
    def test_positive_integer(self):
        """Test positive integer."""
        data = {"age": 30}
        encoded = trim.encode(data)
        assert encoded == "age:30"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["age"], int)
    
    def test_negative_integer(self):
        """Test negative integer."""
        data = {"temp": -5}
        encoded = trim.encode(data)
        assert encoded == "temp:-5"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["temp"], int)
    
    def test_zero(self):
        """Test zero value."""
        data = {"count": 0}
        encoded = trim.encode(data)
        assert encoded == "count:0"
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_large_integer(self):
        """Test large integer (64-bit)."""
        data = {"bigint": 9223372036854775807}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_positive_float(self):
        """Test positive float."""
        data = {"price": 19.99}
        encoded = trim.encode(data)
        assert encoded == "price:19.99"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["price"], float)
    
    def test_negative_float(self):
        """Test negative float."""
        data = {"temp": -3.14}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_scientific_notation(self):
        """Test scientific notation."""
        data = {"value": 1.5e10}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestBooleans:
    """Test boolean encoding and decoding."""
    
    def test_true_value(self):
        """Test true boolean."""
        data = {"active": True}
        encoded = trim.encode(data)
        assert encoded == "active:true"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["active"] is True
    
    def test_false_value(self):
        """Test false boolean."""
        data = {"verified": False}
        encoded = trim.encode(data)
        assert encoded == "verified:false"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["verified"] is False
    
    def test_multiple_booleans(self):
        """Test multiple boolean values."""
        data = {"active": True, "verified": False, "premium": True}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestNull:
    """Test null value encoding and decoding."""
    
    def test_null_value(self):
        """Test null value."""
        data = {"middleName": None}
        encoded = trim.encode(data)
        assert encoded == "middleName:null"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert decoded["middleName"] is None
    
    def test_multiple_nulls(self):
        """Test multiple null values."""
        data = {"field1": None, "field2": None}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestMixedTypes:
    """Test mixed data types in single object."""
    
    def test_all_types(self):
        """Test object with all data types."""
        data = {
            "name": "John Smith",
            "age": 30,
            "price": 19.99,
            "active": True,
            "verified": False,
            "middleName": None,
            "empty": ""
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_type_preservation(self):
        """Test that types are inferred correctly (TRIM doesn't preserve string vs number distinction)."""
        # Note: TRIM uses type inference, so "123" becomes 123 (int)
        # This is by design for token efficiency
        data = {
            "text": "hello",  # Non-numeric string stays string
            "int": 123,
            "float": 123.0,
            "bool": True,
            "null": None
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        
        assert decoded["text"] == "hello"
        assert isinstance(decoded["text"], str)
        
        assert decoded["int"] == 123
        assert isinstance(decoded["int"], int)
        
        assert decoded["float"] == 123.0
        assert isinstance(decoded["float"], float)
        
        assert decoded["bool"] is True
        assert isinstance(decoded["bool"], bool)
        
        assert decoded["null"] is None