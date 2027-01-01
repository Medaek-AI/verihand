"""Tools to display texts in the web interface."""

# escape replaces the characters that have a meaning in HTML, such as "<".
from html import escape


def highlight(text, ranges, color):
    """Return the text as HTML, with a colored background on some characters.

    Each range is a pair (start, end), as returned by "find_differences".
    """
    html = ""
    position = 0
    for start, end in ranges:
        html += escape(text[position:start])
        # An empty range has nothing to color: the character is in the other text.
        if start < end:
            html += f'<span style="background: {color}">{escape(text[start:end])}</span>'
        position = end
    return html + escape(text[position:])
