from decision_engine import make_decision


# Test 1
result = make_decision(
    "Fire",
    "Chemistry Laboratory"
)

print("TEST 1")
print(result)


# Test 2
result = make_decision(
    "Fire",
    "Physics Lab"
)

print("\nTEST 2")
print(result)


# Test 3
result = make_decision(
    "Blocked Route",
    "Main Gate"
)

print("\nTEST 3")
print(result)


# Test 4
result = make_decision(
    "Medical Emergency",
    "Library"
)

print("\nTEST 4")
print(result)