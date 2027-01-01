# Evaluate a local model on the handwritten sample lines.
# Run it from the project root with the name of a reader, for example:
# uv run --extra local python experiments/read_samples.py qwen
# uv run --extra local python experiments/read_samples.py qwen --language ar

import argparse
import json
import tomllib
from datetime import datetime
from pathlib import Path

# rich displays colors in the terminal.
import huggingface_hub
import transformers
from rich.console import Console
from rich.text import Text

# Our own code, from the src/verihand folder.
from verihand.metrics import character_error_rate, count_errors, find_differences, normalize
from verihand.readers import QwenReader, TrOCRReader

# Name of each reader in the command line.
READERS = {"trocr": TrOCRReader, "qwen": QwenReader}
# Images to read. They are private, so they are not in the repository.
SAMPLES = Path("data/samples")
# What is really written on these images.
TEXTS_PATH = Path("experiments/sample_texts.toml")
# Results: one file per reader and language, kept in the repository.
RESULTS = Path("experiments/results")
# Logs: a copy of what the terminal displays, kept only on this computer.
LOGS = Path("logs")

# Read the command line. argparse also checks the values and writes the --help page.
parser = argparse.ArgumentParser()
parser.add_argument("reader", choices=READERS)
parser.add_argument("--language", choices=["fr", "ar"], default="fr")
parser.add_argument("--force", action="store_true", help="replace the saved results")
options = parser.parse_args()

# Our local readers never choose words at random (do_sample=False), so the same image
# gives the same text. If the results are saved, stop here, unless --force is used.
results_path = RESULTS / f"{options.reader}_{options.language}.json"
if results_path.exists() and not options.force:
    parser.exit(message=f"Already saved in {results_path}. Use --force to read again.\n")

# Hide the warnings of the libraries, to keep the results readable.
# Real errors are still displayed.
huggingface_hub.logging.set_verbosity_error()
transformers.logging.set_verbosity_error()

# "highlight=False": only use the colors that we choose.
# "record=True": remember what is displayed, to save it in the log file.
console = Console(highlight=False, record=True)
# Empty line between the command and the output.
console.print()

# Loading is slow, so it is done only once, before reading the lines.
reader = READERS[options.reader]()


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
    expected_texts = tomllib.load(file)[options.language]

# Totals for all the lines together.
total_errors = 0
total_characters = 0
# Details of each line, for the results file.
lines = []

for name, expected in expected_texts.items():
    read = reader.read(SAMPLES / f"{name}.jpg")

    show_line(name, expected, read)

    total_errors += count_errors(expected, read)
    total_characters += len(normalize(expected))
    lines.append({"name": name, "expected": expected, "read": read})

# Global rate from the totals, not an average of the rates per line:
# otherwise, a short line would weigh as much as a long one.
rate = total_errors / total_characters
console.print()
console.rule("Total")
console.print(f"{total_errors} errors in {total_characters} characters")
console.print("Character error rate:", Text(f"{rate:.1%}", style=f"bold {rate_color(rate)}"))

# Save the results, to compare them later or to display them in the application.
now = datetime.now()
results = {
    "reader": options.reader,
    "model": reader.MODEL_NAME,
    "language": options.language,
    "date": f"{now:%Y-%m-%d}",
    "errors": total_errors,
    "characters": total_characters,
    "lines": lines,
}
RESULTS.mkdir(parents=True, exist_ok=True)
# ensure_ascii=False: write "é" and Arabic letters as they are, not as codes.
results_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
console.print(f"Results saved in {results_path}")
console.print()

# Save a copy of the terminal. The date in the name keeps the previous logs.
LOGS.mkdir(exist_ok=True)
console.save_text(LOGS / f"{now:%Y-%m-%d_%H-%M-%S}_{options.reader}_{options.language}.txt")
