"""
Test JSON conversion helpers.

Tests:
- JSON string to TRIM string
- TRIM string to JSON string
- JSON file to TRIM file
- TRIM file to JSON file
- Stream operations
"""

import pytest
import json
import tempfile
import os
import trim_format as trim
from trim_format.exceptions import TRIMEncodeError, TRIMDecodeError


class TestJsonToTrim:
    """Test JSON string to TRIM string conversion."""
    
    def test_simple_json_to_trim(self):
        """Test simple JSON to TRIM conversion."""
        json_str = '{"name": "John", "age": 30}'
        trim_str = trim.json_to_trim(json_str)
        assert "name:John" in trim_str
        assert "age:30" in trim_str
    
    def test_nested_json_to_trim(self):
        """Test nested JSON to TRIM conversion."""
        json_str = '{"person": {"name": "John", "age": 30}}'
        trim_str = trim.json_to_trim(json_str)
        assert "person:" in trim_str
        assert " name:John" in trim_str
    
    def test_array_json_to_trim(self):
        """Test JSON array to TRIM conversion."""
        json_str = '{"tags": ["web", "mobile", "desktop"]}'
        trim_str = trim.json_to_trim(json_str)
        assert "tags:web,mobile,desktop" in trim_str
    
    def test_json_to_trim_with_dict(self):
        """Test JSON to TRIM with dictionary."""
        json_str = '{"name": "John", "age": 30}'
        abbrev_map = {"name": "n", "age": "a"}
        trim_str = trim.json_to_trim(json_str, use_dictionary=True, abbrev_map=abbrev_map)
        assert "#TRIM-DICT:" in trim_str
        assert "n:John" in trim_str
    
    def test_invalid_json(self):
        """Test that invalid JSON raises error."""
        json_str = '{"name": "John", invalid}'
        with pytest.raises(TRIMEncodeError):
            trim.json_to_trim(json_str)


class TestTrimToJson:
    """Test TRIM string to JSON string conversion."""
    
    def test_simple_trim_to_json(self):
        """Test simple TRIM to JSON conversion."""
        trim_str = "name:John\nage:30"
        json_str = trim.trim_to_json(trim_str)
        data = json.loads(json_str)
        assert data == {"name": "John", "age": 30}
    
    def test_nested_trim_to_json(self):
        """Test nested TRIM to JSON conversion."""
        trim_str = "person:\n name:John\n age:30"
        json_str = trim.trim_to_json(trim_str)
        data = json.loads(json_str)
        assert data == {"person": {"name": "John", "age": 30}}
    
    def test_trim_to_json_compact(self):
        """Test TRIM to JSON compact format."""
        trim_str = "name:John\nage:30"
        json_str = trim.trim_to_json(trim_str, indent=None)
        assert "\n" not in json_str  # Compact format
        data = json.loads(json_str)
        assert data == {"name": "John", "age": 30}
    
    def test_trim_to_json_indented(self):
        """Test TRIM to JSON with indentation."""
        trim_str = "name:John\nage:30"
        json_str = trim.trim_to_json(trim_str, indent=2)
        assert "\n" in json_str  # Indented format
        data = json.loads(json_str)
        assert data == {"name": "John", "age": 30}
    
    def test_trim_with_dict_to_json(self):
        """Test TRIM with dictionary to JSON."""
        trim_str = "#TRIM-DICT:name:n;age:a\nn:John\na:30"
        json_str = trim.trim_to_json(trim_str)
        data = json.loads(json_str)
        assert data == {"name": "John", "age": 30}


class TestFileConversions:
    """Test file-based conversions."""
    
    def test_json_file_to_trim_file(self):
        """Test JSON file to TRIM file conversion."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            trim_path = os.path.join(tmpdir, "test.trim")
            
            # Write JSON file
            data = {"name": "John", "age": 30}
            with open(json_path, 'w') as f:
                json.dump(data, f)
            
            # Convert to TRIM
            trim.json_file_to_trim_file(json_path, trim_path)
            
            # Verify TRIM file
            assert os.path.exists(trim_path)
            with open(trim_path, 'r') as f:
                trim_content = f.read()
            assert "name:John" in trim_content
    
    def test_trim_file_to_json_file(self):
        """Test TRIM file to JSON file conversion."""
        with tempfile.TemporaryDirectory() as tmpdir:
            trim_path = os.path.join(tmpdir, "test.trim")
            json_path = os.path.join(tmpdir, "test.json")
            
            # Write TRIM file
            with open(trim_path, 'w') as f:
                f.write("name:John\nage:30")
            
            # Convert to JSON
            trim.trim_file_to_json_file(trim_path, json_path)
            
            # Verify JSON file
            assert os.path.exists(json_path)
            with open(json_path, 'r') as f:
                data = json.load(f)
            assert data == {"name": "John", "age": 30}
    
    def test_json_file_to_trim_file_with_dict(self):
        """Test JSON file to TRIM file with dictionary."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            trim_path = os.path.join(tmpdir, "test.trim")
            
            # Write JSON file
            data = {"name": "John", "age": 30}
            with open(json_path, 'w') as f:
                json.dump(data, f)
            
            # Convert to TRIM with dictionary
            abbrev_map = {"name": "n", "age": "a"}
            trim.json_file_to_trim_file(json_path, trim_path, 
                                       use_dictionary=True, abbrev_map=abbrev_map)
            
            # Verify TRIM file has dictionary
            with open(trim_path, 'r') as f:
                trim_content = f.read()
            assert "#TRIM-DICT:" in trim_content
    
    def test_round_trip_file_conversion(self):
        """Test round-trip file conversion (JSON -> TRIM -> JSON)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json1_path = os.path.join(tmpdir, "original.json")
            trim_path = os.path.join(tmpdir, "converted.trim")
            json2_path = os.path.join(tmpdir, "final.json")
            
            # Original data
            original_data = {
                "name": "John",
                "age": 30,
                "address": {
                    "city": "SF",
                    "state": "CA"
                },
                "tags": ["web", "mobile"]
            }
            
            # Write original JSON
            with open(json1_path, 'w') as f:
                json.dump(original_data, f)
            
            # Convert to TRIM
            trim.json_file_to_trim_file(json1_path, trim_path)
            
            # Convert back to JSON
            trim.trim_file_to_json_file(trim_path, json2_path)
            
            # Verify data is preserved
            with open(json2_path, 'r') as f:
                final_data = json.load(f)
            assert final_data == original_data


class TestStreamOperations:
    """Test stream-based operations."""
    
    def test_encode_stream(self):
        """Test encoding to stream."""
        with tempfile.TemporaryDirectory() as tmpdir:
            trim_path = os.path.join(tmpdir, "test.trim")
            
            data = {"name": "John", "age": 30}
            with open(trim_path, 'w') as f:
                trim.encode_stream(data, f)
            
            # Verify file content
            with open(trim_path, 'r') as f:
                content = f.read()
            assert "name:John" in content
    
    def test_decode_stream(self):
        """Test decoding from stream."""
        with tempfile.TemporaryDirectory() as tmpdir:
            trim_path = os.path.join(tmpdir, "test.trim")
            
            # Write TRIM file
            with open(trim_path, 'w') as f:
                f.write("name:John\nage:30")
            
            # Decode from stream
            with open(trim_path, 'r') as f:
                data = trim.decode_stream(f)
            
            assert data == {"name": "John", "age": 30}
    
    def test_encode_decode_stream_round_trip(self):
        """Test round-trip stream operations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            trim_path = os.path.join(tmpdir, "test.trim")
            
            original_data = {
                "name": "John",
                "age": 30,
                "skills": ["Python", "Go"]
            }
            
            # Encode to stream
            with open(trim_path, 'w') as f:
                trim.encode_stream(original_data, f)
            
            # Decode from stream
            with open(trim_path, 'r') as f:
                decoded_data = trim.decode_stream(f)
            
            assert decoded_data == original_data


class TestErrorHandling:
    """Test error handling in conversions."""
    
    def test_json_file_not_found(self):
        """Test error when JSON file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            trim.json_file_to_trim_file("nonexistent.json", "output.trim")
    
    def test_trim_file_not_found(self):
        """Test error when TRIM file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            trim.trim_file_to_json_file("nonexistent.trim", "output.json")
    
    def test_invalid_trim_to_json(self):
        """Test error when TRIM format is invalid."""
        trim_str = "invalid trim format without colon"
        with pytest.raises(TRIMDecodeError):
            trim.trim_to_json(trim_str)


class TestUnicodeHandling:
    """Test Unicode handling in conversions."""
    
    def test_unicode_json_to_trim(self):
        """Test Unicode in JSON to TRIM conversion."""
        json_str = '{"name": "张伟", "emoji": "🚀"}'
        trim_str = trim.json_to_trim(json_str)
        decoded = trim.decode(trim_str)
        assert decoded == {"name": "张伟", "emoji": "🚀"}
    
    def test_unicode_trim_to_json(self):
        """Test Unicode in TRIM to JSON conversion."""
        trim_str = "name:张伟\nemoji:🚀"
        json_str = trim.trim_to_json(trim_str)
        data = json.loads(json_str)
        assert data == {"name": "张伟", "emoji": "🚀"}
    
    def test_unicode_file_conversion(self):
        """Test Unicode in file conversions."""
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "test.json")
            trim_path = os.path.join(tmpdir, "test.trim")
            
            data = {"name": "张伟", "city": "北京"}
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)
            
            trim.json_file_to_trim_file(json_path, trim_path)
            
            with open(trim_path, 'r', encoding='utf-8') as f:
                trim_content = f.read()
            
            decoded = trim.decode(trim_content)
            assert decoded == data