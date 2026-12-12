"""Pick which package the tests check.

    python -m unittest discover -s tests              # your code in exercises/
    QUANT_TARGET=solutions python -m unittest ...     # reference solutions
"""

import importlib
import os
from pathlib import Path

TARGET = os.environ.get("QUANT_TARGET", "exercises")
if TARGET not in ("exercises", "solutions"):
    raise RuntimeError("QUANT_TARGET must be 'exercises' or 'solutions'")

DATA = Path(__file__).resolve().parent.parent / "data"


def load(module_name: str):
    return importlib.import_module(f"{TARGET}.{module_name}")
