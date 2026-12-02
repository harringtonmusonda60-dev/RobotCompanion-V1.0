from importlib import import_module
from typing import Any


def recognize(audio: Any) -> str:
    """Transcribe a recording locally using PocketSphinx."""
    try:
        sr = import_module("speech_recognition")
    except ModuleNotFoundError as exc:
        if exc.name == "speech_recognition":
            raise RuntimeError(
                "Offline transcription requires the SpeechRecognition package."
            ) from exc
        raise

    recognizer = sr.Recognizer()
    return recognizer.recognize_sphinx(audio)
