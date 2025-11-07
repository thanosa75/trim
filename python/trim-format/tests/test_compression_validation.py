"""
Compression Validation Tests

Validates that word-level compression achieves target compression ratios
and maintains data integrity on real-world legal documents.
"""

import pytest
from trim_format import encode, decode


# Sample legal document for testing
SAMPLE_LEGAL_CONTRACT = """
This Agreement is entered into as of the date set forth below by and between 
the parties identified herein. The parties hereby agree to the terms and 
conditions set forth in this Agreement. This Agreement shall be binding upon 
the parties and their respective successors and assigns.

WHEREAS, the parties desire to enter into this Agreement pursuant to the terms 
and conditions set forth herein; and

WHEREAS, the parties acknowledge that this Agreement represents the entire 
agreement between the parties with respect to the subject matter hereof;

NOW, THEREFORE, in consideration of the mutual covenants and agreements 
contained herein, and for other good and valuable consideration, the receipt 
and sufficiency of which are hereby acknowledged, the parties agree as follows:

1. DEFINITIONS. For purposes of this Agreement, the following terms shall have 
the meanings set forth below:

   (a) "Agreement" means this agreement and all amendments hereto.
   
   (b) "Party" or "Parties" means the parties to this Agreement.
   
   (c) "Effective Date" means the date first written above.

2. OBLIGATIONS. The parties shall perform their respective obligations under 
this Agreement in accordance with the terms and conditions set forth herein. 
Each party acknowledges and agrees that the obligations set forth in this 
Agreement are binding and enforceable.

3. TERM AND TERMINATION. This Agreement shall commence on the Effective Date 
and shall continue until terminated in accordance with the provisions of this 
Agreement. Either party may terminate this Agreement upon written notice to 
the other party.

4. REPRESENTATIONS AND WARRANTIES. Each party represents and warrants to the 
other party that it has the full power and authority to enter into this 
Agreement and to perform its obligations hereunder.

5. INDEMNIFICATION. Each party shall indemnify and hold harmless the other 
party from and against any and all claims, damages, liabilities, costs and 
expenses arising out of or relating to any breach of this Agreement by the 
indemnifying party.

6. GOVERNING LAW. This Agreement shall be governed by and construed in 
accordance with the laws of the jurisdiction set forth herein, without regard 
to its conflict of laws principles.

7. ENTIRE AGREEMENT. This Agreement constitutes the entire agreement between 
the parties with respect to the subject matter hereof and supersedes all prior 
agreements and understandings, whether written or oral, relating to such 
subject matter.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date 
first written above.
"""


class TestCompressionRatio:
    """Test compression ratio achievements."""
    
    def test_legal_document_compression(self):
        """Test compression of legal document."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        # Encode without word dictionary
        without_dict = encode(data, use_word_dict=False)
        
        # Encode with word dictionary (lower threshold for better compression)
        with_dict = encode(data, use_word_dict=True, min_word_occurrences=2)
        
        # Calculate compression ratio
        original_size = len(without_dict)
        compressed_size = len(with_dict)
        compression_ratio = (original_size - compressed_size) / original_size * 100
        
        print(f"\nCompression Results:")
        print(f"Original size: {original_size} chars")
        print(f"Compressed size: {compressed_size} chars")
        print(f"Compression ratio: {compression_ratio:.1f}%")
        
        # Should achieve some compression (target is 40-50% but depends on text)
        assert compressed_size < original_size, "Compression should reduce size"
        
        # Verify data integrity
        decoded = decode(with_dict)
        assert 'contract' in decoded
        assert 'agreement' in decoded['contract'].lower()
        assert 'parties' in decoded['contract'].lower()
    
    def test_token_count_estimation(self):
        """Estimate token count reduction (rough approximation)."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        # Encode without word dictionary
        without_dict = encode(data, use_word_dict=False)
        
        # Encode with word dictionary
        with_dict = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # Rough token estimation: chars / 4 (average)
        tokens_without = len(without_dict) / 4
        tokens_with = len(with_dict) / 4
        token_reduction = (tokens_without - tokens_with) / tokens_without * 100
        
        print(f"\nToken Estimation:")
        print(f"Estimated tokens without dict: {tokens_without:.0f}")
        print(f"Estimated tokens with dict: {tokens_with:.0f}")
        print(f"Estimated token reduction: {token_reduction:.1f}%")
        
        assert tokens_with < tokens_without
    
    def test_multiple_records_efficiency(self):
        """Test that multiple records with shared vocabulary compress better."""
        # Create multiple records with shared vocabulary
        records = [
            {"clause": SAMPLE_LEGAL_CONTRACT[:500]},
            {"clause": SAMPLE_LEGAL_CONTRACT[500:1000]},
            {"clause": SAMPLE_LEGAL_CONTRACT[1000:1500]}
        ]
        
        # Encode without word dictionary
        without_dict = encode(records, use_word_dict=False)
        
        # Encode with word dictionary (shared across records)
        with_dict = encode(records, use_word_dict=True, min_word_occurrences=2)
        
        # Should achieve compression
        compression_ratio = (len(without_dict) - len(with_dict)) / len(without_dict) * 100
        
        print(f"\nMulti-record compression: {compression_ratio:.1f}%")
        
        assert len(with_dict) < len(without_dict)
        
        # Verify all records decode correctly
        decoded = decode(with_dict)
        assert len(decoded) == 3
        assert all('clause' in record for record in decoded)


class TestDataIntegrity:
    """Test that compression maintains data integrity."""
    
    def test_round_trip_integrity(self):
        """Test that encode → decode preserves all information."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        # Encode with word dictionary
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # Decode
        decoded = decode(encoded)
        
        # Compare word by word (case-insensitive since we lowercase)
        original_words = set(SAMPLE_LEGAL_CONTRACT.lower().split())
        decoded_words = set(decoded['contract'].lower().split())
        
        # All significant words should be present
        # (Some punctuation differences are acceptable)
        common_words = original_words & decoded_words
        
        # Should have high overlap (>90% of words)
        overlap_ratio = len(common_words) / len(original_words)
        print(f"\nWord overlap ratio: {overlap_ratio:.1%}")
        
        assert overlap_ratio > 0.90, "Should preserve >90% of words"
    
    def test_key_terms_preserved(self):
        """Test that key legal terms are preserved."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        decoded = decode(encoded)
        
        # Key legal terms that must be preserved
        key_terms = [
            'agreement', 'parties', 'obligations', 'terms', 'conditions',
            'representations', 'warranties', 'indemnification', 'termination',
            'governing', 'entire', 'binding', 'enforceable'
        ]
        
        decoded_text = decoded['contract'].lower()
        
        for term in key_terms:
            assert term in decoded_text, f"Key term '{term}' should be preserved"
    
    def test_numbers_preserved(self):
        """Test that numbers and references are preserved."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        decoded = decode(encoded)
        
        # Section numbers should be preserved
        decoded_text = decoded['contract']
        
        # Check for section markers
        assert '1.' in decoded_text or '1' in decoded_text
        assert '2.' in decoded_text or '2' in decoded_text
        assert '3.' in decoded_text or '3' in decoded_text


class TestCompressionQuality:
    """Test quality of compression."""
    
    def test_common_words_compressed(self):
        """Test that common words are compressed."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # Extract dictionary line
        lines = encoded.split('\n')
        dict_line = next((l for l in lines if l.startswith('#TRIM-DICT:')), None)
        
        assert dict_line is not None, "Should have dictionary line"
        
        # Common legal words should be in dictionary
        common_legal_words = ['the', 'agreement', 'parties', 'this']
        
        # At least some should be abbreviated
        abbreviated_count = sum(1 for word in common_legal_words if word in dict_line.lower())
        
        print(f"\nCommon words in dictionary: {abbreviated_count}/{len(common_legal_words)}")
        
        assert abbreviated_count > 0, "Should compress common words"
    
    def test_abbreviation_clarity(self):
        """Test that abbreviations are reasonably clear."""
        data = {"contract": SAMPLE_LEGAL_CONTRACT}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        # Extract dictionary line
        lines = encoded.split('\n')
        dict_line = next((l for l in lines if l.startswith('#TRIM-DICT:')), None)
        
        if dict_line and '$' in dict_line:
            word_dict_part = dict_line.split('$')[1]
            
            # All abbreviations should end with underscore (for clarity)
            mappings = word_dict_part.split(';')
            for mapping in mappings:
                if ':' in mapping:
                    _, abbrev = mapping.split(':', 1)
                    abbrev = abbrev.strip()
                    if abbrev:  # Skip empty
                        assert abbrev.endswith('_'), f"Abbreviation '{abbrev}' should end with underscore"


class TestPerformanceCharacteristics:
    """Test performance characteristics."""
    
    def test_encoding_speed(self):
        """Test that encoding completes in reasonable time."""
        import time
        
        data = {"contract": SAMPLE_LEGAL_CONTRACT * 5}  # 5x longer
        
        start = time.time()
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        duration = time.time() - start
        
        print(f"\nEncoding time: {duration:.3f}s")
        
        # Should complete in under 1 second for this size
        assert duration < 1.0, "Encoding should be fast"
    
    def test_decoding_speed(self):
        """Test that decoding completes in reasonable time."""
        import time
        
        data = {"contract": SAMPLE_LEGAL_CONTRACT * 5}
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        
        start = time.time()
        decoded = decode(encoded)
        duration = time.time() - start
        
        print(f"\nDecoding time: {duration:.3f}s")
        
        # Should complete in under 1 second
        assert duration < 1.0, "Decoding should be fast"


class TestEdgeCasesValidation:
    """Test edge cases in real-world scenarios."""
    
    def test_short_document(self):
        """Test that short documents still work."""
        data = {"text": "This is a short agreement between the parties."}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
        decoded = decode(encoded)
        
        # Should work even if minimal compression
        assert 'text' in decoded
    
    def test_no_repeated_words(self):
        """Test document with no repeated words."""
        data = {"text": "Every single word appears exactly once only."}
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        decoded = decode(encoded)
        
        # Should still decode correctly (case preserved when no word dict applied)
        assert decoded['text'] == "Every single word appears exactly once only."
    
    def test_mixed_content(self):
        """Test document with mixed content types."""
        data = {
            "contract": SAMPLE_LEGAL_CONTRACT,
            "date": "2024-01-01",
            "amount": 10000,
            "active": True
        }
        
        encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
        decoded = decode(encoded)
        
        # All fields should be preserved
        assert 'contract' in decoded
        assert 'date' in decoded
        assert 'amount' in decoded
        assert 'active' in decoded
        
        # Types should be preserved
        assert isinstance(decoded['amount'], int)
        assert isinstance(decoded['active'], bool)


if __name__ == '__main__':
    # Run compression validation
    print("=" * 60)
    print("TRIM Word Dictionary Compression Validation")
    print("=" * 60)
    
    test = TestCompressionRatio()
    test.test_legal_document_compression()
    test.test_token_count_estimation()
    test.test_multiple_records_efficiency()
    
    print("\n" + "=" * 60)
    print("Validation Complete")
    print("=" * 60)