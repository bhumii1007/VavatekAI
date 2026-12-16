import math


def segment_to_box_distance(start, end, box_min, box_max):
    """
    Calculate minimum distance between a line segment
    and an axis-aligned 3D box.
    """

    def distance_squared(t):
        total = 0

        for i in range(3):
            value = start[i] + t * (end[i] - start[i])

            if value < box_min[i]:
                diff = box_min[i] - value
            elif value > box_max[i]:
                diff = value - box_max[i]
            else:
                diff = 0

            total += diff ** 2

        return total

    points = [0.0, 1.0]

    for i in range(3):
        change = end[i] - start[i]

        if change != 0:
            for boundary in (box_min[i], box_max[i]):
                t = (boundary - start[i]) / change

                if 0 < t < 1:
                    points.append(t)

    points.sort()
    best = float("inf")

    for j in range(len(points) - 1):
        left = points[j]
        right = points[j + 1]
        middle = (left + right) / 2

        a = 0
        b = 0

        for i in range(3):
            change = end[i] - start[i]
            value = start[i] + middle * change

            if value < box_min[i]:
                offset = start[i] - box_min[i]
            elif value > box_max[i]:
                offset = start[i] - box_max[i]
            else:
                continue

            a += change ** 2
            b += offset * change

        candidates = [left, right]

        if a > 0:
            t = -b / a
            if left <= t <= right:
                candidates.append(t)

        for t in candidates:
            best = min(best, distance_squared(t))

    return math.sqrt(best)

if __name__ == "__main__":

    start = (0, 0, 0)
    end = (4, 0, 0)

    box_min = (1, 1, 1)
    box_max = (3, 2, 2)

    distance = segment_to_box_distance(
        start, end, box_min, box_max
    )

    print("Segment to Obstacle Distance:", distance)

from tools.geometry import distance_3d


def validate_route(
    route,
    bounds_min,
    bounds_max,
    max_altitude,
    max_distance,
    clearance,
    obstacles
):
    errors = []

    if len(route) < 2:
        return {"valid": False, "errors": ["Route needs at least 2 points"]}

    if len(route) > 30:
        errors.append("Route has more than 30 waypoints")

    # Check waypoint boundaries and altitude
    for point in route:
        for i in range(3):
            if point[i] < bounds_min[i] - 1e-6 or point[i] > bounds_max[i] + 1e-6:
                errors.append("Waypoint outside scene bounds")
                break

        if point[2] > max_altitude + 1e-6:
            errors.append("Maximum altitude exceeded")

    total_length = 0
    minimum_clearance = float("inf")

    # Check every route segment
    for i in range(len(route) - 1):
        start = route[i]
        end = route[i + 1]

        total_length += distance_3d(start, end)

        for obstacle in obstacles:
            box_min = obstacle["min"]
            box_max = obstacle["max"]

            segment_distance = segment_to_box_distance(
                start, end, box_min, box_max
            )

            minimum_clearance = min(
                minimum_clearance, segment_distance
            )

            if segment_distance < clearance - 1e-6:
                errors.append("Obstacle clearance violation")

    if total_length > max_distance + 1e-6:
        errors.append("Maximum travel distance exceeded")

    return {
        "valid": len(errors) == 0,
        "length_m": round(total_length, 3),
        "min_clearance_m": round(minimum_clearance, 3),
        "errors": errors
    }

if __name__ == "__main__":

    route = [
        (1, 5, 2),
        (3, 2, 2),
        (7, 2, 2),
        (9, 5, 2)
    ]

    obstacles = [
        {
            "min": (4, 3, 0),
            "max": (6, 7, 5)
        }
    ]

    result = validate_route(
        route,
        (0, 0, 0),
        (10, 10, 10),
        9,
        30,
        0.5,
        obstacles
    )

    print("Validation Result:", result)
