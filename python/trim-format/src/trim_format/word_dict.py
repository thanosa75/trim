"""
TRIM Format Word Dictionary Module

Provides word-level value compression for TRIM format using semantic abbreviations.
Implements frequency analysis, abbreviation generation, and text encoding/decoding.
"""

import re
from typing import Any, Dict, List, Tuple


def analyze_word_frequency(
    json_obj: Any,
    min_occurrences: int = 5
) -> List[Tuple[str, int]]:
    """
    Analyze word frequency in all text values within a JSON object.
    
    Recursively scans all string values, tokenizes them, and counts word occurrences.
    Only returns words that appear at least min_occurrences times.
    Results are sorted by impact (frequency × word_length) to prioritize high-value words.
    
    Args:
        json_obj: Python object (dict, list, or primitive) to analyze
        min_occurrences: Minimum number of times a word must appear (default: 5)
        
    Returns:
        List of (word, frequency) tuples sorted by impact (frequency × length)
        
    Examples:
        >>> analyze_word_frequency({"text": "the agreement is the contract"}, min_occurrences=2)
        [('the', 2), ('agreement', 1), ('contract', 1)]
    """
    word_counts: Dict[str, int] = {}
    
    def extract_words(obj: Any) -> None:
        """Recursively extract words from object."""
        if isinstance(obj, str):
            # Tokenize: extract words (alphanumeric sequences)
            words = re.findall(r'\b\w+\b', obj.lower())
            for word in words:
                # Skip very short words (1-2 chars) and numbers
                if len(word) > 2 and not word.isdigit():
                    word_counts[word] = word_counts.get(word, 0) + 1
        elif isinstance(obj, dict):
            for value in obj.values():
                extract_words(value)
        elif isinstance(obj, list):
            for item in obj:
                extract_words(item)
    
    extract_words(json_obj)
    
    # Filter by min_occurrences and sort by impact (frequency × length)
    high_freq = {w: c for w, c in word_counts.items() if c >= min_occurrences}
    return sorted(high_freq.items(), key=lambda x: x[1] * len(x[0]), reverse=True)


def generate_abbreviations(
    word_freq_list: List[Tuple[str, int]],
    max_words: int = 200
) -> Dict[str, str]:
    """
    Generate unique semantic abbreviations for a list of words.
    
    Dynamically generates meaningful abbreviations for all words based on document content.
    All abbreviations end with underscore for clarity.
    Handles collisions by appending numeric suffixes.
    
    Only includes words where compression provides net benefit:
    - Dictionary entry cost: len(word) + len(abbrev) + 2 (for "word:abbrev;")
    - Savings per use: len(word) - len(abbrev)
    - Net benefit: (frequency * savings) - dictionary_cost > 0
    
    Args:
        word_freq_list: List of (word, frequency) tuples from analyze_word_frequency
        max_words: Maximum number of words to abbreviate (default: 200)
        
    Returns:
        Dictionary mapping words to their abbreviations
        
    Examples:
        >>> generate_abbreviations([('agreement', 6), ('contract', 5)])
        {'agreement': 'agrmt_', 'contract': 'cntrct_'}
    """
    word_dict: Dict[str, str] = {}
    used_abbrevs: set = set()
    
    # Process words and calculate cost/benefit
    candidates = []
    for word, freq in word_freq_list[:max_words]:
        # Generate abbreviation dynamically
        abbrev = _generate_abbrev(word)
        
        # Calculate cost/benefit
        # Dictionary entry cost: "word:abbrev;" = len(word) + 1 + len(abbrev) + 1
        dict_cost = len(word) + len(abbrev) + 2
        # Savings per use (can be negative for short words)
        savings_per_use = len(word) - len(abbrev)
        # Total savings: (frequency * savings_per_use) - dict_cost
        total_savings = (freq * savings_per_use) - dict_cost
        
        # Only include words with positive net benefit
        if total_savings > 0:
            candidates.append((word, abbrev, total_savings))
    
    # Sort by benefit and take top candidates
    candidates.sort(key=lambda x: x[2], reverse=True)
    
    for word, abbrev, _ in candidates:
        # Ensure uniqueness
        original_abbrev = abbrev
        counter = 2
        while abbrev in used_abbrevs:
            # Remove trailing underscore if present, add counter, add underscore back
            base = original_abbrev.rstrip('_')
            abbrev = f"{base}{counter}_"
            counter += 1
        
        word_dict[word] = abbrev
        used_abbrevs.add(abbrev)
    
    return word_dict


def _generate_abbrev(word: str) -> str:
    """
    Generate a semantic abbreviation for a word.
    
    Rules:
    1. Remove vowels (except first letter)
    2. Keep first 4-5 consonants
    3. Add underscore suffix
    4. Fallback: first 3-4 chars + underscore
    
    Args:
        word: Word to abbreviate
        
    Returns:
        Generated abbreviation with underscore suffix
    """
    if len(word) <= 3:
        return word + '_'
    
    # Try consonant-based abbreviation
    vowels = set('aeiou')
    chars = [word[0]]  # Always keep first letter
    
    for char in word[1:]:
        if char not in vowels:
            chars.append(char)
    
    abbrev = ''.join(chars)
    
    # Limit length
    if len(abbrev) > 5:
        abbrev = abbrev[:5]
    elif len(abbrev) < 3:
        # Fallback: use first 3-4 chars
        abbrev = word[:4]
    
    return abbrev + '_'


def encode_text_with_word_dict(text: str, word_dict: Dict[str, str]) -> str:
    """
    Encode text by replacing words with their abbreviations.
    
    Converts text to lowercase and replaces whole words (using word boundaries)
    with their abbreviations from the word dictionary. Preserves punctuation
    and spacing.
    
    Args:
        text: Original text to encode
        word_dict: Dictionary mapping words to abbreviations
        
    Returns:
        Encoded text with abbreviated words
        
    Examples:
        >>> encode_text_with_word_dict("The agreement is binding", {"the": "the_", "agreement": "agmt"})
        'the_ agmt is binding'
    """
    if not text or not word_dict:
        return text.lower() if text else text
    
    # Lowercase entire text
    text = text.lower()
    
    # Sort words by length (longest first) to avoid partial matches
    sorted_words = sorted(word_dict.keys(), key=len, reverse=True)
    
    for word in sorted_words:
        abbrev = word_dict[word]
        # Use word boundary regex for whole word matching
        pattern = r'\b' + re.escape(word) + r'\b'
        text = re.sub(pattern, abbrev, text)
    
    return text


def decode_text_with_word_dict(text: str, word_dict: Dict[str, str]) -> str:
    """
    Decode text by expanding abbreviations back to original words.
    
    Replaces abbreviated words (identified by underscore suffix) with their
    original forms from the word dictionary.
    
    Args:
        text: Encoded text with abbreviations
        word_dict: Dictionary mapping words to abbreviations
        
    Returns:
        Decoded text with expanded words (lowercase)
        
    Examples:
        >>> decode_text_with_word_dict("the_ agmt is binding", {"the": "the_", "agreement": "agmt"})
        'the agreement is binding'
    """
    if not text or not word_dict:
        return text
    
    # Reverse dictionary: abbrev → word
    reverse_dict = {v: k for k, v in word_dict.items()}
    
    # Sort abbreviations by length (longest first) to avoid partial matches
    sorted_abbrevs = sorted(reverse_dict.keys(), key=len, reverse=True)
    
    for abbrev in sorted_abbrevs:
        word = reverse_dict[abbrev]
        # Replace abbreviations with original words
        pattern = r'\b' + re.escape(abbrev) + r'\b'
        text = re.sub(pattern, word, text)
    
    return text


def format_word_dict_line(word_dict: Dict[str, str]) -> str:
    """
    Format word dictionary as a string for the TRIM dictionary line.
    
    Format: word1:abbrev1;word2:abbrev2;word3:abbrev3
    
    Args:
        word_dict: Dictionary mapping words to abbreviations
        
    Returns:
        Formatted string for dictionary line (without $ prefix)
        
    Examples:
        >>> format_word_dict_line({"the": "the_", "agreement": "agmt"})
        'the:the_;agreement:agmt'
    """
    if not word_dict:
        return ""
    
    mappings = [f"{word}:{abbrev}" for word, abbrev in word_dict.items()]
    return ';'.join(mappings)


def parse_word_dict_line(dict_str: str) -> Dict[str, str]:
    """
    Parse word dictionary string from TRIM dictionary line.
    
    Format: word1:abbrev1;word2:abbrev2;word3:abbrev3
    
    Args:
        dict_str: Dictionary string (after $ separator)
        
    Returns:
        Dictionary mapping words to abbreviations
        
    Examples:
        >>> parse_word_dict_line('the:the_;agreement:agmt')
        {'the': 'the_', 'agreement': 'agmt'}
    """
    word_dict: Dict[str, str] = {}
    
    if not dict_str or not dict_str.strip():
        return word_dict
    
    for mapping in dict_str.split(';'):
        mapping = mapping.strip()
        if not mapping:
            continue
        
        if ':' not in mapping:
            continue  # Skip invalid mappings
        
        parts = mapping.split(':', 1)
        if len(parts) != 2:
            continue
        
        word, abbrev = parts
        word = word.strip()
        abbrev = abbrev.strip()
        
        if word and abbrev:
            word_dict[word] = abbrev
    
    return word_dict