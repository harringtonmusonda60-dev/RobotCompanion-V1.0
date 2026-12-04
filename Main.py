import math
import importlib
import queue
import socket
import threading
import tkinter as tk
import typing
import Offlinevoice
import Onlinevoice
import Brain

try:
    sr: typing.Any = importlib.import_module("speech_recognition")
except ModuleNotFoundError:
    sr = None

# ==========================================
# PLUTO - Floating Robot Companion
# ==========================================

root = tk.Tk()
root.title("Pluto")
root.geometry("340x300")
root.resizable(False, False)
root.overrideredirect(True)
typing.cast(typing.Any, root).attributes("-topmost", True)

TRANSPARENT = "#20243A"
root.configure(bg=TRANSPARENT)

try:
    typing.cast(typing.Any, root).attributes("-transparentcolor", TRANSPARENT)
except tk.TclError:
    pass

canvas = tk.Canvas(root, width=340, height=300, bg=TRANSPARENT, highlightthickness=0)
canvas.pack()

WHITE = "#F8FAFC"
BLACK = "#080D19"
BLUE = "#42BFFF"
LIGHT_BLUE = "#A5E9FF"
RED = "#FF6B6B"
PINK = "#FF6FAE"

frame = 0
expression = "normal"
drag_x = 0
drag_y = 0
speech_results: queue.Queue[tuple[str, str]] = queue.Queue()
brain_requests: queue.Queue[str | None] = queue.Queue()
voice_messages: queue.Queue[str | None] = queue.Queue()
stop_listening = threading.Event()


def set_expression(name: str, duration_ms: int = 3000) -> None:
    """Change Pluto's face. Called only from Tkinter's main thread."""
    global expression
    expression = name
    if name != "normal":
        root.after(duration_ms, lambda: reset_expression(name))


def reset_expression(expected: str) -> None:
    global expression
    if expression == expected:
        expression = "normal"


def expression_for_text(text: str) -> str:
    text = text.lower().strip()
    if any(word in text for word in ("love you", "good boy", "cute", "great job")):
        return "heart"
    if any(word in text for word in ("error", "failed", "problem")):
        return "error"
    if text.endswith("?") or text.startswith(("what ", "why ", "how ", "where ", "when ", "who ")):
        return "confused"
    if any(word in text for word in ("hello", "hi ", "thanks", "thank you", "great", "well done")):
        return "happy"
    return "normal"


def draw_pluto() -> None:
    global frame
    canvas.delete("all")
    float_y = math.sin(frame / 15) * 7
    look_x = math.sin(frame / 45) * 4
    blinking = expression == "normal" and frame % 100 < 5
    eye_y = 132 + float_y

    # Shadow beneath Pluto; his head and side pieces stay white.
    canvas.create_oval(85, 245, 255, 270, fill="#111522", outline="")
    canvas.create_oval(55, 25 + float_y, 285, 250 + float_y,
                       fill=WHITE, outline="")
    canvas.create_oval(62, 120 + float_y, 80, 165 + float_y,
                       fill=WHITE, outline="")
    canvas.create_oval(260, 120 + float_y, 278, 165 + float_y,
                       fill=WHITE, outline="")
    canvas.create_oval(77, 65 + float_y, 263, 215 + float_y,
                       fill=BLACK, outline="#25364B", width=3)

    if expression in ("confused", "error", "heart"):
        symbol = {"confused": "?", "error": "!", "heart": "♥"}[expression]
        color = RED if expression == "error" else PINK if expression == "heart" else BLUE
        font = ("Segoe UI Symbol", 42, "bold")
        for x in (130, 210):
            canvas.create_text(x + look_x, eye_y, text=symbol, fill=color, font=font)
    else:
        eye_height = 15 if expression == "listening" else (3 if blinking else 23)
        eye_color = LIGHT_BLUE if expression == "listening" else BLUE
        for x in (130, 210):
            canvas.create_oval(x - 18 + look_x, eye_y - eye_height,
                               x + 18 + look_x, eye_y + eye_height,
                               fill=eye_color, outline="")
            if not blinking and expression != "listening":
                canvas.create_oval(x - 10 + look_x, eye_y - 14,
                                   x - 2 + look_x, eye_y - 6,
                                   fill=LIGHT_BLUE, outline="")
        if expression == "happy":
            typing.cast(typing.Any, canvas).create_arc(135, 155 + float_y, 205, 195 + float_y,
                                         start=200, extent=140, style=tk.ARC,
                                         outline=LIGHT_BLUE, width=4)

    canvas.create_text(170, 285, text="PLUTO", fill=WHITE, font=("Arial", 12, "bold"))
    frame += 1
    root.after(50, draw_pluto)


def speak(message: str) -> None:
    voice_messages.put(message)


def voice_worker() -> None:
    try:
        pyttsx3 = importlib.import_module("pyttsx3")
        voice = pyttsx3.init()
        voice.setProperty("rate", 165)
        voice.setProperty("volume", 1.0)
    except Exception as error:
        speech_results.put(("voice_error", str(error)))
        return

    while True:
        message = voice_messages.get()
        if message is None:
            break
        try:
            voice.say(message)
            voice.runAndWait()
        except Exception as error:
            speech_results.put(("voice_error", str(error)))


def internet_is_available() -> bool:
    try:
        connection = socket.create_connection(("www.google.com", 443), timeout=2)
        connection.close()
        return True
    except OSError:
        return False


def listen_for_pluto() -> None:
    """Listen locally for Pluto's name, then use online speech if available."""
    if sr is None:
        speech_results.put(("error", "speech_recognition is not installed"))
        return

    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as microphone:
            recognizer.adjust_for_ambient_noise(microphone, duration=1)
            while not stop_listening.is_set():
                try:
                    audio: typing.Any = recognizer.listen(
                        microphone, timeout=1, phrase_time_limit=8
                    )
                except sr.WaitTimeoutError:
                    continue

                # Local recognition detects the wake name, including offline.
                try:
                    local_text = Offlinevoice.recognize(audio)
                except sr.UnknownValueError:
                    continue
                except (sr.RequestError, ModuleNotFoundError) as error:
                    speech_results.put(("error", f"Offline recognition: {error}"))
                    continue

                if "pluto" not in local_text.lower():
                    continue

                speech_results.put(("listening", ""))
                text = local_text
                if internet_is_available():
                    try:
                        text = Onlinevoice.recognize(audio)
                    except Exception:
                        # Keep working with the local result if online service fails.
                        pass
                speech_results.put(("heard", text))
    except Exception as error:
        if not stop_listening.is_set():
            speech_results.put(("error", str(error)))


def brain_worker() -> None:
    while True:
        question = brain_requests.get()
        if question is None:
            break

        try:
            answer = Brain.reply(question)
            speech_results.put(("brain_answer", answer))
        except Exception as error:
            speech_results.put(("brain_error", str(error)))


def check_speech_results() -> None:
    try:
        while True:
            kind, message = speech_results.get_nowait()
            if kind == "listening":
                set_expression("listening", 6000)
            elif kind == "heard":
                question = message.lower().replace("pluto", "", 1).strip(" ,.!?")
                if question:
                    set_expression("listening", 30000)
                    brain_requests.put(question)
                else:
                    speak("Hello! What would you like to ask me?")
            elif kind == "brain_answer":
                set_expression(expression_for_text(message), 3000)
                speak(message)
            elif kind == "voice_error":
                print("Pluto voice error:", message)
                set_expression("error")
            elif kind == "brain_error":
                print("Pluto brain error:", message)
                set_expression("error")
                speak("Sorry, I couldn't answer that. Please try again.")   
            elif kind == "error":
                print("Pluto error:", message)
                set_expression("error")
            else:
                print("Pluto microphone error:", message)
                set_expression("error")
    except queue.Empty:
        pass
    root.after(100, check_speech_results)


def start_drag(event: tk.Event) -> None:
    global drag_x, drag_y
    drag_x, drag_y = event.x, event.y


def drag(event: tk.Event) -> None:
    root.geometry(f"+{root.winfo_x() + event.x - drag_x}+{root.winfo_y() + event.y - drag_y}")


def close_pluto() -> None:
    stop_listening.set()
    voice_messages.put(None)
    brain_requests.put(None)
    root.destroy()


menu = tk.Menu(root, tearoff=0)
menu.add_command(label="Hello Pluto!", command=lambda: speak("Wagwan! I am Pluto."))
menu.add_separator()
menu.add_command(label="Exit", command=close_pluto)


def show_menu(event: tk.Event) -> None:
    try:
        menu.tk_popup(event.x_root, event.y_root)
    finally:
        menu.grab_release()


canvas.bind("<Button-1>", start_drag)
canvas.bind("<B1-Motion>", drag)
canvas.bind("<Button-3>", show_menu)
root.bind("<Escape>", lambda event: close_pluto())
root.protocol("WM_DELETE_WINDOW", close_pluto)

draw_pluto()
threading.Thread(target=voice_worker, daemon=True, name="PlutoVoice").start()
threading.Thread(target=brain_worker, daemon=True, name="PlutoBrain").start()
threading.Thread(target=listen_for_pluto, daemon=True, name="PlutoMicrophone").start()
root.after(100, check_speech_results)
root.mainloop()
