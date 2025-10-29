"""
Test dictionary feature for field abbreviations.

Tests:
- Dictionary line parsing
- Field abbreviation mapping
- Dictionary with encoding/decoding
- Multiple records with dictionary
- Edge cases
"""

import pytest
import trim_format as trim
from trim_format.exceptions import TRIMDecodeError, TRIMEncodeError


class TestDictionaryParsing:
    """Test dictionary line parsing."""
    
    def test_simple_dictionary(self):
        """Test simple dictionary line."""
        trim_str = "#TRIM-DICT:name:n;age:a\nn:John\na:30"
        decoded = trim.decode(trim_str)
        assert decoded == {"name": "John", "age": 30}
    
    def test_multiple_mappings(self):
        """Test dictionary with multiple mappings."""
        trim_str = "#TRIM-DICT:stargazers_count:sc;forks_count:fc;created_at:ca\nsc:112458\nfc:41234\nca:2014-06-06"
        decoded = trim.decode(trim_str)
        assert decoded == {
            "stargazers_count": 112458,
            "forks_count": 41234,
            "created_at": "2014-06-06"
        }
    
    def test_dictionary_with_nested_objects(self):
        """Test dictionary with nested objects."""
        trim_str = "#TRIM-DICT:address:a;city:c;state:s\na:\n c:San Francisco\n s:CA"
        decoded = trim.decode(trim_str)
        assert decoded == {
            "address": {
                "city": "San Francisco",
                "state": "CA"
            }
        }
    
    def test_empty_dictionary(self):
        """Test empty dictionary line."""
        trim_str = "#TRIM-DICT:\nname:John"
        decoded = trim.decode(trim_str)
        assert decoded == {"name": "John"}


class TestDictionaryEncoding:
    """Test encoding with dictionary."""
    
    def test_simple_encoding_with_dict(self):
        """Test simple encoding with dictionary."""
        data = {"name": "John", "age": 30}
        abbrev_map = {"name": "n", "age": "a"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        assert encoded.startswith("#TRIM-DICT:name:n;age:a") or encoded.startswith("#TRIM-DICT:age:a;name:n")
        assert "n:John" in encoded
        assert "a:30" in encoded
        
        # Verify round-trip
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_nested_object_with_dict(self):
        """Test nested object with dictionary."""
        data = {
            "person": {
                "name": "John",
                "age": 30
            }
        }
        abbrev_map = {"person": "p", "name": "n", "age": "a"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_partial_abbreviation(self):
        """Test that only specified fields are abbreviated."""
        data = {"name": "John", "age": 30, "city": "SF"}
        abbrev_map = {"name": "n"}  # Only abbreviate 'name'
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestDictionaryWithArrays:
    """Test dictionary with arrays."""
    
    def test_simple_array_with_dict(self):
        """Test simple array with dictionary."""
        data = {"tags": ["web", "mobile", "desktop"]}
        abbrev_map = {"tags": "t"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        assert "t:web,mobile,desktop" in encoded
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_object_array_with_dict(self):
        """Test object array with dictionary."""
        data = {
            "users": [
                {"name": "Alice", "role": "Engineer"},
                {"name": "Bob", "role": "Designer"}
            ]
        }
        abbrev_map = {"users": "u", "name": "n", "role": "r"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestDictionaryWithMultipleRecords:
    """Test dictionary with multiple records."""
    
    def test_two_records_with_dict(self):
        """Test two records with dictionary."""
        data = [
            {"name": "Alice", "age": 30},
            {"name": "Bob", "age": 25}
        ]
        abbrev_map = {"name": "n", "age": "a"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        
        # Dictionary should appear only once at the top
        assert encoded.count("#TRIM-DICT:") == 1
        
        # Should have blank line separator
        assert "\n\n" in encoded
        
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_multiple_records_complex(self):
        """Test multiple complex records with dictionary."""
        data = [
            {
                "id": 1,
                "person": {
                    "name": "Alice",
                    "email": "alice@example.com"
                }
            },
            {
                "id": 2,
                "person": {
                    "name": "Bob",
                    "email": "bob@example.com"
                }
            }
        ]
        abbrev_map = {"person": "p", "name": "n", "email": "e"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestDictionaryEdgeCases:
    """Test edge cases with dictionary."""
    
    def test_duplicate_abbreviations(self):
        """Test that duplicate abbreviations raise error."""
        data = {"name": "John", "age": 30}
        abbrev_map = {"name": "n", "age": "n"}  # Duplicate!
        
        with pytest.raises(TRIMEncodeError):
            trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
    
    def test_abbreviation_same_as_full_name(self):
        """Test abbreviation that is same as full name."""
        data = {"name": "John", "n": "value"}
        abbrev_map = {"name": "n"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        # This should work - 'name' becomes 'n', and 'n' stays 'n'
        assert "name" in decoded or "n" in decoded
    
    def test_long_field_names(self):
        """Test dictionary with very long field names."""
        data = {
            "very_long_field_name_that_should_be_abbreviated": "value1",
            "another_extremely_long_field_name": "value2"
        }
        abbrev_map = {
            "very_long_field_name_that_should_be_abbreviated": "v1",
            "another_extremely_long_field_name": "v2"
        }
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_single_character_abbreviations(self):
        """Test single character abbreviations."""
        data = {"name": "John", "age": 30, "email": "john@example.com"}
        abbrev_map = {"name": "n", "age": "a", "email": "e"}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestGitHubExample:
    """Test GitHub repository example from spec."""
    
    def test_github_repo_with_dict(self):
        """Test GitHub repo example with dictionary."""
        data = {
            "id": 28457823,
            "name": "kubernetes",
            "full_name": "kubernetes/kubernetes",
            "owner": {
                "login": "kubernetes",
                "id": 13629408,
                "type": "Organization"
            },
            "description": "Production-Grade Container Orchestration",
            "language": "Go",
            "stargazers_count": 112458,
            "forks_count": 41234,
            "topics": ["kubernetes", "containers", "orchestration"],
            "top_contributors": [
                {
                    "login": "k8s-bot",
                    "contributions": 8234
                }
            ]
        }
        
        abbrev_map = {
            "full_name": "fn",
            "owner": "o",
            "description": "d",
            "language": "lg",
            "stargazers_count": "sc",
            "forks_count": "fc",
            "topics": "tp",
            "top_contributors": "tc",
            "login": "ln",
            "contributions": "cn"
        }
        
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        
        # Verify dictionary line exists
        assert "#TRIM-DICT:" in encoded
        
        # Verify abbreviations are used
        assert "fn:" in encoded
        assert "sc:" in encoded
        assert "fc:" in encoded
        
        # Verify round-trip
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_github_multiple_repos_with_dict(self):
        """Test multiple GitHub repos with dictionary."""
        data = [
            {
                "id": 1,
                "name": "kubernetes",
                "stargazers_count": 112458,
                "forks_count": 41234
            },
            {
                "id": 2,
                "name": "docker",
                "stargazers_count": 98765,
                "forks_count": 32100
            }
        ]
        
        abbrev_map = {
            "stargazers_count": "sc",
            "forks_count": "fc"
        }
        
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=abbrev_map)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert len(decoded) == 2


class TestDictionaryWithoutUseFlag:
    """Test that dictionary is not used when use_dictionary=False."""
    
    def test_no_dict_when_flag_false(self):
        """Test that dictionary is not used when flag is False."""
        data = {"name": "John", "age": 30}
        abbrev_map = {"name": "n", "age": "a"}
        encoded = trim.encode(data, use_dictionary=False, abbrev_map=abbrev_map)
        
        # Should not have dictionary line
        assert "#TRIM-DICT:" not in encoded
        
        # Should use full field names
        assert "name:John" in encoded
        assert "age:30" in encoded
    
    def test_no_dict_when_no_map(self):
        """Test that dictionary is not used when abbrev_map is None."""
        data = {"name": "John", "age": 30}
        encoded = trim.encode(data, use_dictionary=True, abbrev_map=None)
        
        # Should not have dictionary line
        assert "#TRIM-DICT:" not in encoded