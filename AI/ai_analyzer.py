# AI SafeCampus
# AI Analyzer

import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


# -----------------------------------------
# TEST MODE
# -----------------------------------------

TEST_MODE = True


# -----------------------------------------
# Test AI Analyzer
# -----------------------------------------

def test_analyzer(user_text):

    text = user_text.lower()

    # -----------------------------------------
    # ANIMAL EMERGENCY
    # -----------------------------------------

    if any(word in text for word in [
        "dog",
        "puppy",
        "cat",
        "animal",
        "cow",
        "monkey",
        "bird"
    ]) and any(word in text for word in [
        "injured",
        "injury",
        "hurt",
        "wounded",
        "accident",
        "bleeding"
    ]):

        emergency_type = "Animal Emergency"
        priority = "HIGH"


    # -----------------------------------------
    # FIRE
    # -----------------------------------------

    elif any(word in text for word in [
        "fire",
        "aag",
        "flames",
        "smoke",
        "burning"
    ]):

        emergency_type = "Fire"
        priority = "HIGH"


    # MEDICAL EMERGENCY

    elif any(word in text for word in [
        "medical",
        "injured",
        "injury",
        "unconscious",
        "behosh",
        "accident",
        "chot",
        "fainted",
        "fainting",
        "collapsed"
    ]):

        emergency_type = "Medical Emergency"
        priority = "HIGH"   

    # -----------------------------------------
    # FLOOD
    # -----------------------------------------

    elif any(word in text for word in [
        "flood",
        "flooding",
        "waterlogging"
    ]):

        emergency_type = "Flood"
        priority = "HIGH"


    # -----------------------------------------
    # ELECTRICAL EMERGENCY
    # -----------------------------------------

    elif any(word in text for word in [
        "electric",
        "electrical",
        "spark",
        "sparks"
    ]):

        emergency_type = "Electrical Emergency"
        priority = "HIGH"


    # -----------------------------------------
    # BLOCKED ROUTE
    # -----------------------------------------

    elif any(word in text for word in [
        "blocked",
        "closed",
        "inaccessible",
        "obstruction"
    ]):

        emergency_type = "Blocked Route"
        priority = "MEDIUM"


    # -----------------------------------------
    # CROWD EMERGENCY
    # -----------------------------------------

    elif any(word in text for word in [
        "crowd",
        "crowded",
        "overcrowded",
        "gathering"
    ]):

        emergency_type = "Crowd Emergency"
        priority = "MEDIUM"


    # -----------------------------------------
    # WATER / PLUMBING
    # -----------------------------------------

    elif any(word in text for word in [
        "leak",
        "leakage",
        "pipe",
        "plumbing"
    ]):

        emergency_type = "Water/Plumbing Issue"
        priority = "MEDIUM"


    # -----------------------------------------
    # SAFETY HAZARD
    # -----------------------------------------

    elif any(word in text for word in [
        "slippery",
        "slip",
        "wet floor",
        "hazard"
    ]):

        emergency_type = "Safety Hazard"
        priority = "MEDIUM"


    # -----------------------------------------
    # UNKNOWN
    # -----------------------------------------

    else:

        return {
            "emergency_type": "Unknown",
            "location": "UNKNOWN",
            "priority": "UNKNOWN",
            "situation": "No recognized emergency"
        }


    # -----------------------------------------
    # LOCATION DETECTION
    # -----------------------------------------

    if any(word in text for word in [
        "main gate",
        "main entrance",
        "front gate"
    ]):

        location = "MAIN_GATE"


    elif any(word in text for word in [
        "back gate",
        "rear gate",
        "emergency gate"
    ]):

        location = "BACK_GATE"


    elif any(word in text for word in [
        "lab",
        "laboratory",
        "computer lab",
        "chemistry lab",
        "physics lab",
        "math lab",
        "mathematics lab",
        "science lab"
    ]):

        location = "LAB"


    elif any(word in text for word in [
        "classroom",
        "class room",
        "class block",
        "class"
    ]):

        location = "CLASSROOM"

    elif "library" in text:

        location = "LIBRARY"


    elif any(word in text for word in [
        "garden",
        "park"
    ]):

        location = "GARDEN"


    elif any(word in text for word in [
        "main hall",
        "hall",
    ]):

        location = "MAIN_HALL"


    elif any(word in text for word in [
        "first aid",
        "medical room"
    ]):

        location = "FIRST_AID"


    else:

        location = "UNKNOWN"


    # -----------------------------------------
    # FINAL RESULT
    # -----------------------------------------

    return {
        "emergency_type": emergency_type,
        "location": location,
        "priority": priority,
        "situation": user_text
    }


# -----------------------------------------
# Main AI Analyzer
# -----------------------------------------

def analyze_with_ai(user_text):

    # -----------------------------------------
    # TEST MODE
    # -----------------------------------------

    if TEST_MODE:

        return test_analyzer(user_text)


    # -----------------------------------------
    # REAL AI MODE
    # -----------------------------------------

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:

        return {
            "emergency_type": "Unknown",
            "location": "UNKNOWN",
            "priority": "UNKNOWN",
            "situation": "API key is not configured."
        }


    client = OpenAI(api_key=api_key)


    instructions = """
You are the AI Analyzer for an educational campus
emergency response project called AI SafeCampus.

Your job is ONLY to understand the user's emergency
description and convert it into structured information.

Supported emergency types:

1. Fire
2. Medical Emergency
3. Animal Emergency
4. Flood
5. Electrical Emergency
6. Blocked Route
7. Crowd Emergency
8. Water/Plumbing Issue
9. Safety Hazard

Supported campus locations:

1. LAB
2. CLASSROOM
3. LIBRARY
4. GARDEN
5. MAIN_HALL
6. MAIN_GATE
7. BACK_GATE
8. FIRST_AID

Computer Lab, Chemistry Lab, Physics Lab,
Maths Lab, Science Lab and Laboratory all mean LAB.

If an animal such as a dog, cat, cow, monkey or bird
is injured, hurt, wounded or bleeding, classify it as:

Animal Emergency

Do not classify an animal emergency as Medical Emergency.

Always detect the location from the user's text.

For example:

"Main gate ke paas ek dog injured hai."

must return:

{
    "emergency_type": "Animal Emergency",
    "location": "MAIN_GATE",
    "priority": "HIGH",
    "situation": "Main gate ke paas ek dog injured hai."
}

Return ONLY valid JSON.

Priority must be:

HIGH
MEDIUM
LOW
UNKNOWN

If the input is not a recognized emergency:

{
    "emergency_type": "Unknown",
    "location": "UNKNOWN",
    "priority": "UNKNOWN",
    "situation": "No recognized emergency"
}

Do not diagnose medical conditions.
"""


    response = client.responses.create(
        model="gpt-5.6-luna",
        instructions=instructions,
        input=user_text
    )


    try:

        result = json.loads(response.output_text)

        return result

    except json.JSONDecodeError:

        return {
            "emergency_type": "Unknown",
            "location": "UNKNOWN",
            "priority": "UNKNOWN",
            "situation": "AI returned an invalid response."
        }


# -----------------------------------------
# Test
# -----------------------------------------

if __name__ == "__main__":

    test_text = "fire in garden."

    result = analyze_with_ai(test_text)

    print(result)