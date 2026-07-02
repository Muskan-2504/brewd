"""Churn model artifact location + lazy loader.

joblib/lightgbm are imported only when the model is actually loaded, so the
API process starts without the ML dependencies present.
"""
from pathlib import Path
from typing import Any

MODEL_PATH = Path(__file__).parent / "model.joblib"


def load_model() -> Any:
    import joblib

    return joblib.load(MODEL_PATH)
