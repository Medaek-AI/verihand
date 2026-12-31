# Tests of the web interface.
# Run them from the project folder with: uv run pytest

from pathlib import Path

# AppTest runs a Streamlit application without a browser
# and gives access to the elements displayed on the page.
from streamlit.testing.v1 import AppTest

# Path to app.py: this file is in "tests", so we go up one folder.
APP_PATH = Path(__file__).parent.parent / "app.py"


# pytest runs every function whose name starts with "test_".
def test_home_page_is_displayed():
    # Run the application once, as if a visitor opened the page.
    app = AppTest.from_file(APP_PATH).run()

    # Streamlit shows Python errors on the page instead of stopping,
    # so we check explicitly that there are none.
    assert not app.exception
    assert app.title[0].value == "Verihand"
