import tkinter as tk
import math
# =======================================
# PLUTO - Floating Robot Companion
# Version 1.0
# =======================================

root = tk.Tk()
root.title("Pluto")
root.geometry("340x300")
root.resizable(False, False)

TRANSPARENT = "#20243A" # type: ignore

root.configure(bg=TRANSPARENT)
root.overrideredirect(True)
root.attributes("-transparentcolor", TRANSPARENT) # type: ignore
root.attributes("-topmost", True) # type: ignore

try:
    root.attributes("transparentcolor", TRANSPARENT) # type: ignore
except tk.TclError: # type: ignore
    pass

canvas = tk.Canvas(root, width=340, height=300, bg=TRANSPARENT, highlightthickness=0)
canvas.pack()

#Colors
WHITE = "#FFFFFF"
SILVER = "#C0C0C0"
BLACK = "#000000"
LIGHT_BLUE = "#ADD8E6"

frame = 0

#Dragging variables
drag_data = {"x": 0, "y": 0}


#=========================================
#DRAW OLUTO
#=========================================

def draw_pluto():
    global frame
    canvas.delete("all")
    
    # Floating movement
    float_y = math.sin(frame * 15) * 7 # type: ignore
    canvas.move("pluto", 0, float_y) # type: ignore

    #looking around movement
    look_x = math.sin(frame * 45) * 4 # type: ignore
    canvas.move("pluto", look_x, 0) # type: ignore

    #Blinking animations
    blinking = (frame // 30) % 60 < 5 # type: ignore

    #eye dimensions
    eye_width = 20 # type: ignore
    eye_height = 3 if blinking else 23 # type: ignore
    eye_y = 120 + float_y # type: ignore

    # shadow
    canvas.create_oval(85, 245 + float_y, 255, 270 + float_y, fill="#111522", outline=TRANSPARENT, tags="pluto")

    #Subtle outer glow
    canvas.create_oval(45, 35 + float_y, 220, 180 + float_y, fill="#657C9B", outline=TRANSPARENT, tags="pluto")

    #White outer head
    canvas.create_oval(55, 25 + float_y, 285, 250 + float_y, fill=WHITE, outline=SILVER, width=3, tags="pluto")
    
    #Side details
    canvas.create_oval(62, 120 + float_y, 80, 165 + float_y, fill=SILVER, outline=TRANSPARENT, tags="pluto")
    canvas.create_oval(260, 120 + float_y, 278, 165 + float_y, fill=SILVER, outline=TRANSPARENT, tags="pluto")

    #Black face Screen
    canvas.create_oval(77, 65 + float_y, 263, 215 + float_y, fill=BLACK, outline="#25364B", width=3, tags="pluto")

    #Eyes
    canvas.create_oval(
        112 + look_x, 
        eye_y - eye_height, 148 + look_x, eye_y + eye_height,
        fill=LIGHT_BLUE,
        outline=TRANSPARENT,
        tags="pluto",
    )
    canvas.create_oval(
        220 - eye_width / 2,
        120 + float_y - eye_height / 2,
        220 + eye_width / 2,
        120 + float_y + eye_height / 2,
        fill=LIGHT_BLUE,
        outline=TRANSPARENT,
        tags="pluto",
    )

    # Small eye highlights make the face feel animated even while blinking.
    if not blinking:
        canvas.create_oval(
            116 - eye_width / 2,
            115 + float_y,
            116 + eye_width / 2,
            119 + float_y,
            fill=WHITE,
            outline=WHITE,
            tags="pluto",
        )
        canvas.create_oval(
            216 - eye_width / 2,
            115 + float_y,
            216 + eye_width / 2,
            119 + float_y,
            fill=WHITE,
            outline=WHITE,
            tags="pluto",
        )

    #Eye Glow accents
    canvas.create_oval(
        105 + look_x,
        105 + float_y,
        155 + look_x,
        160 + float_y,
        fill=LIGHT_BLUE,
        outline=TRANSPARENT,
        width=0,
        tags="pluto",
    )

    canvas.create_oval(
        185 + look_x,
        105 + float_y,
        235 + look_x,
        160 + float_y,
        fill=LIGHT_BLUE,
        outline=TRANSPARENT,
        width=0,
        tags="pluto",
    )

    #Robot name
    canvas.create_text(170, 270 + float_y, text="Pluto", font=("Arial", 12, "bold"), fill=WHITE, tags="pluto")
    frame += 1

    #Refresh animation
    root.after(50, draw_pluto)

def start_drag(event: tk.Event):

    drag_data["x"] = event.x_root
    drag_data["y"] = event.y_root


def drag(event: tk.Event):

    dx = event.x_root - drag_data["x"]
    dy = event.y_root - drag_data["y"]
    x = root.winfo_x() + dx
    y = root.winfo_y() + dy
    root.geometry(f"+{x}+{y}")
    drag_data["x"] = event.x_root
    drag_data["y"] = event.y_root


pluto_menu = tk.Menu(root, tearoff=0)
pluto_menu.add_command(label="Hey Pluto", command=lambda: print("wagan, i'm Pluto!"))

pluto_menu.add_command(label="Exit", command=root.destroy)


def show_menu(event: tk.Event):
    pluto_menu.tk_popup(event.x_root, event.y_root)


def animate():
    global frame
    draw_pluto()
    frame += 1
    root.after(50, animate)


canvas.bind("<ButtonPress-1>", start_drag)
canvas.bind("<B1-Motion>", drag)
canvas.bind("<Button-3>", show_menu)

root.bind("<Escape>", lambda event: root.destroy())

animate()
root.mainloop()
