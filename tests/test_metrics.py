# Tests of the error counter. We already know the right answer for each example.

from verihand.metrics import character_error_rate, count_errors, find_differences


def test_identical_texts_have_no_error():
    assert count_errors("château", "château") == 0


def test_each_kind_of_error_counts_for_one():
    # Wrong character: "f" read as "s".
    assert count_errors("fixé", "sixé") == 1
    # Missing character: the "h" was not read.
    assert count_errors("14h30", "1430") == 1
    # Extra character: one "l" too many.
    assert count_errors("colis", "collis") == 1


def test_arabic_text_works_too():
    # Only the first letter changes (the dots are above instead of below).
    assert count_errors("يوم", "توم") == 1


def test_accents_stored_in_two_ways_are_equal():
    # "\u00e9" is "é" in one character, "e\u0301" is "e" followed by an accent.
    assert count_errors("\u00e9", "e\u0301") == 0


def test_error_rate_of_our_first_reading():
    expected = "Le rendez-vous est fixé au mardi 17 mars 2026 à 14h30."
    read = "le rendez-vaux est sixé au mardi 17 mars 2026 à 1430"

    # We counted 6 errors by hand, for 54 characters.
    assert count_errors(expected, read) == 6
    assert character_error_rate(expected, read) == 6 / 54


def test_differences_give_the_position_of_each_error():
    # Wrong character: the first one, in both texts.
    assert find_differences("fixé", "sixé") == [((0, 1), (0, 1))]
    # Missing character: "h" is at position 2, and nothing replaces it.
    assert find_differences("14h30", "1430") == [((2, 3), (2, 2))]
