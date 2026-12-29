# Main page of the Verihand web application.
# Start it from the project folder with: uv run streamlit run app.py

# Tools included in Python, nothing to install:
# tomllib reads TOML files, Path builds the path to a file.
import tomllib
from pathlib import Path

# Streamlit turns a simple Python script into a web page.
# "st" is the short name that everyone uses for it.
import streamlit as st

# Path to the French texts. "__file__" is this file (app.py), so we look for
# the "locales" folder next to it, wherever the application is started from.
texts_path = Path(__file__).parent / "locales" / "fr.toml"

# Read the file. "rb" means "read as bytes": tomllib requires it.
# The result is a dictionary: texts["subtitle"] gives the sentence.
with open(texts_path, "rb") as file:
    texts = tomllib.load(file)

# Settings of the browser tab. This must be the first Streamlit command.
st.set_page_config(page_title="Verihand", page_icon="✍️")

# Big title at the top of the page.
st.title("Verihand")

# Normal text under the title.
st.write(texts["subtitle"])

# Blue box, to tell visitors that the application is not ready yet.
st.info(texts["under_construction"])
