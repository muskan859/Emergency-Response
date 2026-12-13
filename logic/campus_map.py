
# Campus Road Network

campus_graph = {

    # Upper horizontal road
    "TOP_LEFT": ["TOP_MIDDLE", "BOTTOM_LEFT"],
    "TOP_MIDDLE": ["TOP_LEFT", "TOP_RIGHT"],
    "TOP_RIGHT": ["TOP_MIDDLE", "BOTTOM_RIGHT"],

    # Lower horizontal road
    "BOTTOM_LEFT": ["BOTTOM_MIDDLE", "TOP_LEFT", "MAIN_GATE"],
    "BOTTOM_MIDDLE": ["BOTTOM_LEFT", "BOTTOM_RIGHT"],
    "BOTTOM_RIGHT": ["BOTTOM_MIDDLE", "TOP_RIGHT", "BACK_GATE"],

    # Gates
    "MAIN_GATE": ["BOTTOM_LEFT"],
    "BACK_GATE": ["BOTTOM_RIGHT"]
}


# Building-to-road connections
building_connections = {
    "LIBRARY": "TOP_LEFT",
    "MAIN_HALL": "TOP_MIDDLE",
    "CLASSROOM": "TOP_RIGHT",

    "FIRST_AID": "BOTTOM_LEFT",
    "GARDEN": "BOTTOM_MIDDLE",
    "LAB": "TOP_RIGHT"
}
