
from logic.route_finder import find_safe_route

# Test 1: Fire in Main Hall
route = find_safe_route("MAIN_HALL")
print("Normal Route:", route)

# Test 2: Block one road
blocked = [frozenset(["MAIN_HALL", "LEFT_JUNCTION"])]

route = find_safe_route("MAIN_HALL", blocked)
print("Alternate Route:", route)


# Test 3: Block both routes towards Main Gate

blocked = [
    frozenset(["MAIN_HALL", "LEFT_JUNCTION"]),
    frozenset(["MAIN_HALL", "FRONT_ROAD"])
]

route = find_safe_route("MAIN_HALL", blocked)

print("Back Gate Route:", route)

