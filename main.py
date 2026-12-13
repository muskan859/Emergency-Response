
import tkinter as tk
from tkinter import messagebox, ttk

from AI.ai_analyzer import analyze_with_ai
from logic.decision_engine import make_decision
from logic.route_finder import find_safe_route
from logic.view_map import show_campus_map

import mysql.connector
import importlib
import time

try:
    serial = importlib.import_module("serial")
except ImportError:
    serial = None



# -----------------------------------------
# Arduino LED Control
# -----------------------------------------

ARDUINO_PORT = "COM3"
ARDUINO_BAUD_RATE = 9600
arduino = None

# Garden is intentionally excluded because no Garden LED is installed.
ARDUINO_BUILDINGS = [
    "LIBRARY",
    "MAIN_HALL",
    "CLASSROOM",
    "FIRST_AID",
    "LAB"
]


def connect_arduino():
    global arduino

    if serial is None:
        arduino = None
        print("PySerial is not installed. Arduino support is unavailable.")
        return

    try:
        arduino = serial.Serial(
            ARDUINO_PORT,
            ARDUINO_BAUD_RATE,
            timeout=1
        )
        time.sleep(2)
        print("Arduino connected successfully on", ARDUINO_PORT)

    except serial.SerialException as error:
        arduino = None
        print("Arduino connection error:", error)


def send_led_status(emergency_location, priority):
    if arduino is None:
        print("Arduino is not connected. LED/buzzer status was not sent.")
        return

    emergency_location = str(emergency_location).strip().upper()
    priority = str(priority).strip().upper()

    # For a building emergency: that building RED, all other
    # installed buildings GREEN.
    if emergency_location in ARDUINO_BUILDINGS:
        safe_buildings = [
            building for building in ARDUINO_BUILDINGS
            if building != emergency_location
        ]

    # There are no physical LEDs at MAIN_GATE or BACK_GATE.
    # All installed buildings show GREEN; no building is falsely RED.
    elif emergency_location in ["MAIN_GATE", "BACK_GATE"]:
        safe_buildings = ARDUINO_BUILDINGS
        emergency_location = "NONE"

    else:
        print("Unknown LED location:", emergency_location)
        return

    # Arduino sketch expects:
    # SHOW:EMERGENCY_LOCATION|SAFE_BUILDINGS|PRIORITY
    command = (
        "SHOW:"
        + emergency_location
        + "|"
        + ",".join(safe_buildings)
        + "|"
        + priority
        + "\n"
    )

    try:
        arduino.write(command.encode("utf-8"))
        arduino.flush()
        print("Arduino command sent:", command.strip())

    except (serial.SerialException, OSError) as error:
        print("Arduino LED/buzzer update error:", error)


def close_arduino():
    global arduino

    if arduino is not None and arduino.is_open:
        try:
            arduino.write(b"OFF\n")
            arduino.flush()
            arduino.close()
            print("Arduino connection closed.")

        except serial.SerialException as error:
            print("Arduino close error:", error)


# -----------------------------------------
# Save Emergency in MySQL
# -----------------------------------------

def save_emergency(emergency_type, location, priority, action):

    connection = None
    cursor = None

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="muskan",
            database="safe_campus"
        )

        cursor = connection.cursor()

        query = """
        INSERT INTO emergency_records
        (emergency_type, location, priority, recommended_action)
        VALUES (%s, %s, %s, %s)
        """

        values = (emergency_type, location, priority, action)

        cursor.execute(query, values)
        connection.commit()

        print("Emergency record saved successfully!")

    except mysql.connector.Error as error:
        print("MySQL Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# -----------------------------------------
# Save Unrecognized Problem
# -----------------------------------------

def save_unrecognized_report(problem_description):

    connection = None
    cursor = None

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="muskan",
            database="safe_campus"
        )

        cursor = connection.cursor()

        query = """
        INSERT INTO unrecognized_reports
        (problem_description)
        VALUES (%s)
        """

        values = (problem_description,)

        cursor.execute(query, values)
        connection.commit()

        print("Problem saved successfully!")

        return True

    except mysql.connector.Error as error:
        print("MySQL Error:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


# -----------------------------------------
# Analyze Emergency
# -----------------------------------------

def analyze_emergency():

    user_text = emergency_input.get("1.0", tk.END).strip()

    if not user_text:
        messagebox.showwarning(
            "Input Required",
            "Please describe the emergency."
        )
        return

    # -----------------------------------------
    # AI Analyzer
    # -----------------------------------------

    ai_result = analyze_with_ai(user_text)

    emergency_type = ai_result["emergency_type"]
    location = ai_result["location"]
    priority = ai_result["priority"]
    situation = ai_result["situation"]

    # -----------------------------------------
    # Unknown Emergency
    # -----------------------------------------

    if emergency_type == "Unknown":

        saved = save_unrecognized_report(user_text)

        result_box.delete("1.0", tk.END)

        if saved:

            result_box.insert(
                tk.END,
                "Problem Reported Successfully!\n\n"
                "Your problem has been saved in our database.\n"
                "Status: Pending\n\n"
                "The report is saved for staff review."
            )

            messagebox.showinfo(
                "Problem Reported",
                "Your problem has been saved successfully!"
            )

        else:

            result_box.insert(
                tk.END,
                "Problem could not be saved.\n"
                "Please try again later."
            )

            messagebox.showerror(
                "Report Failed",
                "Your problem could not be saved.\n"
                "Please try again later."
            )

        return

    # -----------------------------------------
    # Decision Engine
    # -----------------------------------------

    decision = make_decision(
        emergency_type,
        location
    )

    # Update physical LEDs for every recognized emergency.
    send_led_status(decision["location"], priority)


    # -----------------------------------------
    # Dynamic Safe Route Calculation
    # -----------------------------------------

    student_location = current_location.get()

    blocked_roads = []
    route = None

    # Get selected blocked road

    selected_block = blocked_road.get()

    if selected_block != "None":

        road_parts = selected_block.split(" - ")

        blocked_roads.append(
            frozenset(road_parts)
        )

    # Emergencies requiring evacuation

    evacuation_emergencies = [
        "Fire",
        "Flood",
        "Electrical Emergency",
        "Blocked Route",
        "Crowd Emergency",
        "Safety Hazard"
    ]

    # IMPORTANT:
    # Route calculation is outside the blocked-road condition.
    # Therefore, route will also work when blocked road is None.

    valid_locations = [
        "MAIN_GATE",
        "BACK_GATE",
        "LAB",
        "CLASSROOM",
        "LIBRARY",
        "MAIN_HALL",
        "GARDEN",
        "FIRST_AID"
    ]

    if emergency_type in evacuation_emergencies:

        if (
            student_location in valid_locations
            and decision["location"] in valid_locations
        ):

            route = find_safe_route(
                student_location,
                decision["location"],
                blocked_roads
            )
            print("Emergency Location:", repr(decision["location"]))
            print("Student Location:", repr(student_location))
            print("Calculated Route:", route)

    # -----------------------------------------
    # Save Emergency
    # -----------------------------------------

    save_emergency(
        emergency_type,
        decision["location"],
        priority,
        decision["action"]
    )

    # -----------------------------------------
    # Route Display
    # -----------------------------------------

    if emergency_type not in evacuation_emergencies:

        route_display = "Not required for this emergency"

    elif route:

        route_display = " -> ".join(route)

    else:

        route_display = "No safe route found"

    # -----------------------------------------
    # Display Result
    # -----------------------------------------

    result = f"""
AI Emergency Analysis
=====================

Emergency Type:
{emergency_type}

Location:
{decision["location"]}

Priority:
{priority}

Situation:
{situation}

Danger Light:
{"ON" if decision["danger_light"] else "OFF"}

Buzzer:
{"ON" if decision["buzzer"] else "OFF"}

Student Location:
{student_location}

Blocked Road:
{selected_block}

Dynamic Safe Route:
{route_display}

Recommended Action:
{decision["action"]}
"""

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, result)

# -----------------------------------------
# Display Live Campus Map
# -----------------------------------------

    if emergency_type in evacuation_emergencies:

        show_campus_map(
            root,
            student_location,
            decision["location"],
            route,
            blocked_roads
        )


# -----------------------------------------
# Main Window
# -----------------------------------------

root = tk.Tk()

root.title("AI SafeCampus")
root.geometry("900x700")
root.configure(bg="#f4f6f8")


# -----------------------------------------
# Heading
# -----------------------------------------

title = tk.Label(
    root,
    text="AI SafeCampus",
    font=("Arial", 28, "bold"),
    bg="#f4f6f8",
    fg="#1f2937"
)

title.pack(pady=(25, 5))


subtitle = tk.Label(
    root,
    text="AI-Based Campus Emergency Response System",
    font=("Arial", 13),
    bg="#f4f6f8",
    fg="#555555"
)

subtitle.pack(pady=(0, 20))


# -----------------------------------------
# Input Label
# -----------------------------------------

input_label = tk.Label(
    root,
    text="Describe the Emergency",
    font=("Arial", 15, "bold"),
    bg="#f4f6f8",
    fg="#1f2937"
)

input_label.pack()


# -----------------------------------------
# Emergency Input Box
# -----------------------------------------

emergency_input = tk.Text(
    root,
    height=6,
    width=80,
    font=("Arial", 12),
    wrap="word"
)

emergency_input.pack(pady=15)


# -----------------------------------------
# Student Current Location
# -----------------------------------------

location_label = tk.Label(
    root,
    text="Select Your Current Location",
    font=("Arial", 13, "bold"),
    bg="#f4f6f8",
    fg="#1f2937"
)

location_label.pack(pady=(10, 5))


current_location = tk.StringVar(value="CLASSROOM")

location_dropdown = ttk.Combobox(
    root,
    textvariable=current_location,
    values=[
        "MAIN_GATE",
        "BACK_GATE",
        "LAB",
        "CLASSROOM",
        "LIBRARY",
        "MAIN_HALL",
        "GARDEN",
        "FIRST_AID"
    ],
    state="readonly",
    width=30,
    font=("Arial", 11)
)

location_dropdown.pack(pady=5)


# -----------------------------------------
# Blocked Road Selection
# -----------------------------------------

blocked_label = tk.Label(
    root,
    text="Select Blocked Road (If Any)",
    font=("Arial", 13, "bold"),
    bg="#f4f6f8",
    fg="#1f2937"
)

blocked_label.pack(pady=(10, 5))


blocked_road = tk.StringVar(value="None")

blocked_dropdown = ttk.Combobox(
    root,
    textvariable=blocked_road,
values=[
    "None",
    "TOP_LEFT - TOP_MIDDLE",
    "TOP_MIDDLE - TOP_RIGHT",
    "TOP_LEFT - BOTTOM_LEFT",
    "TOP_RIGHT - BOTTOM_RIGHT",
    "BOTTOM_LEFT - BOTTOM_MIDDLE",
    "BOTTOM_MIDDLE - BOTTOM_RIGHT"
],
    state="readonly",
    width=30,
    font=("Arial", 11)
)

blocked_dropdown.pack(pady=5)


# -----------------------------------------
# Analyze Button
# -----------------------------------------

analyze_button = tk.Button(
    root,
    text="ANALYZE EMERGENCY",
    command=analyze_emergency,
    font=("Arial", 13, "bold"),
    bg="#2563eb",
    fg="white",
    padx=20,
    pady=10,
    cursor="hand2"
)

analyze_button.pack(pady=10)


# -----------------------------------------
# Result Heading
# -----------------------------------------

result_label = tk.Label(
    root,
    text="Emergency Analysis",
    font=("Arial", 16, "bold"),
    bg="#f4f6f8",
    fg="#1f2937"
)

result_label.pack(pady=(15, 5))


# -----------------------------------------
# Result Frame
# -----------------------------------------

result_frame = tk.Frame(
    root,
    bg="#f4f6f8"
)

result_frame.pack(
    pady=10,
    padx=40,
    fill="both",
    expand=True
)


# -----------------------------------------
# Result Text Box
# -----------------------------------------

result_box = tk.Text(
    result_frame,
    font=("Arial", 11),
    bg="white",
    fg="#222222",
    wrap="word",
    height=12,
    width=80,
    padx=15,
    pady=15,
    relief="solid",
    bd=1
)

result_box.pack(
    side="left",
    fill="both",
    expand=True
)


# -----------------------------------------
# Scrollbar
# -----------------------------------------

result_scrollbar = tk.Scrollbar(
    result_frame,
    command=result_box.yview
)

result_scrollbar.pack(
    side="right",
    fill="y"
)

result_box.config(
    yscrollcommand=result_scrollbar.set
)


def on_closing():
    close_arduino()
    root.destroy()


# -----------------------------------------
# Start Application
# -----------------------------------------

connect_arduino()
root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
