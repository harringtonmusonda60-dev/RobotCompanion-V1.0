
from importlib import import_module

try:
    sr = import_module("speech_recognition")
except ImportError:
    sr = None


def recognize(speech: object) -> str:
    """Recognize speech using Google's online speech service."""
    if sr is None:
        raise ImportError(
            "The 'speech_recognition' module is not installed. "
            "Install it with 'pip install SpeechRecognition'."
        )
    recognizer = sr.Recognizer()
    return recognizer.recognize_google(speech, language="en-US")