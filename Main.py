
import tkinter as tk
import math
import queue
import socket
import threading
import importlib
from typing import Any, Callable, cast

import Offlinevoice as offline_voice
import Onlinevoice as online_voice

try:
    sr = importlib.import_module("speech_recognition")
except ModuleNotFoundError:
    sr = None

# ==========================================
# PLUTO - Floating Robot Companion
# Version 0.2
# ==========================================

root = tk.Tk()
root.title("Pluto")
root.geometry("340x300")
root.resizable(False, False)

TRANSPARENT = "#20243A"

root.configure(bg=TRANSPARENT)
root.overrideredirect(True)
root.attributes("-topmost", True) # type: ignore

try:
    root.attributes("-transparentcolor", TRANSPARENT)  # type: ignore[reportUnknownMemberType]
except tk.TclError:
    pass

canvas = tk.Canvas(
    root,
    width=340,
    height=300,
    bg=TRANSPARENT,
    highlightthickness=0
)
canvas.pack()

# Colours
WHITE = "#F8FAFC"
SILVER = "#DCE5EF"
BLACK = "#080D19"
BLUE = "#42BFFF"
LIGHT_BLUE = "#A5E9FF"

frame = 0

expression: str = "normal"

def set_expression(normal: str, duration: int = 3000) -> None:
    global expression
    expression = normal
    root.after(duration, lambda: reset_expression(normal))


def reset_expression(p: str) -> None:
    global expression
    if expression == p:
        expression = "normal"


def expression_for_normal(normal: str):
    text = normal.lower()

    if any(word in text for word in ("love you", "good boy", "cute", "great job")):
        return "heart"
    if any(word in text for word in ("error", "failed", "problem")):
        return "error"
    if "?" in text or text.startswith(("what", "why", "how", "where", "when", "who")):
        return "confused"
    if any(word in text for word in ("hello", "hi", "thanks", "thank you", "great")):
        return "happy"


    return "normal"

# Dragging variables
drag_x = 0
drag_y = 0


# ==========================================
# DRAW PLUTO
# ==========================================

def draw_pluto():

    global frame

    canvas.delete("all")

    # Floating movement
    float_y = math.sin(frame / 15) * 7

    # Looking around animation
    look_x = math.sin(frame / 45) * 4

    # Blinking animation
    blinking = expression == "normal" and frame % 100 < 5

    # Eye dimensions
    eye_height = 3 if blinking else 23

    # Shadow
    canvas.create_oval(
        85, 245,
        255, 270,
        fill="#111522",
        outline=""
    )

    # White outer head
    canvas.create_oval(
        55, 25 + float_y,
        285, 250 + float_y,
        fill=WHITE,
        outline="BLACK",
        width=50
    )

    # Side details
    canvas.create_oval(
        62, 120 + float_y,
        80, 165 + float_y,
        fill=SILVER,
        outline=""
    )

    canvas.create_oval(
        260, 120 + float_y,
        278, 165 + float_y,
        fill=SILVER,
        outline=""
    )

    # Black face screen
    canvas.create_oval(
        77, 65 + float_y,
        263, 215 + float_y,
        fill=BLACK,
        outline="#25364B",
        width=3
    )

    # Eye positions
    eye_y = 132 + float_y

    # Left animated eye
    canvas.create_oval(
        112 + look_x,
        eye_y - eye_height,
        148 + look_x,
        eye_y + eye_height,
        fill=BLUE,
        outline=""
    )

    # Right animated eye
    canvas.create_oval(
        192 + look_x,
        eye_y - eye_height,
        228 + look_x,
        eye_y + eye_height,
        fill=BLUE,
        outline=""
    )

    # Eye highlights
    if not blinking:

        canvas.create_oval(
            120 + look_x,
            eye_y - 14,
            130 + look_x,
            eye_y - 4,
            fill=LIGHT_BLUE,
            outline=""
        )

        canvas.create_oval(
            200 + look_x,
            eye_y - 14,
            210 + look_x,
            eye_y - 4,
            fill=LIGHT_BLUE,
            outline=""
        )

    # Eye glow accents
        eye_y = 132 + float_y

    if expression in ("confused", "error", "heart"):
        symbol = {
            "confused": "?",
            "error": "!",
            "heart": "♥"
        }[expression]

        color = "#FF6B6B" if expression == "error" else BLUE
        for x in (130, 210):
            canvas.create_text(
                x + look_x,
                eye_y,
                text=symbol,
                fill=color,
                font=("Arial", 42, "bold")
            )
    else:
        eye_height = 15 if expression == "listening" else (3 if blinking else 23)

        for x in (130, 210):
            canvas.create_oval(
                x - 18 + look_x,
                eye_y - eye_height,
                x + 18 + look_x,
                eye_y + eye_height,
                fill=LIGHT_BLUE if expression == "listening" else BLUE,
                outline=""
            )

        if expression == "happy":
            canvas.create_arc(  # type: ignore[reportUnknownMemberType]
                135, 155 + float_y,
                205, 195 + float_y,
                start=200,
                extent=140,
                style=tk.ARC,
                outline=LIGHT_BLUE,
                width=4
            )
    # Refresh animation
    root.after(50, draw_pluto)


# ==========================================
# MOVE PLUTO AROUND THE DESKTOP
# ==========================================

def start_drag(event: tk.Event) -> None:

    global drag_x, drag_y

    drag_x = event.x
    drag_y = event.y


def drag(event: tk.Event) -> None:

    x = root.winfo_x() + event.x - drag_x
    y = root.winfo_y() + event.y - drag_y

    root.geometry(f"+{x}+{y}")


# ==========================================
# RIGHT CLICK MENU
# ==========================================

menu = tk.Menu(root, tearoff=0)

menu.add_command(
    label="Hello Pluto!",
    command=lambda: voice_messages.put("wagwan! I am Pluto.")
)

menu.add_separator()

menu.add_command(
    label="Exit",
    command=root.destroy
)


def show_menu(event: tk.Event) -> None:

    menu.tk_popup(event.x_root, event.y_root)


canvas.bind("<Button-1>", start_drag)
canvas.bind("<B1-Motion>", drag)
canvas.bind("<Button-3>", show_menu)

root.bind("<Escape>", lambda event: root.destroy())


# ==========================================
# START PLUTO
# ==========================================

draw_pluto()
speech_results: queue.Queue[tuple[str, str]] = queue.Queue()


def internet_is_available():
    """Return True when a connection to Google's website can be made."""
    try:
        connection = socket.create_connection(("www.google.com", 443), timeout=2)
        connection.close()
        return True
    except OSError:
        return False


def listen_for_pluto():
    """Keep listening locally for Pluto's name, then recognize the phrase."""
    if sr is None:
        speech_results.put(("error", "speech_recognition is not installed"))
        return

    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as microphone:
            recognizer.adjust_for_ambient_noise(microphone, duration=1)

            while True:
                try:
                    audio = recognizer.listen(
                        microphone,
                        timeout=1,
                        phrase_time_limit=6
                    )
                except sr.WaitTimeoutError:
                    continue

                # Always check locally first so Pluto can hear his name offline.
                try:
                    local_text: str = str(getattr(offline_voice, "recognize")(audio))
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as error:
                    speech_results.put(("error", f"Offline recognition error: {error}"))
                    continue

                # Ignore nearby speech unless the local engine heard "Pluto".
                if "pluto" not in local_text.lower():
                    continue

                # If connected, try the online result. Fall back to local speech
                # if the service fails after the connection check.
                if internet_is_available():
                    try:
                        recognize_online = cast(
                            Callable[[Any], Any],
                            getattr(online_voice, "recognize")
                        )
                        text: str = str(recognize_online(audio))
                    except (sr.UnknownValueError, sr.RequestError, OSError):
                        text = local_text
                else:
                    text = local_text

                speech_results.put(("heard", text))

    except Exception as error:
        speech_results.put(("error", str(error)))


def check_speech_results():
    """Read worker results on Tkinter's main thread."""
    try:
        while True:
            kind, message = speech_results.get_nowait()

            if kind == "heard":
                print("Pluto heard:", listen_for_pluto)
                set_expression("listening")
                
                # Next step: connect message to Pluto's expression states here.
                words = message.lower().replace("pluto", "", 1).strip(" ,.!?")

                if words:
                    voice_messages.put(f"I heard you say {words}.")
                else:
                    voice_messages.put("Hello! I'm listening.")
            else:
                print("Pluto microphone error:", message)

    except queue.Empty:
        pass

    root.after(100, check_speech_results)

threading.Thread(target=listen_for_pluto, daemon=True).start()
root.after(100, check_speech_results)

voice_messages: queue.Queue[str | None] = queue.Queue()


def pluto_voice_worker():
    voice: Any = importlib.import_module("pyttsx3").init()
    voice.setProperty("rate", 165)
    voice.setProperty("volume", 1.0)

    while True:
        message = voice_messages.get()

        if message is None:
            break

        voice.say(message)
        voice.runAndWait()


threading.Thread(target=pluto_voice_worker, daemon=True).start()

root.mainloop()
