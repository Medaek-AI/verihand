# Main page of the Verihand web application.
# Run it from the project folder with: uv run streamlit run app.py

import json
import tomllib
from pathlib import Path

# Streamlit turns a simple Python script into a web page.
import streamlit as st

# Our own code, from the src/verihand folder.
from verihand.display import highlight
from verihand.metrics import find_differences, normalize

# Path to the French interface texts. "__file__" is this file (app.py), so we look
# for the "locales" folder next to it, wherever the application is started from.
TEXTS_PATH = Path(__file__).parent / "locales" / "fr.toml"

# Results saved by experiments/read_samples.py: one file per reader and language.
RESULTS = Path(__file__).parent / "experiments" / "results"

# Transparent colors, readable with both the light and the dark themes.
GREEN = "rgba(0, 170, 80, 0.45)"
RED = "rgba(230, 50, 50, 0.45)"

# tomllib only accepts files opened in binary mode ("rb").
# The result is a dictionary: texts["subtitle"] gives the sentence.
with open(TEXTS_PATH, "rb") as file:
    texts = tomllib.load(file)

# Title and icon of the browser tab.
st.set_page_config(page_title="Verihand", page_icon="✍️")

# Page header. The project name is the same in every language.
st.title("Verihand")

# Normal text under the title.
st.write(texts["subtitle"])

# Blue box, to tell visitors that the application is not ready yet.
st.info(texts["under_construction"])

st.header(texts["results_title"])

# List of the results, for example "qwen_fr". The choice is displayed as a menu.
names = sorted(path.stem for path in RESULTS.glob("*.json"))
name = st.selectbox(texts["results_choice"], names)

# "name" is empty when no result has been saved yet.
if name:
    results = json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))

    rate = results["errors"] / results["characters"]
    st.metric(texts["error_rate"], f"{rate:.1%}", help=results["model"])
    st.caption(texts["colors_help"])

    # Arabic is written from right to left ("rtl").
    direction = "rtl" if results["language"] == "ar" else "ltr"

    for line in results["lines"]:
        expected = normalize(line["expected"])
        read = normalize(line["read"])
        differences = find_differences(expected, read)
        expected_html = highlight(expected, [pair[0] for pair in differences], GREEN)
        read_html = highlight(read, [pair[1] for pair in differences], RED)

        # One box per line, with the two texts one above the other.
        with st.container(border=True):
            st.caption(line["name"])
            st.html(f'<div dir="{direction}">{expected_html}<br>{read_html}</div>')
