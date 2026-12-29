# Main page of the Verihand web application.
# Start it from the project folder with: uv run streamlit run app.py

# Streamlit turns a simple Python script into a web page.
# "st" is the short name that everyone uses for it.
import streamlit as st

# Settings of the browser tab. This must be the first Streamlit command.
st.set_page_config(page_title="Verihand", page_icon="✍️")

# Big title at the top of the page.
st.title("Verihand")

# Normal text under the title.
# The interface starts in French; Arabic and English will come later.
st.write("Transcription de documents manuscrits, avec vérification humaine.")

# Blue box, to tell visitors that the application is not ready yet.
st.info("Projet en cours de construction.")
