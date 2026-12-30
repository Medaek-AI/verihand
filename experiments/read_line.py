# First experiment: read one line of French handwriting with a local model.
# Run it from the project folder with:
# uv run --extra local python experiments/read_line.py

# torch does the calculations. Image opens pictures.
# TrOCRProcessor prepares the image and decodes the answer.
# VisionEncoderDecoderModel is the TrOCR model itself, which reads the image.
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# Name of the model on Hugging Face (license: MIT).
MODEL_NAME = "agomberto/trocr-large-handwritten-fr"

# Image to read. It is private, so it is not on GitHub.
IMAGE_PATH = "data/samples/fr_1.jpg"

# "cuda" is the NVIDIA graphics card. Without one, use the processor (slower).
device = "cuda" if torch.cuda.is_available() else "cpu"

# The processor does two translations:
# image -> numbers before the model, then numbers -> text after it.
processor = TrOCRProcessor.from_pretrained(MODEL_NAME)

# The model itself. It is downloaded the first time (2.2 GB),
# then kept in ~/.cache/huggingface. ".to(device)" sends it to the graphics card.
model = VisionEncoderDecoderModel.from_pretrained(MODEL_NAME).to(device)

# Open the image. The model expects three colors: red, green and blue.
image = Image.open(IMAGE_PATH).convert("RGB")

# Image -> numbers, sent to the same device as the model.
pixels = processor(images=image, return_tensors="pt").pixel_values.to(device)

# The model writes the text piece by piece. Each piece is a number ("token").
tokens = model.generate(pixels)

# Numbers -> text. "Special tokens" are markers such as "end of sentence".
text = processor.batch_decode(tokens, skip_special_tokens=True)[0]

print(text)
