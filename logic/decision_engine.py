
# AI SafeCampus
# Campus Decision Engine


# -----------------------------------------
# Location Normalization
# -----------------------------------------

def normalize_location(location):

    if not location:
        return "UNKNOWN"

    location = str(location).lower().strip()

    # LAB
    if any(word in location for word in [
        "lab",
        "laboratory",
        "computer laboratory",
        "chemistry laboratory",
        "physics laboratory",
        "math laboratory",
        "mathematics laboratory",
        "science laboratory"
    ]):
        return "LAB"

    # CLASSROOM
    elif any(word in location for word in [
        "classroom",
        "class room",
        "class block"
    ]):
        return "CLASSROOM"

    # LIBRARY
    elif "library" in location:
        return "LIBRARY"

    # MAIN HALL
    elif any(word in location for word in [
        "main hall",
        "main_hall",
        "hall"
    ]):
        return "MAIN_HALL"

    # GARDEN
    elif any(word in location for word in [
        "garden",
        "park"
    ]):
        return "GARDEN"

    # MAIN GATE
    elif any(word in location for word in [
        "main gate",
        "main_gate",
        "main entrance",
        "front gate"
    ]):
        return "MAIN_GATE"

    # BACK GATE
    elif any(word in location for word in [
        "back gate",
        "back_gate",
        "rear gate",
        "emergency gate"
    ]):
        return "BACK_GATE"

    # FIRST AID
    elif any(word in location for word in [
        "first aid",
        "first_aid",
        "medical room"
    ]):
        return "FIRST_AID"

    else:
        return "UNKNOWN"


# -----------------------------------------
# Predefined Safe Route Mapping
# -----------------------------------------

def get_safe_route(location):

    route_mapping = {
        "MAIN_GATE": "BACK_GATE",
        "BACK_GATE": "MAIN_GATE",
        "LAB": "BACK_GATE",
        "LIBRARY": "MAIN_GATE",
        "CLASSROOM": "BACK_GATE",
        "MAIN_HALL": "MAIN_GATE",
        "GARDEN": "BACK_GATE",
        "FIRST_AID": "MAIN_GATE"
    }

    return route_mapping.get(location, "N/A")


# -----------------------------------------
# Decision Engine
# -----------------------------------------

def make_decision(emergency_type, location):

    location = normalize_location(location)

    danger_light = False
    warning_light = False
    buzzer = False
    safe_route = "N/A"
    action = "No automatic action."

    # FIRE
    if emergency_type == "Fire":

        danger_light = True
        buzzer = True
        safe_route = get_safe_route(location)

        action = (
            "Evacuate the affected area, "
            "use the predefined suggested exit, "
            "and alert authorized emergency personnel."
        )

    # MEDICAL EMERGENCY
    elif emergency_type == "Medical Emergency":

        warning_light = True
        safe_route = "FIRST_AID"

        action = (
            "Notify authorized medical or first-aid personnel "
            "and keep the route clear."
        )

    # ANIMAL EMERGENCY
    elif emergency_type == "Animal Emergency":

        warning_light = True
        safe_route = "N/A"

        action = (
            "Keep people away from the injured animal, "
            "inform campus security or authorized staff, "
            "and arrange appropriate animal rescue or veterinary assistance."
        )

    # FLOOD
    elif emergency_type == "Flood":

        danger_light = True
        buzzer = True
        safe_route = get_safe_route(location)

        action = (
            "Move away from the affected area "
            "and use the predefined suggested exit."
        )

    # ELECTRICAL EMERGENCY
    elif emergency_type == "Electrical Emergency":

        danger_light = True
        buzzer = True
        safe_route = get_safe_route(location)

        action = (
            "Keep people away from the electrical hazard "
            "and alert authorized personnel."
        )

    # BLOCKED ROUTE
    elif emergency_type == "Blocked Route":

        danger_light = True
        safe_route = get_safe_route(location)

        action = (
            "Avoid the blocked route "
            "and use the predefined alternative exit."
        )

    # CROWD EMERGENCY
    elif emergency_type == "Crowd Emergency":

        warning_light = True
        safe_route = get_safe_route(location)

        action = (
            "Control movement, avoid overcrowding, "
            "and guide people through the suggested route."
        )

    # WATER / PLUMBING ISSUE
    elif emergency_type == "Water/Plumbing Issue":

        warning_light = True
        safe_route = get_safe_route(location)

        action = (
            "Keep people away from the affected area "
            "and notify maintenance personnel."
        )

    # SAFETY HAZARD
    elif emergency_type == "Safety Hazard":

        warning_light = True
        safe_route = get_safe_route(location)

        action = (
            "Keep people away from the hazard "
            "and notify authorized personnel."
        )

    # UNKNOWN
    else:

        danger_light = False
        warning_light = False
        buzzer = False
        safe_route = "N/A"

        action = "No recognized emergency."

    return {
        "location": location,
        "danger_light": danger_light,
        "warning_light": warning_light,
        "buzzer": buzzer,
        "safe_route": safe_route,
        "action": action
    }
