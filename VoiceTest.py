import importlib

try:
	pyttsx3 = importlib.import_module("pyttsx3")
except ModuleNotFoundError as exc:
	if exc.name != "pyttsx3":
		raise
	raise SystemExit("Install the missing dependency with: python -m pip install pyttsx3") from exc


voice = pyttsx3.init()
voice.setProperty("rate", 165)
voice.setProperty("volume", 1.0)
voice.say("Wagwan! My name is Pluto. I'm happy to meet you.")
voice.runAndWait()
