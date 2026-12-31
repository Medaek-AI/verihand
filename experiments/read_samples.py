# Evaluate a local model on the handwritten sample lines.
# Run it from the project root with:
# uv run --extra local python experiments/read_samples.py

import tomllib
from pathlib import Path

# torch does the calculations. Image opens pictures.
# TrOCRProcessor prepares the image and decodes the answer.
# VisionEncoderDecoderModel is the TrOCR model itself, which reads the image.
# rich displays colors in the terminal.
import huggingface_hub
import torch
import transformers
from PIL import Image
from rich.console import Console
from rich.text import Text
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# Our own code, from src/verihand/metrics.py.
from verihand.metrics import character_error_rate, count_errors, find_differences, normalize

# Name of the model on Hugging Face (license: MIT).
MODEL_NAME = "agomberto/trocr-large-handwritten-fr"

# Images to read. They are private, so they are not in the repository.
SAMPLES = Path("data/samples")

# What is really written on these images, and the language to read ("fr" or "ar").
TEXTS_PATH = Path("experiments/sample_texts.toml")
LANGUAGE = "fr"

# Use the NVIDIA GPU ("cuda") if there is one, otherwise the CPU (slower).
device = "cuda" if torch.cuda.is_available() else "cpu"

# Hide the warnings of the libraries, to keep the results readable.
# Real errors are still displayed.
huggingface_hub.logging.set_verbosity_error()
transformers.logging.set_verbosity_error()

# "highlight=False": only use the colors that we choose.
console = Console(highlight=False)

# Empty line between the command and the output.
console.print()

# Loading is slow, so it is done only once, before reading the lines.
# The first run downloads the files (about 2 GB) to ~/.cache/huggingface.

# The processor prepares the image for the model, then decodes its output.
processor = TrOCRProcessor.from_pretrained(MODEL_NAME)

# TrOCR has two parts: an encoder for the image and a decoder for the text.
model = VisionEncoderDecoderModel.from_pretrained(MODEL_NAME).to(device)


def read_line(image_path):
    """Return the text that the model reads on the image of one line."""
    # The model expects an RGB image (three color channels).
    image = Image.open(image_path).convert("RGB")

    # Convert the image into numbers, on the same device as the model.
    pixels = processor(images=image, return_tensors="pt").pixel_values.to(device)

    # The model generates the text token by token (a token is a piece of a word).
    tokens = model.generate(pixels)

    # Decode the tokens, without the special ones (such as "end of text").
    return processor.batch_decode(tokens, skip_special_tokens=True)[0]


def rate_color(rate):
    """Return a color for an error rate. The limits are arbitrary."""
    if rate < 0.05:
        return "green"
    if rate < 0.15:
        return "yellow"
    return "red"


def show_line(name, expected, read):
    """Display the two texts and highlight their differences."""
    expected = normalize(expected)
    read = normalize(read)
    expected_text = Text(expected)
    read_text = Text(read)

    # Green: what should have been read. Red: what was read instead.
    # Colored backgrounds, so that spaces are visible too.
    for expected_range, read_range in find_differences(expected, read):
        expected_text.stylize("black on green", *expected_range)
        read_text.stylize("white on red", *read_range)

    rate = character_error_rate(expected, read)
    console.print()
    console.print(Text(name, style="bold cyan"), Text(f"{rate:.0%}", style=rate_color(rate)))
    console.print(Text.assemble(("  expected  ", "dim"), expected_text))
    console.print(Text.assemble(("  read      ", "dim"), read_text))


# The right text of each line: {"fr_1": "Le rendez-vous...", "fr_2": ...}.
with open(TEXTS_PATH, "rb") as file:
    expected_texts = tomllib.load(file)[LANGUAGE]

# Totals for all the lines together.
total_errors = 0
total_characters = 0

for name, expected in expected_texts.items():
    read = read_line(SAMPLES / f"{name}.jpg")

    show_line(name, expected, read)

    total_errors += count_errors(expected, read)
    total_characters += len(normalize(expected))

# Global rate from the totals, not an average of the rates per line:
# otherwise, a short line would weigh as much as a long one.
rate = total_errors / total_characters
console.print()
console.rule("Total")
console.print(f"{total_errors} errors in {total_characters} characters")
console.print("Character error rate:", Text(f"{rate:.1%}", style=f"bold {rate_color(rate)}"))
console.print()
