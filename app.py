# Main page of the Verihand web application.
# Run it from the project folder with: uv run streamlit run app.py

import tomllib
from pathlib import Path

# Streamlit turns a simple Python script into a web page.
import streamlit as st

# Path to the French interface texts. "__file__" is this file (app.py), so we look
# for the "locales" folder next to it, wherever the application is started from.
TEXTS_PATH = Path(__file__).parent / "locales" / "fr.toml"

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
