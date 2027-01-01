# Verihand

Handwritten text recognition for French, Arabic and English, with human verification.

> **Status: early development.** The application only shows saved test readings for now.

## Why this project?

Models that read handwriting make mistakes, and these mistakes are hard to see:
a wrong word often looks correct in the sentence.

Verihand does not try to hide this problem. The goal is to:

- show the doubtful words next to the original image, so that a person can check them;
- measure how many mistakes were not detected.

## Run the application

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/),
a tool that installs Python and the libraries.

```bash
# Download the project
git clone https://github.com/Medaek-AI/verihand.git
cd verihand

# Install what is needed and start the application
uv run streamlit run app.py
```

Then open <http://localhost:8501> in your browser.

## Roadmap

- [ ] **v0.1**: French
- [ ] **v0.2**: Arabic
- [ ] **v0.3**: English
- [ ] **v0.4**: adapt a model to one person's handwriting
- [ ] **v1.0**: complete demo in the three languages

## Known limitations

- Some terminals, such as the one in VS Code, do not display Arabic correctly:
  the letters are separated and in the wrong direction. The text itself is correct.
  Read it in the web application, or in the files of `experiments/results`, instead.
