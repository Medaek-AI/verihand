# Tests of the display tools.

from verihand.display import highlight


def test_only_the_given_characters_are_highlighted():
    html = highlight("sixé", [(0, 1)], "red")
    assert html == '<span style="background: red">s</span>ixé'


def test_empty_range_displays_nothing():
    assert highlight("1430", [(2, 2)], "red") == "1430"


def test_html_characters_are_escaped():
    # The text comes from a model: it must never be executed as HTML.
    assert highlight("<b>", [], "red") == "&lt;b&gt;"
