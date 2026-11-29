
import importlib

try:
    pyttsx3 = importlib.import_module("pyttsx3")
except ModuleNotFoundError:
    raise SystemExit(
        'The "pyttsx3" package is missing. Install it with: '
        'python -m pip install pyttsx3'
    )

# Create Pluto's voice engine
pluto_voice = pyttsx3.init()

# Set speaking speed
pluto_voice.setProperty("rate", 165)

# Set voice volume
pluto_voice.setProperty("volume", 1.0)

# Make Pluto speak
pluto_voice.say("wagwan bro! My name is Pluto. I am happy to meet you.")

# Play the speech
pluto_voice.runAndWait()
