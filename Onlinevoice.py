import speech_recognition as sr


def recognize(audio):
    """Recognize audio using Google's online speech service."""
    recognizer = sr.Recognizer()
    return recognizer.recognize_google(audio, language="en-US")