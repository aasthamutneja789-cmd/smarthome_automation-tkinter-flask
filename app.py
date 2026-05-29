from tkinter import *
from flask import Flask
import threading

# ------------------- Tkinter GUI -------------------
root = Tk()
root.title("Smart Home Control Panel")
root.geometry("400x650")
root.config(bg="#f0f0f0")

# ===================================================
# ================== LED SECTION ====================
# ===================================================

light_state = False

light_canvas = Canvas(root, width=100, height=100,
                      bg="#f0f0f0", highlightthickness=0)
light_canvas.pack(pady=10)

led = light_canvas.create_oval(20, 20, 80, 80, fill="gray")

def toggle_light():
    global light_state
    light_state = not light_state

    if light_state:
        light_canvas.itemconfig(led, fill="yellow")
        light_button.config(text="OFF", bg="red", fg="white")
    else:
        light_canvas.itemconfig(led, fill="gray")
        light_button.config(text="ON", bg="green", fg="white")

light_button = Button(root, text="ON",
                      command=toggle_light,
                      bg="green", fg="white", width=10)
light_button.pack(pady=5)

# ===================================================
# ================== FAN SECTION ====================
# ===================================================

fan_state = False
fan_speed = IntVar()
fan_speed.set(0)

temperature = IntVar()
temperature.set(25)

auto_mode = BooleanVar()
auto_mode.set(False)

fan_canvas = Canvas(root, width=100, height=100,
                    bg="#f0f0f0", highlightthickness=0)
fan_canvas.pack(pady=20)

fan_circle = fan_canvas.create_oval(20, 20, 80, 80, fill="#cccccc")

def update_fan_visual(speed):
    colors = {
        0: "#cccccc",
        1: "#b3e5fc",
        2: "#81d4fa",
        3: "#4fc3f7",
        4: "#29b6f6",
        5: "#03a9f4"
    }
    fan_canvas.itemconfig(fan_circle, fill=colors[speed])

def auto_control_fan():
    if auto_mode.get() and fan_state:

        temp = temperature.get()
        temp_label.config(text=f"Temperature: {temp}°C")

        if temp <= 25:
            speed = 0
        elif temp <= 30:
            speed = 2
        elif temp <= 35:
            speed = 3
        elif temp <= 40:
            speed = 4
        else:
            speed = 5

        fan_speed.set(speed)
        update_fan_visual(speed)
        fan_label.config(text=f"Fan Speed: {speed}")

def change_fan_speed(val):
    speed = int(float(val))
    fan_label.config(text=f"Fan Speed: {speed}")
    update_fan_visual(speed)
    auto_control_fan()

def toggle_fan():
    global fan_state
    fan_state = not fan_state

    if fan_state:
        fan_speed.set(3)
        update_fan_visual(3)
        fan_button.config(text="OFF", bg="red")
        fan_label.config(text="Fan Speed: 3")
    else:
        fan_speed.set(0)
        update_fan_visual(0)
        fan_button.config(text="ON", bg="green")
        fan_label.config(text="Fan Speed: 0")

fan_label = Label(root, text="Fan Speed: 0",
                  font=("Arial", 12), bg="#f0f0f0")
fan_label.pack()

fan_slider = Scale(root, from_=0, to=5,
                   orient=HORIZONTAL,
                   length=200,
                   variable=fan_speed,
                   command=change_fan_speed,
                   label="Regulator")
fan_slider.pack(pady=5)

fan_button = Button(root, text="ON",
                    command=toggle_fan,
                    bg="green", fg="white", width=10)
fan_button.pack(pady=5)

temp_label = Label(root, text="Temperature: 25°C",
                   font=("Arial", 12), bg="#f0f0f0")
temp_label.pack(pady=5)

temp_slider = Scale(root, from_=15, to=45,
                    orient=HORIZONTAL,
                    length=200,
                    variable=temperature,
                    label="Room Temperature (°C)",
                    command=lambda x: auto_control_fan())
temp_slider.pack(pady=5)

auto_check = Checkbutton(root,
                         text="Auto Temperature Control",
                         variable=auto_mode,
                         bg="#f0f0f0",
                         command=auto_control_fan)
auto_check.pack(pady=5)

# ===================================================
# ================== FLASK SERVER ===================
# ===================================================

app = Flask(__name__)

@app.route('/')
def home():
    return "Smart Home Server Running"

@app.route('/light/on')
def light_on_route():
    if not light_state:
        root.after(0, toggle_light)
    return "Light ON"

@app.route('/light/off')
def light_off_route():
    if light_state:
        root.after(0, toggle_light)
    return "Light OFF"

@app.route('/fan/on')
def fan_on_route():
    if not fan_state:
        root.after(0, toggle_fan)
    return "Fan ON"

@app.route('/fan/off')
def fan_off_route():
    if fan_state:
        root.after(0, toggle_fan)
    return "Fan OFF"

@app.route('/fan/<int:speed>')
def set_fan_speed_route(speed):
    if 0 <= speed <= 5:
        root.after(0, lambda: fan_speed.set(speed))
        root.after(0, lambda: change_fan_speed(speed))
        return f"Fan Speed Set To {speed}"
    else:
        return "Invalid Speed! Use 0 to 5."

def run_flask():
    app.run(host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False)

threading.Thread(target=run_flask, daemon=True).start()

# ================= START GUI =======================
root.mainloop()