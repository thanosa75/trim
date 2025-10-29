"""
Test nested objects and arrays.

Tests:
- Nested objects (indentation-based)
- Simple arrays (comma-separated)
- Object arrays (numeric indices)
- Mixed nesting
- Empty structures
"""

import pytest
import trim_format as trim


class TestNestedObjects:
    """Test nested object encoding and decoding."""
    
    def test_single_level_nesting(self):
        """Test single level nested object."""
        data = {
            "person": {
                "name": "John",
                "age": 30
            }
        }
        encoded = trim.encode(data)
        expected = "person:\n name:John\n age:30"
        assert encoded == expected
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_two_level_nesting(self):
        """Test two level nested object."""
        data = {
            "company": {
                "department": {
                    "name": "Engineering",
                    "code": "ENG-01"
                }
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_three_level_nesting(self):
        """Test three level nested object."""
        data = {
            "root": {
                "level1": {
                    "level2": {
                        "value": "deep"
                    }
                }
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_multiple_nested_objects(self):
        """Test multiple nested objects at same level."""
        data = {
            "address": {
                "street": "123 Main St",
                "city": "San Francisco"
            },
            "contacts": {
                "email": "john@example.com",
                "phone": "+1-555-0123"
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_empty_nested_object(self):
        """Test empty nested object."""
        data = {"metadata": {}}
        encoded = trim.encode(data)
        assert encoded == "metadata:E'object"
        decoded = trim.decode(encoded)
        assert decoded == data


class TestSimpleArrays:
    """Test simple (comma-separated) arrays."""
    
    def test_string_array(self):
        """Test array of strings."""
        data = {"tags": ["web", "mobile", "desktop"]}
        encoded = trim.encode(data)
        assert encoded == "tags:web,mobile,desktop"
        decoded = trim.decode(encoded)
        assert decoded == data
        assert isinstance(decoded["tags"], list)
        assert len(decoded["tags"]) == 3
    
    def test_number_array(self):
        """Test array of numbers."""
        data = {"scores": [85, 90, 95]}
        encoded = trim.encode(data)
        assert encoded == "scores:85,90,95"
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_single_element_array(self):
        """Test array with single element."""
        # Note: Single element arrays without commas are decoded as strings in TRIM
        # This is a trade-off for token efficiency
        data = {"tags": ["only"]}
        encoded = trim.encode(data)
        assert encoded == "tags:only"
        decoded = trim.decode(encoded)
        # Single element becomes a string (no comma to indicate array)
        assert decoded == {"tags": "only"}
        assert isinstance(decoded["tags"], str)
    
    def test_empty_array(self):
        """Test empty array."""
        # Empty arrays use E'array marker
        data = {"tags": []}
        encoded = trim.encode(data)
        assert encoded == "tags:E'array"
        decoded = trim.decode(encoded)
        # Empty array is preserved
        assert decoded == {"tags": []}
        assert isinstance(decoded["tags"], list)
    
    def test_array_with_spaces(self):
        """Test array elements with spaces."""
        data = {"items": ["item one", "item two", "item three"]}
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestObjectArrays:
    """Test object arrays (numeric indices)."""
    
    def test_simple_object_array(self):
        """Test array of simple objects."""
        data = {
            "employees": [
                {"name": "Alice", "role": "Engineer"},
                {"name": "Bob", "role": "Designer"}
            ]
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert len(decoded["employees"]) == 2
        assert decoded["employees"][0]["name"] == "Alice"
    
    def test_nested_object_array(self):
        """Test array of nested objects."""
        data = {
            "users": [
                {
                    "name": "Alice",
                    "address": {
                        "city": "SF",
                        "state": "CA"
                    }
                },
                {
                    "name": "Bob",
                    "address": {
                        "city": "NY",
                        "state": "NY"
                    }
                }
            ]
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_single_object_array(self):
        """Test array with single object."""
        data = {
            "items": [
                {"name": "Item A", "price": 10}
            ]
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestMixedStructures:
    """Test mixed nested structures."""
    
    def test_object_with_nested_and_array(self):
        """Test object with both nested objects and arrays."""
        data = {
            "name": "John",
            "age": 30,
            "address": {
                "street": "123 Main St",
                "city": "SF"
            },
            "skills": ["Python", "JavaScript", "Go"]
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_nested_object_with_arrays(self):
        """Test nested object containing arrays."""
        data = {
            "person": {
                "name": "John",
                "skills": ["Python", "Go"],
                "scores": [85, 90, 95]
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_array_in_nested_object(self):
        """Test array inside nested object."""
        data = {
            "company": {
                "name": "TechCorp",
                "departments": ["Engineering", "Sales", "Marketing"]
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_complex_github_example(self):
        """Test complex example from spec (GitHub repo)."""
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
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestMultipleRecords:
    """Test multiple records separated by blank lines."""
    
    def test_two_records(self):
        """Test two records."""
        data = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"}
        ]
        encoded = trim.encode(data)
        assert "\n\n" in encoded  # Blank line separator
        decoded = trim.decode(encoded)
        assert decoded == data
        assert len(decoded) == 2
    
    def test_three_records(self):
        """Test three records."""
        data = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
            {"id": 3, "name": "Carol"}
        ]
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
        assert len(decoded) == 3
    
    def test_records_with_nested_objects(self):
        """Test multiple records with nested objects."""
        data = [
            {
                "id": 1,
                "person": {
                    "name": "Alice",
                    "age": 30
                }
            },
            {
                "id": 2,
                "person": {
                    "name": "Bob",
                    "age": 25
                }
            }
        ]
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data


class TestRealWorldExamples:
    """Test real-world examples from specification."""
    
    def test_simple_contact(self):
        """Test simple contact example from spec."""
        data = {
            "name": "John Smith",
            "email": "john@example.com",
            "phone": "+1-555-0123",
            "active": True
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data
    
    def test_nested_address(self):
        """Test nested address example from spec."""
        data = {
            "name": "Sarah Johnson",
            "title": "Senior Software Engineer",
            "company": "TechCorp Inc",
            "address": {
                "street": "456 Oak Avenue",
                "city": "San Francisco",
                "state": "CA",
                "zip": "94102-1234"  # Use alphanumeric zip to preserve as string
            },
            "contacts": {
                "email": "sarah@techcorp.com",
                "mobile": "+1-415-555-0123"
            }
        }
        encoded = trim.encode(data)
        decoded = trim.decode(encoded)
        assert decoded == data