# Tools to measure how well a model reads.

# unicodedata knows the details of every character (accents, Arabic letters...).
import unicodedata

# jiwer compares two texts and counts the differences (Levenshtein distance).
import jiwer


def normalize(text):
    """Remove the differences that nobody can see, so they are not counted."""
    # "é" can be stored as one character, or as "e" followed by an accent.
    # NFC gives the same form to both.
    text = unicodedata.normalize("NFC", text)

    # Remove the spaces at the start and at the end of the line.
    return text.strip()


def count_errors(expected, read):
    """Count the wrong, missing and extra characters in the text that was read."""
    result = jiwer.process_characters(normalize(expected), normalize(read))
    return result.substitutions + result.deletions + result.insertions


def character_error_rate(expected, read):
    """Return the share of wrong characters (CER): 0.11 means 11 %."""
    return count_errors(expected, read) / len(normalize(expected))
