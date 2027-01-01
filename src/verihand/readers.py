"""Readers: models that turn the image of one line into text.

All the readers are used in the same way: create one, then call "read" with the
path of an image. The rest of the project does not depend on a specific model.
"""

import torch  # Does the calculations, on the GPU if possible
from PIL import Image  # Opens pictures
from transformers import (
    AutoModelForImageTextToText,  # Loads the Qwen model, which reads the image
    AutoProcessor,  # Prepares the image for Qwen and decodes its answer
    TrOCRProcessor,  # Prepares the image for TrOCR and decodes its answer
    VisionEncoderDecoderModel,  # Loads the TrOCR model, which reads the image
)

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


class QwenReader:
    """Qwen3.5 4B: a general model for text and images, in many languages."""

    # Name of the model on Hugging Face (license: Apache 2.0).
    MODEL_NAME = "Qwen/Qwen3.5-4B"

    # Never edit a prompt that was already used: add PROMPT_V2 instead.
    # Otherwise, old and new results cannot be compared.
    PROMPT_V1 = (
        "Transcribe the handwritten text in this image exactly as it is written. "
        "Keep the mistakes. Do not correct, translate or explain anything. "
        "Answer with the text only."
    )

    def __init__(self):
        self.processor = AutoProcessor.from_pretrained(self.MODEL_NAME)

        # The first run downloads the files (about 9 GB) to ~/.cache/huggingface.
        # dtype="auto": keep the compact number format of the files (16 bits).
        self.model = AutoModelForImageTextToText.from_pretrained(
            self.MODEL_NAME, dtype="auto"
        ).to(DEVICE)

    def read(self, image_path):
        """Return the text that the model reads on the image of one line."""
        image = Image.open(image_path).convert("RGB")

        # This model works like a chat: we send a message with an image and a request.
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": self.PROMPT_V1},
                ],
            }
        ]

        # enable_thinking=False: answer directly, without a long reasoning first.
        inputs = self.processor.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
            enable_thinking=False,
        ).to(DEVICE)

        # do_sample=False: always keep the most likely token, with no random choice.
        # The same image therefore gives the same text.
        output = self.model.generate(**inputs, max_new_tokens=200, do_sample=False)

        # The output starts with our own message: keep only the answer.
        answer = output[0, inputs["input_ids"].shape[1] :]
        return self.processor.decode(answer, skip_special_tokens=True)
