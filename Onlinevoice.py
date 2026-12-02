import importlib
from typing import Any, Callable, Protocol, cast


class _Recognizer(Protocol):
    def recognize_google(self, audio: Any, *, language: str) -> str: ...


def recognize(audio: Any) -> str:
    """Transcribe a recording using Google's online speech service."""
    try:
        sr = importlib.import_module("speech_recognition")
    except ModuleNotFoundError as exc:
        if exc.name != "speech_recognition":
            raise
        raise RuntimeError(
            "SpeechRecognition is required; install it with: "
            "python -m pip install SpeechRecognition"
        ) from exc

    recognizer_factory = cast(Callable[[], _Recognizer], getattr(sr, "Recognizer"))
    recognizer = recognizer_factory()
    return recognizer.recognize_google(audio, language="en-US")
