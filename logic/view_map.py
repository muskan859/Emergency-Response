
import tkinter as tk
from logic.campus_map import campus_graph, building_connections

map_window = None
map_canvas = None

# -----------------------------------------
# MAP POSITIONS
# -----------------------------------------

positions = {
    "LIBRARY": (180, 185),
    "MAIN_HALL": (500, 185),
    "CLASSROOM": (820, 185),

    "FIRST_AID": (180, 445),
    "GARDEN": (500, 445),
    "LAB": (820, 445),

    "TOP_LEFT": (265, 323),
    "TOP_MIDDLE": (500, 323),
    "TOP_RIGHT": (735, 323),

    "BOTTOM_LEFT": (265, 608),
    "BOTTOM_MIDDLE": (500, 608),
    "BOTTOM_RIGHT": (735, 608),

    "MAIN_GATE": (265, 655),
    "BACK_GATE": (735, 655)
}

# -----------------------------------------
# BUILDING CONNECTIONS
# -----------------------------------------

building_link_segments = {
    ("LIBRARY", "TOP_LEFT"): (265, 230, 265, 323),
    ("MAIN_HALL", "TOP_MIDDLE"): (500, 230, 500, 323),
    ("CLASSROOM", "TOP_RIGHT"): (735, 230, 735, 323),

    ("FIRST_AID", "BOTTOM_LEFT"): (265, 490, 265, 608),
    ("GARDEN", "BOTTOM_MIDDLE"): (500, 490, 500, 608),
    ("LAB", "TOP_RIGHT"): (735, 400, 735, 323)
}

# -----------------------------------------
# ROAD SEGMENTS
# -----------------------------------------

road_segments = [
    ("TOP_LEFT", "TOP_MIDDLE", (265, 323, 500, 323)),
    ("TOP_MIDDLE", "TOP_RIGHT", (500, 323, 735, 323)),

    ("BOTTOM_LEFT", "BOTTOM_MIDDLE", (265, 608, 500, 608)),
    ("BOTTOM_MIDDLE", "BOTTOM_RIGHT", (500, 608, 735, 608)),

    ("TOP_LEFT", "BOTTOM_LEFT", (265, 323, 265, 608)),
    ("TOP_RIGHT", "BOTTOM_RIGHT", (735, 323, 735, 608)),

    ("BOTTOM_LEFT", "MAIN_GATE", (265, 608, 265, 655)),
    ("BOTTOM_RIGHT", "BACK_GATE", (735, 608, 735, 655))
]


def show_campus_map(
    root,
    student_location,
    emergency_location,
    route=None,
    blocked_roads=None
):

    global map_window, map_canvas

    route = route or []
    blocked_roads = blocked_roads or []

    student_location = student_location.strip().upper().replace(" ", "_")
    emergency_location = emergency_location.strip().upper().replace(" ", "_")

    print("MAP ROUTE:", route)
    print("EMERGENCY:", emergency_location)

    if map_window is None or not map_window.winfo_exists():

        map_window = tk.Toplevel(root)
        map_window.title("AI SafeCampus - Live Campus Map")
        map_window.geometry("1050x720")
        map_window.configure(bg="white")

        map_canvas = tk.Canvas(
            map_window,
            width=1000,
            height=680,
            bg="white",
            highlightthickness=0
        )

        map_canvas.pack(padx=15, pady=15)

    map_canvas.delete("all")

    # -----------------------------------------
    # COLORS
    # -----------------------------------------

    road_color = "#555555"
    safe_color = "#16a34a"
    blocked_color = "#ef4444"
    emergency_color = "#ef4444"

    road_width = 9
    route_width = 13

    def is_blocked(a, b):

        return (
            frozenset([a, b]) in blocked_roads
            or (a, b) in blocked_roads
            or (b, a) in blocked_roads
        )

    # -----------------------------------------
    # TITLE
    # -----------------------------------------

    map_canvas.create_text(
        500, 30,
        text="AI SafeCampus - Live Campus Map",
        font=("Arial", 20, "bold"),
        fill="#1f2937"
    )

    # -----------------------------------------
    # DRAW NORMAL ROADS
    # -----------------------------------------

    for a, b, coords in road_segments:

        if is_blocked(a, b):

            color = blocked_color
            width = 13

        elif (
            (a == "BOTTOM_LEFT" and b == "MAIN_GATE"
             and emergency_location == "MAIN_GATE")
            or
            (a == "BOTTOM_RIGHT" and b == "BACK_GATE"
             and emergency_location == "BACK_GATE")
        ):

            color = emergency_color
            width = 13

        else:

            color = road_color
            width = road_width

        map_canvas.create_line(
            *coords,
            fill=color,
            width=width,
            capstyle=tk.BUTT
        )

    # -----------------------------------------
    # DRAW BUILDING CONNECTIONS
    # -----------------------------------------

    for (a, b), coords in building_link_segments.items():

        map_canvas.create_line(
            *coords,
            fill=road_color,
            width=road_width
        )

    # -----------------------------------------
    # DRAW SAFE ROUTE
    # -----------------------------------------

    for i in range(len(route) - 1):

        a = route[i]
        b = route[i + 1]

        # Never draw route through emergency location
        if a == emergency_location or b == emergency_location:
            continue

        # Do not highlight FIRST_AID to BOTTOM_LEFT
        # during MAIN_GATE emergency
        if (
            emergency_location == "MAIN_GATE"
            and {a, b} == {"FIRST_AID", "BOTTOM_LEFT"}
        ):
            continue

        # Building connection
        if (a, b) in building_link_segments:

            coords = building_link_segments[(a, b)]

            map_canvas.create_line(
                *coords,
                fill=safe_color,
                width=route_width,
                capstyle=tk.BUTT
            )

        elif (b, a) in building_link_segments:

            coords = building_link_segments[(b, a)]

            map_canvas.create_line(
                coords[2], coords[3],
                coords[0], coords[1],
                fill=safe_color,
                width=route_width,
                capstyle=tk.BUTT
            )

        # Road connection
        else:

            for road_a, road_b, coords in road_segments:

                if (
                    (a == road_a and b == road_b)
                    or (a == road_b and b == road_a)
                ):

                    if is_blocked(a, b):
                        break

                    # MAIN_GATE emergency:
                    # Highlight only the upper portion of
                    # the LEFT vertical road.
                    if (
                        emergency_location == "MAIN_GATE"
                        and {a, b} == {"BOTTOM_LEFT", "TOP_LEFT"}
                    ):

                        map_canvas.create_line(
                            265, 490,
                            265, 323,
                            fill=safe_color,
                            width=route_width,
                            capstyle=tk.BUTT
                        )

                    else:

                        map_canvas.create_line(
                            *coords,
                            fill=safe_color,
                            width=route_width,
                            capstyle=tk.BUTT
                        )

                    break

    # -----------------------------------------
    # DRAW EMERGENCY GATE ROAD RED
    # -----------------------------------------

    if emergency_location == "MAIN_GATE":

        map_canvas.create_line(
            265, 608,
            265, 655,
            fill=emergency_color,
            width=16
        )

    elif emergency_location == "BACK_GATE":

        map_canvas.create_line(
            735, 608,
            735, 655,
            fill=emergency_color,
            width=16
        )

    # -----------------------------------------
    # DRAW BUILDINGS
    # -----------------------------------------

    buildings = [
        "LIBRARY",
        "MAIN_HALL",
        "CLASSROOM",
        "FIRST_AID",
        "GARDEN",
        "LAB"
    ]

    for location in buildings:

        x, y = positions[location]

        color = (
            emergency_color
            if location == emergency_location
            else "#176785"
        )

        map_canvas.create_rectangle(
            x - 85, y - 45,
            x + 85, y + 45,
            fill=color,
            outline="#172554",
            width=2
        )

        map_canvas.create_text(
            x, y,
            text=location.replace("_", " "),
            fill="white",
            font=("Arial", 10, "bold")
        )

    # -----------------------------------------
    # DRAW GATES
    # -----------------------------------------

    for gate in ["MAIN_GATE", "BACK_GATE"]:

        x, y = positions[gate]

        if gate == emergency_location:

            gate_color = "#ef4444"
            text_color = "white"

        else:

            gate_color = "#86efac"
            text_color = "#14532d"

        map_canvas.create_rectangle(
            x - 65, y - 25,
            x + 65, y + 25,
            fill=gate_color,
            outline="#166534",
            width=2
        )

        map_canvas.create_text(
            x, y,
            text=gate.replace("_", " "),
            fill=text_color,
            font=("Arial", 10, "bold")
        )

    # -----------------------------------------
    # DRAW ROAD JUNCTIONS
    # -----------------------------------------

    road_points = [
        "TOP_LEFT", "TOP_MIDDLE", "TOP_RIGHT",
        "BOTTOM_LEFT", "BOTTOM_MIDDLE", "BOTTOM_RIGHT"
    ]

    for point in road_points:

        x, y = positions[point]

        map_canvas.create_oval(
            x - 6, y - 6,
            x + 6, y + 6,
            fill="#facc15",
            outline="#92400e"
        )

    # -----------------------------------------
    # LEGEND
    # -----------------------------------------

    map_canvas.create_text(
        500, 690,
        text="GREEN: Safe Route     RED: Emergency / Blocked Road",
        font=("Arial", 10, "bold"),
        fill="#1f2937"
    )
