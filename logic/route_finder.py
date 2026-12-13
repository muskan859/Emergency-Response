
from collections import deque
from logic.campus_map import campus_graph, building_connections


def find_safe_route(start, emergency_location, blocked_roads=None):

    if blocked_roads is None:
        blocked_roads = []

    # -----------------------------------------
    # NORMALIZE LOCATIONS
    # -----------------------------------------

    start = str(start).strip().upper().replace(" ", "_")
    emergency_location = str(emergency_location).strip().upper().replace(" ", "_")

    # -----------------------------------------
    # NORMALIZE BLOCKED ROADS
    # -----------------------------------------

    blocked_edges = set()

    for road in blocked_roads:
        if isinstance(road, (tuple, list, set, frozenset)) and len(road) == 2:
            blocked_edges.add(frozenset(road))

    # -----------------------------------------
    # STUDENT STARTING JUNCTION
    # -----------------------------------------

    if start in building_connections:
        start_point = building_connections[start]
        route_prefix = [start]

    elif start == "MAIN_GATE":
        start_point = "BOTTOM_LEFT"
        route_prefix = [start]

    elif start == "BACK_GATE":
        start_point = "BOTTOM_RIGHT"
        route_prefix = [start]

    elif start in campus_graph:
        start_point = start
        route_prefix = []

    else:
        return None

    # -----------------------------------------
    # EMERGENCY JUNCTION
    # -----------------------------------------

    if emergency_location in building_connections:
        emergency_point = building_connections[emergency_location]

    elif emergency_location in campus_graph:
        emergency_point = emergency_location

    else:
        emergency_point = None

    # -----------------------------------------
    # AVOID EMERGENCY GATE
    # -----------------------------------------

    if emergency_location == "MAIN_GATE":

        blocked_edges.add(
            frozenset(["BOTTOM_LEFT", "MAIN_GATE"])
        )

        # Force route through upper road
        blocked_edges.add(
            frozenset(["BOTTOM_LEFT", "BOTTOM_MIDDLE"])
        )

    elif emergency_location == "BACK_GATE":

        blocked_edges.add(
            frozenset(["BOTTOM_RIGHT", "BACK_GATE"])
        )

    # -----------------------------------------
    # SAFE GATES
    # -----------------------------------------

    safe_gates = ["MAIN_GATE", "BACK_GATE"]

    if emergency_location in safe_gates:
        safe_gates.remove(emergency_location)

    # -----------------------------------------
    # BFS - FIND SAFE ROUTE
    # -----------------------------------------

    queue = deque([[start_point]])
    visited = {start_point}

    while queue:

        path = queue.popleft()
        current = path[-1]

        # Reached a safe gate
        if current in safe_gates:
            return route_prefix + path

        for neighbour in campus_graph.get(current, []):

            edge = frozenset([current, neighbour])

            # Avoid emergency location
            if neighbour == emergency_point:
                continue

            # Avoid blocked roads
            if edge in blocked_edges:
                continue

            if neighbour not in visited:

                visited.add(neighbour)
                queue.append(path + [neighbour])

    return None
