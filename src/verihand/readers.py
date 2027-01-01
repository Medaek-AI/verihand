"""Readers: models that turn the image of one line into text.

All the readers are used in the same way: create one, then call "read" with the
path of an image. The rest of the project does not depend on a specific model.
"""

# torch does the calculations.
# Image opens pictures.
# TrOCRProcessor prepares the image and decodes the answer.
# VisionEncoderDecoderModel is the TrOCR model itself, which reads the image.
import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# Use the NVIDIA GPU ("cuda") if there is one, otherwise the CPU (slower).
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


class TrOCRReader:
    """French TrOCR: a small model, specialized in handwritten lines."""

    # Name of the model on Hugging Face (license: MIT).
    MODEL_NAME = "agomberto/trocr-large-handwritten-fr"

    def __init__(self):
        # The first run downloads the files (about 2 GB) to ~/.cache/huggingface.
        # The processor prepares the image for the model, then decodes its output.
        self.processor = TrOCRProcessor.from_pretrained(self.MODEL_NAME)

        # TrOCR has two parts: an encoder for the image and a decoder for the text.
        self.model = VisionEncoderDecoderModel.from_pretrained(self.MODEL_NAME).to(DEVICE)

    def read(self, image_path):
        """Return the text that the model reads on the image of one line."""
        # The model expects an RGB image (three color channels).
        image = Image.open(image_path).convert("RGB")

        # Convert the image into numbers, on the same device as the model.
        pixels = self.processor(images=image, return_tensors="pt").pixel_values.to(DEVICE)

        # The model generates the text token by token (a token is a piece of a word).
        tokens = self.model.generate(pixels)

        # Decode the tokens, without the special ones (such as "end of text").
        return self.processor.batch_decode(tokens, skip_special_tokens=True)[0]
