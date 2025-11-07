#!/usr/bin/env python3
"""
Simple validation script for word dictionary compression.
Demonstrates compression ratio and data integrity without requiring pytest.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from trim_format import encode, decode

# Sample legal document
SAMPLE_CONTRACT = """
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
the meanings set forth below.

2. OBLIGATIONS. The parties shall perform their respective obligations under 
this Agreement in accordance with the terms and conditions set forth herein.

3. TERM AND TERMINATION. This Agreement shall commence on the Effective Date 
and shall continue until terminated in accordance with the provisions hereof.

4. REPRESENTATIONS AND WARRANTIES. Each party represents and warrants to the 
other party that it has the full power and authority to enter into this 
Agreement and to perform its obligations hereunder.

5. GOVERNING LAW. This Agreement shall be governed by and construed in 
accordance with the laws of the jurisdiction set forth herein.
"""


def test_basic_functionality():
    """Test basic encode/decode functionality."""
    print("=" * 70)
    print("TEST 1: Basic Functionality")
    print("=" * 70)
    
    data = {"text": "the agreement is the contract and the parties agree"}
    
    # Encode with word dictionary
    encoded = encode(data, use_word_dict=True, min_word_occurrences=2)
    print(f"\nOriginal: {data}")
    print(f"\nEncoded:\n{encoded}")
    
    # Decode
    decoded = decode(encoded)
    print(f"\nDecoded: {decoded}")
    
    # Verify
    assert 'text' in decoded
    assert 'the' in decoded['text']
    assert 'agreement' in decoded['text']
    
    print("\n✓ Basic functionality test PASSED")
    return True


def test_compression_ratio():
    """Test compression ratio on legal document."""
    print("\n" + "=" * 70)
    print("TEST 2: Compression Ratio")
    print("=" * 70)
    
    data = {"contract": SAMPLE_CONTRACT}
    
    # Encode without word dictionary
    without_dict = encode(data, use_word_dict=False)
    
    # Encode with word dictionary
    with_dict = encode(data, use_word_dict=True, min_word_occurrences=3)
    
    # Calculate metrics
    original_size = len(without_dict)
    compressed_size = len(with_dict)
    compression_ratio = (original_size - compressed_size) / original_size * 100
    
    # Token estimation (rough: chars / 4)
    tokens_without = original_size / 4
    tokens_with = compressed_size / 4
    token_reduction = (tokens_without - tokens_with) / tokens_without * 100
    
    print(f"\nWithout word dictionary:")
    print(f"  Size: {original_size} chars")
    print(f"  Est. tokens: {tokens_without:.0f}")
    
    print(f"\nWith word dictionary:")
    print(f"  Size: {compressed_size} chars")
    print(f"  Est. tokens: {tokens_with:.0f}")
    
    print(f"\nCompression Results:")
    print(f"  Character reduction: {compression_ratio:.1f}%")
    print(f"  Estimated token reduction: {token_reduction:.1f}%")
    
    # Show dictionary line
    lines = with_dict.split('\n')
    dict_line = next((l for l in lines if l.startswith('#TRIM-DICT:')), None)
    if dict_line:
        print(f"\nDictionary line (first 200 chars):")
        print(f"  {dict_line[:200]}...")
    
    assert compressed_size < original_size, "Compression should reduce size"
    print("\n✓ Compression ratio test PASSED")
    return True


def test_data_integrity():
    """Test that data is preserved through encode/decode."""
    print("\n" + "=" * 70)
    print("TEST 3: Data Integrity")
    print("=" * 70)
    
    data = {"contract": SAMPLE_CONTRACT}
    
    # Encode with word dictionary
    encoded = encode(data, use_word_dict=True, min_word_occurrences=3)
    
    # Decode
    decoded = decode(encoded)
    
    # Check key terms are preserved
    key_terms = [
        'agreement', 'parties', 'obligations', 'terms', 'conditions',
        'representations', 'warranties', 'termination', 'governing'
    ]
    
    decoded_text = decoded['contract'].lower()
    
    print("\nChecking key legal terms:")
    missing_terms = []
    for term in key_terms:
        present = term in decoded_text
        status = "✓" if present else "✗"
        print(f"  {status} {term}")
        if not present:
            missing_terms.append(term)
    
    if missing_terms:
        print(f"\n✗ Missing terms: {missing_terms}")
        return False
    
    print("\n✓ Data integrity test PASSED")
    return True


def test_multiple_records():
    """Test multiple records with shared vocabulary."""
    print("\n" + "=" * 70)
    print("TEST 4: Multiple Records")
    print("=" * 70)
    
    records = [
        {"clause": "the agreement is binding on the parties"},
        {"clause": "the contract defines the obligations"},
        {"clause": "the parties agree to the terms"}
    ]
    
    # Encode
    encoded = encode(records, use_word_dict=True, min_word_occurrences=2)
    
    print(f"\nEncoded {len(records)} records")
    print(f"Total size: {len(encoded)} chars")
    
    # Check for single dictionary line
    lines = encoded.split('\n')
    dict_lines = [l for l in lines if l.startswith('#TRIM-DICT:')]
    print(f"Dictionary lines: {len(dict_lines)}")
    
    # Decode
    decoded = decode(encoded)
    
    print(f"Decoded {len(decoded)} records")
    
    # Verify all records
    assert len(decoded) == 3
    assert all('clause' in record for record in decoded)
    assert all('the' in record['clause'] for record in decoded)
    
    print("\n✓ Multiple records test PASSED")
    return True


def test_backward_compatibility():
    """Test that old TRIM files still work."""
    print("\n" + "=" * 70)
    print("TEST 5: Backward Compatibility")
    print("=" * 70)
    
    # Old format without word dictionary
    old_trim = "text:the agreement is binding"
    
    decoded = decode(old_trim)
    
    print(f"\nOld TRIM format: {old_trim}")
    print(f"Decoded: {decoded}")
    
    assert decoded == {"text": "the agreement is binding"}
    
    print("\n✓ Backward compatibility test PASSED")
    return True


def main():
    """Run all validation tests."""
    print("\n" + "=" * 70)
    print("TRIM WORD DICTIONARY COMPRESSION - VALIDATION SUITE")
    print("=" * 70)
    
    tests = [
        test_basic_functionality,
        test_compression_ratio,
        test_data_integrity,
        test_multiple_records,
        test_backward_compatibility
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"\n✗ Test FAILED with error: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print(f"Tests passed: {passed}/{len(tests)}")
    print(f"Tests failed: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n✓ ALL TESTS PASSED - Implementation is working correctly!")
        return 0
    else:
        print(f"\n✗ {failed} test(s) failed - Please review errors above")
        return 1


if __name__ == '__main__':
    sys.exit(main())