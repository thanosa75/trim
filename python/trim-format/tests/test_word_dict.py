"""
Tests for TRIM Format Word Dictionary Module

Tests word frequency analysis, abbreviation generation, and text encoding/decoding.
"""

import pytest
from trim_format.word_dict import (
    analyze_word_frequency,
    generate_abbreviations,
    encode_text_with_word_dict,
    decode_text_with_word_dict,
    format_word_dict_line,
    parse_word_dict_line
)


class TestWordFrequencyAnalysis:
    """Test word frequency analysis functionality."""
    
    def test_simple_frequency_count(self):
        """Test basic word frequency counting."""
        data = {"text": "the agreement is the contract"}
        result = analyze_word_frequency(data, min_occurrences=2)
        
        # 'the' appears twice, should be in results
        words = [word for word, _ in result]
        assert 'the' in words
        
        # Find 'the' frequency
        the_freq = next((freq for word, freq in result if word == 'the'), 0)
        assert the_freq == 2
    
    def test_min_occurrences_threshold(self):
        """Test that words below threshold are filtered out."""
        data = {"text": "the agreement is the contract and the party"}
        result = analyze_word_frequency(data, min_occurrences=3)
        
        # Only 'the' appears 3 times
        words = [word for word, _ in result]
        assert 'the' in words
        assert 'agreement' not in words
        assert 'contract' not in words
    
    def test_case_insensitive_counting(self):
        """Test that counting is case-insensitive."""
        data = {"text": "The Agreement is the agreement"}
        result = analyze_word_frequency(data, min_occurrences=2)
        
        # Both 'The' and 'the' should count as 'the'
        # Both 'Agreement' and 'agreement' should count as 'agreement'
        words = [word for word, _ in result]
        assert 'the' in words
        assert 'agreement' in words
    
    def test_nested_structure_extraction(self):
        """Test word extraction from nested structures."""
        data = {
            "contract": {
                "text": "the agreement is binding",
                "parties": ["the buyer", "the seller"]
            }
        }
        result = analyze_word_frequency(data, min_occurrences=3)
        
        # 'the' appears 3 times across nested structure
        words = [word for word, _ in result]
        assert 'the' in words
    
    def test_short_words_filtered(self):
        """Test that very short words (1-2 chars) are filtered."""
        data = {"text": "a is to be or in at on by"}
        result = analyze_word_frequency(data, min_occurrences=1)
        
        # All these are 2 chars or less, should be filtered
        assert len(result) == 0
    
    def test_numbers_filtered(self):
        """Test that pure numbers are filtered."""
        data = {"text": "123 456 789 123 456 123"}
        result = analyze_word_frequency(data, min_occurrences=2)
        
        # Numbers should be filtered
        assert len(result) == 0
    
    def test_sorting_by_impact(self):
        """Test that results are sorted by impact (frequency × length)."""
        data = {"text": "the the the agreement agreement"}
        result = analyze_word_frequency(data, min_occurrences=2)
        
        # 'agreement' (2 × 9 = 18) should rank higher than 'the' (3 × 3 = 9)
        assert result[0][0] == 'agreement'
        assert result[1][0] == 'the'


class TestAbbreviationGeneration:
    """Test abbreviation generation functionality."""
    
    def test_dynamic_abbreviation_generation(self):
        """Test that abbreviations are generated dynamically based on word frequency."""
        # Use longer words with high frequencies to ensure cost/benefit analysis passes
        word_freq = [('agreement', 10), ('contract', 8), ('provision', 7)]
        result = generate_abbreviations(word_freq)
        
        # Should generate abbreviations for words with positive net benefit
        assert len(result) > 0
        # All abbreviations should end with underscore
        for abbrev in result.values():
            assert abbrev.endswith('_')
    
    def test_generated_abbreviations_have_underscore(self):
        """Test that all generated abbreviations end with underscore."""
        word_freq = [('customword', 5), ('anotherword', 3)]
        result = generate_abbreviations(word_freq)
        
        for abbrev in result.values():
            assert abbrev.endswith('_')
    
    def test_abbreviation_uniqueness(self):
        """Test that all abbreviations are unique."""
        word_freq = [('test', 5), ('testing', 4), ('tester', 3)]
        result = generate_abbreviations(word_freq)
        
        abbrevs = list(result.values())
        assert len(abbrevs) == len(set(abbrevs))
    
    def test_max_words_limit(self):
        """Test that max_words parameter limits candidates considered."""
        # Use longer words that will pass cost/benefit analysis
        word_freq = [(f'longerword{i}', 10) for i in range(300)]
        result = generate_abbreviations(word_freq, max_words=50)
        
        # Should have some abbreviations (those with positive net benefit)
        # The exact number depends on cost/benefit, but should be <= 50
        assert len(result) <= 50
    
    def test_collision_handling(self):
        """Test that abbreviation collisions are handled."""
        # These might generate similar abbreviations
        word_freq = [('test', 5), ('tester', 4), ('testing', 3)]
        result = generate_abbreviations(word_freq)
        
        # All should have unique abbreviations
        abbrevs = list(result.values())
        assert len(abbrevs) == len(set(abbrevs))


class TestTextEncoding:
    """Test text encoding with word dictionary."""
    
    def test_simple_word_replacement(self):
        """Test basic word replacement."""
        text = "the agreement is binding"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert result == "the_ agmt is binding"
    
    def test_lowercase_conversion(self):
        """Test that text is converted to lowercase."""
        text = "The Agreement Is Binding"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert result == "the_ agmt is binding"
    
    def test_whole_word_matching(self):
        """Test that only whole words are replaced."""
        text = "the theater agreement"
        word_dict = {'the': 'the_'}
        result = encode_text_with_word_dict(text, word_dict)
        
        # 'the' in 'theater' should not be replaced
        assert result == "the_ theater agreement"
    
    def test_punctuation_preservation(self):
        """Test that punctuation is preserved."""
        text = "the agreement, is binding."
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert result == "the_ agmt, is binding."
    
    def test_multiple_occurrences(self):
        """Test that all occurrences are replaced."""
        text = "the agreement and the contract"
        word_dict = {'the': 'the_'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert result == "the_ agreement and the_ contract"
    
    def test_empty_dict(self):
        """Test behavior with empty word dictionary."""
        text = "The Agreement"
        result = encode_text_with_word_dict(text, {})
        
        assert result == "the agreement"
    
    def test_empty_text(self):
        """Test behavior with empty text."""
        result = encode_text_with_word_dict("", {'the': 'the_'})
        
        assert result == ""


class TestTextDecoding:
    """Test text decoding with word dictionary."""
    
    def test_simple_word_expansion(self):
        """Test basic word expansion."""
        text = "the_ agmt is binding"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = decode_text_with_word_dict(text, word_dict)
        
        assert result == "the agreement is binding"
    
    def test_multiple_abbreviations(self):
        """Test expansion of multiple abbreviations."""
        text = "the_ agmt is the_ cntr"
        word_dict = {'the': 'the_', 'agreement': 'agmt', 'contract': 'cntr'}
        result = decode_text_with_word_dict(text, word_dict)
        
        assert result == "the agreement is the contract"
    
    def test_punctuation_preservation(self):
        """Test that punctuation is preserved during decoding."""
        text = "the_ agmt, is binding."
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = decode_text_with_word_dict(text, word_dict)
        
        assert result == "the agreement, is binding."
    
    def test_empty_dict(self):
        """Test behavior with empty word dictionary."""
        text = "the_ agmt"
        result = decode_text_with_word_dict(text, {})
        
        assert result == "the_ agmt"
    
    def test_empty_text(self):
        """Test behavior with empty text."""
        result = decode_text_with_word_dict("", {'the': 'the_'})
        
        assert result == ""


class TestRoundTrip:
    """Test encoding and decoding round-trip."""
    
    def test_simple_round_trip(self):
        """Test that encode → decode returns equivalent text."""
        original = "The Agreement is binding and the contract is valid"
        word_dict = {'the': 'the_', 'agreement': 'agmt', 'contract': 'cntr'}
        
        encoded = encode_text_with_word_dict(original, word_dict)
        decoded = decode_text_with_word_dict(encoded, word_dict)
        
        # Should match original in lowercase
        assert decoded == original.lower()
    
    def test_legal_text_round_trip(self):
        """Test round-trip with legal text."""
        original = "This Agreement is entered into pursuant to the terms"
        word_dict = {
            'this': 'this_',
            'agreement': 'agmt',
            'pursuant': 'purs',
            'the': 'the_'
        }
        
        encoded = encode_text_with_word_dict(original, word_dict)
        decoded = decode_text_with_word_dict(encoded, word_dict)
        
        assert decoded == original.lower()


class TestDictionaryFormatting:
    """Test dictionary line formatting and parsing."""
    
    def test_format_word_dict_line(self):
        """Test formatting word dictionary as string."""
        word_dict = {'the': 'the_', 'agreement': 'agmt', 'contract': 'cntr'}
        result = format_word_dict_line(word_dict)
        
        # Should contain all mappings separated by semicolons
        assert 'the:the_' in result
        assert 'agreement:agmt' in result
        assert 'contract:cntr' in result
        assert result.count(';') == 2
    
    def test_format_empty_dict(self):
        """Test formatting empty dictionary."""
        result = format_word_dict_line({})
        assert result == ""
    
    def test_parse_word_dict_line(self):
        """Test parsing word dictionary string."""
        dict_str = "the:the_;agreement:agmt;contract:cntr"
        result = parse_word_dict_line(dict_str)
        
        assert result == {
            'the': 'the_',
            'agreement': 'agmt',
            'contract': 'cntr'
        }
    
    def test_parse_empty_string(self):
        """Test parsing empty string."""
        result = parse_word_dict_line("")
        assert result == {}
    
    def test_parse_with_whitespace(self):
        """Test parsing with extra whitespace."""
        dict_str = " the : the_ ; agreement : agmt "
        result = parse_word_dict_line(dict_str)
        
        assert result == {
            'the': 'the_',
            'agreement': 'agmt'
        }
    
    def test_format_parse_round_trip(self):
        """Test that format → parse returns original dict."""
        original = {'the': 'the_', 'agreement': 'agmt', 'contract': 'cntr'}
        
        formatted = format_word_dict_line(original)
        parsed = parse_word_dict_line(formatted)
        
        assert parsed == original


class TestDynamicAbbreviations:
    """Test dynamic abbreviation generation based on document content."""
    
    def test_frequency_threshold(self):
        """Test that only words appearing 5+ times are considered for abbreviation."""
        # Create data with varying word frequencies using longer words for better compression
        data = {
            "text": " ".join(["longerword"] * 6 + ["shortword"] * 4 + ["verylongword"] * 10)
        }
        word_freq = analyze_word_frequency(data, min_occurrences=5)
        
        # Only words with 5+ occurrences should be in word_freq
        words_in_freq = [word for word, _ in word_freq]
        assert 'longerword' in words_in_freq  # 6 times
        assert 'verylongword' in words_in_freq  # 10 times
        assert 'shortword' not in words_in_freq  # 4 times (below threshold)
        
        # Generate abbreviations (some may be filtered by cost/benefit)
        result = generate_abbreviations(word_freq)
        # At least one of the high-frequency words should get abbreviated
        assert len(result) > 0
    
    def test_document_specific_abbreviations(self):
        """Test that abbreviations are based on document content, not predefined terms."""
        # Use custom domain-specific terms
        data = {
            "text": " ".join(["customterm"] * 8 + ["specificword"] * 7)
        }
        word_freq = analyze_word_frequency(data, min_occurrences=5)
        result = generate_abbreviations(word_freq)
        
        # Should generate abbreviations for document-specific words
        assert 'customterm' in result
        assert 'specificword' in result
    
    def test_all_abbreviations_have_underscore(self):
        """Test that all generated abbreviations end with underscore."""
        data = {
            "text": " ".join(["testing"] * 10 + ["example"] * 8 + ["document"] * 7)
        }
        word_freq = analyze_word_frequency(data, min_occurrences=5)
        result = generate_abbreviations(word_freq)
        
        # All abbreviations should end with underscore
        for abbrev in result.values():
            assert abbrev.endswith('_')


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_special_characters_in_text(self):
        """Test handling of special characters."""
        text = "the agreement (2024) is binding!"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert '(2024)' in result
        assert '!' in result
    
    def test_numbers_in_text(self):
        """Test that numbers are preserved."""
        text = "the agreement 123 is binding"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert '123' in result
    
    def test_hyphenated_words(self):
        """Test handling of hyphenated words."""
        text = "the non-binding agreement"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert 'non-binding' in result or 'non' in result
    
    def test_unicode_text(self):
        """Test handling of unicode characters."""
        text = "the agreement is válid"
        word_dict = {'the': 'the_', 'agreement': 'agmt'}
        result = encode_text_with_word_dict(text, word_dict)
        
        assert 'válid' in result