# Read several handwritten lines with a local model and count the errors.
# Run it from the project folder with:
# uv run --extra local python experiments/read_samples.py

# tomllib reads TOML files, Path builds the path to a file.
import tomllib
from pathlib import Path

# torch does the calculations. Image opens pictures.
# TrOCRProcessor prepares the image and decodes the answer.
# VisionEncoderDecoderModel is the TrOCR model itself, which reads the image.
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# Our own code, from src/verihand/metrics.py.
from verihand.metrics import character_error_rate, count_errors, normalize

# Name of the model on Hugging Face (license: MIT).
MODEL_NAME = "agomberto/trocr-large-handwritten-fr"

# Images to read. They are private, so they are not in the repository.
SAMPLES = Path("data/samples")

# What is really written on these images, and the language to read ("fr" or "ar").
TEXTS_PATH = Path("experiments/sample_texts.toml")
LANGUAGE = "fr"

# "cuda" is the NVIDIA graphics card. Without one, use the processor (slower).
device = "cuda" if torch.cuda.is_available() else "cpu"

# Loading is the slow part, so we do it once, before reading the lines.
# The first run downloads the files (about 2 GB) to ~/.cache/huggingface.

# The processor converts the image into numbers for the model,
# then converts the numbers returned by the model into text.
processor = TrOCRProcessor.from_pretrained(MODEL_NAME)

# ".to(device)" moves the model to the graphics card, if there is one.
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


# The right text of each line: {"fr_1": "Le rendez-vous...", "fr_2": ...}.
with open(TEXTS_PATH, "rb") as file:
    expected_texts = tomllib.load(file)[LANGUAGE]

# Totals for all the lines together.
total_errors = 0
total_characters = 0

for name, expected in expected_texts.items():
    read = read_line(SAMPLES / f"{name}.jpg")

    # ":.0%" displays 0.11 as "11%".
    print(f"\n{name}: {character_error_rate(expected, read):.0%} of wrong characters")
    print(f"  expected: {expected}")
    print(f"  read:     {read}")

    total_errors += count_errors(expected, read)
    total_characters += len(normalize(expected))

# Divide the totals: a long line must count more than a short one.
print(f"\nTotal: {total_errors} errors in {total_characters} characters")
print(f"Character error rate: {total_errors / total_characters:.1%}")
