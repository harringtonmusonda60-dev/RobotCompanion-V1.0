import importlib
from typing import Any


def recognize(audio: Any):
    """Recognize audio locally on this computer."""
    try:
        sr = importlib.import_module("speech_recognition")
    except ModuleNotFoundError as exc:
        if exc.name != "speech_recognition":
            raise
        raise RuntimeError(
            "Offline recognition requires the SpeechRecognition package."
        ) from exc

    recognizer = sr.Recognizer()
    return recognizer.recognize_sphinx(audio)