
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
    blinking = frame % 100 < 5

    # Eye dimensions
    eye_height = 3 if blinking else 23

    # Shadow
    canvas.create_oval(
        85, 245,
        255, 270,
        fill="#111522",
        outline=""
    )

    # Subtle outer glow
    canvas.create_oval(
        45, 35 + float_y,
        295, 260 + float_y,
        fill="#657C9B",
        outline=""
    )

    # White outer head
    canvas.create_oval(
        55, 25 + float_y,
        285, 250 + float_y,
        fill=WHITE,
        outline=SILVER,
        width=3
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
    canvas.create_oval(
        105 + look_x,
        105 + float_y,
        155 + look_x,
        160 + float_y,
        outline="#174A6A",
        width=2
    )

    canvas.create_oval(
        185 + look_x,
        105 + float_y,
        235 + look_x,
        160 + float_y,
        outline="#174A6A",
        width=2
    )

    # Robot name
    canvas.create_text(
        170, 285,
        text="PLUTO",
        fill=WHITE,
        font=("Arial", 12, "bold")
    )

    frame += 1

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
                print("Pluto heard:", message)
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
