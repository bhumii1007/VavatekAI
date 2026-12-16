
from functools import cmp_to_key


def compare_routes(route1, route2, ranking="shortest"):

    length1 = route1["length_m"]
    length2 = route2["length_m"]

    clearance1 = route1["min_clearance_m"]
    clearance2 = route2["min_clearance_m"]

    # Apply primary ranking preference
    if ranking == "shortest":
        if abs(length1 - length2) > 0.001:
            return -1 if length1 < length2 else 1

        if abs(clearance1 - clearance2) > 0.001:
            return -1 if clearance1 > clearance2 else 1

    elif ranking == "clearance":
        if abs(clearance1 - clearance2) > 0.001:
            return -1 if clearance1 > clearance2 else 1

        if abs(length1 - length2) > 0.001:
            return -1 if length1 < length2 else 1

    else:
        raise ValueError("Invalid ranking option")

    # Fewer waypoints preferred
    count1 = len(route1["waypoints"])
    count2 = len(route2["waypoints"])

    if count1 != count2:
        return -1 if count1 < count2 else 1

    # Lexicographical tie-break
    points1 = tuple(tuple(p) for p in route1["waypoints"])
    points2 = tuple(tuple(p) for p in route2["waypoints"])

    if points1 < points2:
        return -1

    if points1 > points2:
        return 1

    return 0


def select_best_routes(routes, ranking="shortest"):

    sorted_routes = sorted(
        routes,
        key=cmp_to_key(
            lambda a, b: compare_routes(a, b, ranking)
        )
    )

    return sorted_routes[:3]
