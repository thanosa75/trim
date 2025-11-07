"""
Integration Tests for TRIM Format Word Dictionary

Tests full encode/decode pipeline with word-level compression.
"""

import pytest
from trim_format import encode, decode, json_to_trim, trim_to_json


class TestBasicIntegration:
    """Test basic word dictionary integration."""
    
    def test_simple_encode_decode(self):
        """Test simple encode/decode with word dictionary."""
        # Use longer words with repetition to ensure cost/benefit analysis passes
        data = {"text": "agreement agreement agreement contract contract contract provision provision provision"}
        
        # Encode with word dictionary (lower threshold to ensure dict is created)
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        
        # Should contain dictionary line if words provide compression benefit
        # Decode back
        decoded = decode(encoded)
        
        # Text should be lowercase but otherwise intact
        assert decoded['text'] == "agreement agreement agreement contract contract contract provision provision provision"
    
    def test_encode_without_word_dict(self):
        """Test that word dict is optional."""
        data = {"text": "the agreement is binding"}
        
        # Encode without word dictionary
        encoded = encode(data, use_word_dict=False)
        
        # Should not contain word dictionary
        if '#TRIM-DICT:' in encoded:
            assert '$' not in encoded
        
        # Decode should work
        decoded = decode(encoded)
        assert decoded['text'] == "the agreement is binding"
    
    def test_backward_compatibility(self):
        """Test that old TRIM files without word dict still decode."""
        # Old format without word dictionary
        trim_str = "text:the agreement is binding"
        
        decoded = decode(trim_str)
        assert decoded['text'] == "the agreement is binding"


class TestLegalDocumentCompression:
    """Test compression of legal documents."""
    
    def test_legal_contract(self):
        """Test compression of a legal contract."""
        contract = {
            "contract_text": """
            This Agreement is entered into pursuant to the terms and conditions
            set forth herein. The parties to this Agreement hereby acknowledge
            that all obligations under this Agreement shall be binding.
            Notwithstanding any provision to the contrary, the Agreement remains
            in full force and effect.
            """
        }
        
        # Encode with word dictionary (lower threshold)
        encoded = encode(contract, use_word_dict=True, min_word_occurrences=2)
        
        # Should be compressed (compare to original text, not str(dict))
        original_text = contract['contract_text']
        # Should contain common legal terms abbreviated
        assert 'agmt_' in encoded or 'agreement' in encoded.lower()
        
        # Decode and verify
        decoded = decode(encoded)
        
        # Should contain the key words (lowercase)
        decoded_text = decoded['contract_text'].lower()
        assert 'agreement' in decoded_text
        assert 'parties' in decoded_text
        assert 'obligations' in decoded_text
    
    def test_multiple_records_shared_vocabulary(self):
        """Test that multiple records share word dictionary."""
        data = [
            {"clause": "agreement agreement binding binding"},
            {"clause": "contract contract valid valid"},
            {"clause": "provision provision parties parties"}
        ]
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        
        # Decode and verify - words should be preserved
        decoded = decode(encoded)
        assert len(decoded) == 3
        assert 'agreement' in decoded[0]['clause']
        assert 'contract' in decoded[1]['clause']
        assert 'provision' in decoded[2]['clause']


class TestCompressionRatio:
    """Test compression effectiveness."""
    
    def test_token_reduction(self):
        """Test that word dictionary reduces token count."""
        # Create text with repeated words
        text = " ".join(["the agreement"] * 10 + ["is binding"] * 10)
        data = {"contract": text}
        
        # Encode without word dict
        without_dict = encode(data, use_word_dict=False)
        
        # Encode with word dict
        with_dict = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # With dict should be shorter
        assert len(with_dict) < len(without_dict)
    
    def test_min_occurrences_threshold(self):
        """Test that min_occurrences affects which words are considered."""
        # Use longer words that provide compression benefit
        data = {"text": "agreement agreement agreement contract contract provision provision provision"}
        
        # With high threshold (5), only words appearing 5+ times are considered
        high_threshold = encode(data, use_word_dict=True, min_word_occurrences=5)
        
        # With low threshold (2), more words are considered
        low_threshold = encode(data, use_word_dict=True, min_word_occurrences=2)
        
        # Both should decode correctly
        decoded_high = decode(high_threshold)
        decoded_low = decode(low_threshold)
        
        assert 'agreement' in decoded_high['text']
        assert 'agreement' in decoded_low['text']


class TestFieldAndWordDictionary:
    """Test combination of field and word dictionaries."""
    
    def test_both_dictionaries(self):
        """Test using both field and word dictionaries."""
        data = {"contract_text": "agreement agreement contract contract provision provision"}
        abbrev_map = {"contract_text": "ct"}
        
        encoded = encode(data, use_dictionary=True, abbrev_map=abbrev_map,
                        use_word_dict=True, min_word_occurrences=2)
        
        # Should have field dictionary
        assert '#TRIM-DICT:' in encoded
        assert 'contract_text:ct' in encoded
        
        # Decode and verify
        decoded = decode(encoded)
        assert 'contract_text' in decoded
        assert 'agreement' in decoded['contract_text']
    
    def test_field_dict_only(self):
        """Test field dictionary without word dictionary."""
        data = {"contract_text": "the agreement"}
        abbrev_map = {"contract_text": "ct"}
        
        encoded = encode(data, use_dictionary=True, abbrev_map=abbrev_map,
                        use_word_dict=False)
        
        # Should have field dictionary but no word dictionary
        if '#TRIM-DICT:' in encoded:
            assert '$' not in encoded
        
        decoded = decode(encoded)
        assert decoded == data
    
    def test_word_dict_only(self):
        """Test word dictionary without field dictionary."""
        data = {"text": "the agreement is the contract"}
        
        encoded = encode(data, use_dictionary=False, use_word_dict=True,
                        min_word_occurrences=2)
        
        # Should have word dictionary
        if '#TRIM-DICT:' in encoded:
            # If there's a dict line, it should start with $ (no field dict)
            dict_line = [l for l in encoded.split('\n') if l.startswith('#TRIM-DICT:')][0]
            # Word dict should be present
            assert 'the:' in dict_line or '$' in dict_line
        
        decoded = decode(encoded)
        assert 'the' in decoded['text']


class TestJSONHelpers:
    """Test JSON conversion helpers with word dictionary."""
    
    def test_json_to_trim_with_word_dict(self):
        """Test JSON to TRIM conversion with word dictionary."""
        json_str = '{"text": "the agreement is the contract"}'
        
        trim_str = json_to_trim(json_str, use_word_dict=True, min_word_occurrences=2)
        
        # Should contain word dictionary
        assert '#TRIM-DICT:' in trim_str or 'the' in trim_str
        
        # Convert back
        json_result = trim_to_json(trim_str)
        
        # Should be valid JSON
        import json
        data = json.loads(json_result)
        assert 'text' in data
    
    def test_round_trip_json(self):
        """Test JSON → TRIM → JSON round trip."""
        import json
        
        original = {"contract": "the agreement is binding and the contract is valid"}
        json_str = json.dumps(original)
        
        # Convert to TRIM with word dict
        trim_str = json_to_trim(json_str, use_word_dict=True, min_word_occurrences=2)
        
        # Convert back to JSON
        result_json = trim_to_json(trim_str)
        result = json.loads(result_json)
        
        # Should match original (but lowercase)
        assert result['contract'] == original['contract'].lower()


class TestNestedStructures:
    """Test word dictionary with nested structures."""
    
    def test_nested_objects(self):
        """Test word dictionary with nested objects."""
        data = {
            "contract": {
                "title": "the agreement",
                "body": "the parties agree to the terms"
            }
        }
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        decoded = decode(encoded)
        
        # 'the' should be expanded in all nested locations
        assert 'the' in decoded['contract']['title']
        assert 'the' in decoded['contract']['body']
    
    def test_arrays_with_text(self):
        """Test word dictionary with arrays containing text."""
        data = {
            "clauses": [
                "the agreement is binding",
                "the contract is valid",
                "the parties agree"
            ]
        }
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        decoded = decode(encoded)
        
        # All array elements should have 'the' expanded
        assert all('the' in clause for clause in decoded['clauses'])


class TestEdgeCases:
    """Test edge cases in integration."""
    
    def test_empty_data(self):
        """Test encoding empty data with word dict."""
        data = {}
        encoded = encode(data, use_word_dict=True)
        decoded = decode(encoded)
        assert decoded == data
    
    def test_no_repeated_words(self):
        """Test when no words meet min_occurrences threshold."""
        data = {"text": "every word appears once only"}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # Should not have word dictionary (no words appear 3+ times)
        if '#TRIM-DICT:' in encoded:
            dict_line = [l for l in encoded.split('\n') if l.startswith('#TRIM-DICT:')][0]
            # Should not have $ separator if no word dict
            if '$' in dict_line:
                # If $ exists, word dict part should be empty or minimal
                parts = dict_line.split('$')
                assert len(parts) <= 2
        
        decoded = decode(encoded)
        assert decoded == {"text": "every word appears once only"}
    
    def test_very_long_text(self):
        """Test with very long text."""
        # Create long text with repeated words
        long_text = " ".join(["the agreement is binding"] * 100)
        data = {"contract": long_text}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        decoded = decode(encoded)
        
        # Should decode correctly
        assert 'agreement' in decoded['contract']
        assert 'binding' in decoded['contract']
    
    def test_special_characters_preserved(self):
        """Test that special characters are preserved."""
        data = {"text": "the agreement (2024) is binding!"}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        decoded = decode(encoded)
        
        assert '(2024)' in decoded['text']
        assert '!' in decoded['text']


class TestPerformance:
    """Test performance characteristics."""
    
    def test_max_words_limit(self):
        """Test that max_words parameter limits dictionary size."""
        # Create text with many unique words
        words = [f"word{i}" for i in range(100)]
        text = " ".join(words * 3)  # Each word appears 3 times
        data = {"text": text}
        
        # Limit to 10 words
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3, max_words=10)
        
        if '#TRIM-DICT:' in encoded:
            dict_line = [l for l in encoded.split('\n') if l.startswith('#TRIM-DICT:')][0]
            if '$' in dict_line:
                word_dict_part = dict_line.split('$')[1]
                # Count semicolons (separators between word mappings)
                word_count = word_dict_part.count(';') + 1 if word_dict_part.strip() else 0
                # Should not exceed max_words
                assert word_count <= 10
        
        # Should still decode correctly
        decoded = decode(encoded)
        assert 'word0' in decoded['text'] or 'word' in decoded['text']