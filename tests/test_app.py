# Tests of the home page.
# Run them from the project folder with: uv run pytest

# Path builds the path to a file. AppTest is a Streamlit tool that runs
# the application without a browser and lets us read what it displays.
from pathlib import Path

from streamlit.testing.v1 import AppTest

# Path to app.py: this file is in "tests", so we go up one folder.
APP_PATH = Path(__file__).parent.parent / "app.py"


# pytest runs every function whose name starts with "test_".
def test_home_page_is_displayed():
    # Run the application once, as if a visitor opened the page.
    app = AppTest.from_file(APP_PATH).run()

    # "assert" means "this must be true". If it is false, the test fails.
    # The page must not show any error.
    assert not app.exception

    # The main title must be the name of the project.
    assert app.title[0].value == "Verihand"
