
import heapq
import math
from itertools import product

from tools.geometry import distance_3d
from tools.validator import segment_to_box_distance


def sample_route(route):
    samples = []

    for i in range(len(route) - 1):
        start = route[i]
        end = route[i + 1]

        length = distance_3d(start, end)
        steps = max(1, math.ceil(length / 0.02))

        for j in range(steps):
            t = j / steps
            point = tuple(
                start[k] + t * (end[k] - start[k])
                for k in range(3)
            )
            samples.append(point)

    samples.append(tuple(route[-1]))
    return samples


def is_distinct(route1, route2):
    samples1 = sample_route(route1)
    samples2 = sample_route(route2)

    for first, second in (
        (samples1, samples2),
        (samples2, samples1)
    ):
        for point in first:
            nearest = min(
                distance_3d(point, other)
                for other in second
            )

            if nearest >= 1.5:
                return True

    return False


def generate_routes(
    start,
    goal,
    obstacles,
    bounds_min,
    bounds_max,
    max_altitude,
    scene_clearance
):
    start = tuple(start)
    goal = tuple(goal)
    clearance = scene_clearance

    coordinates = []

    for axis in range(3):
        values = {
            bounds_min[axis],
            bounds_max[axis],
            start[axis],
            goal[axis]
        }

        for obstacle in obstacles:
            values.add(obstacle["min"][axis] - clearance)
            values.add(obstacle["max"][axis] + clearance)

        coordinates.append(sorted(
            value for value in values
            if bounds_min[axis] <= value <= bounds_max[axis]
        ))

    def is_safe(point):
        if point[2] > max_altitude:
            return False

        for obstacle in obstacles:
            distance = segment_to_box_distance(
                point,
                point,
                obstacle["min"],
                obstacle["max"]
            )

            if distance < clearance - 1e-6:
                return False

        return True

    points = {}

    for point in product(*coordinates):
        if is_safe(point):
            points[point] = True

    if start not in points or goal not in points:
        return []

    graph = {point: [] for point in points}

    for point in points:
        for axis in range(3):
            values = coordinates[axis]
            index = values.index(point[axis])

            for next_index in (index - 1, index + 1):
                if not 0 <= next_index < len(values):
                    continue

                neighbor = list(point)
                neighbor[axis] = values[next_index]
                neighbor = tuple(neighbor)

                if neighbor not in points:
                    continue

                safe = True

                for obstacle in obstacles:
                    distance = segment_to_box_distance(
                        point,
                        neighbor,
                        obstacle["min"],
                        obstacle["max"]
                    )

                    if distance < clearance - 1e-6:
                        safe = False
                        break

                if safe:
                    length = distance_3d(point, neighbor)
                    graph[point].append((neighbor, length))

    # Search for up to 3 distinct routes
    queue = [(0.0, (start,))]
    routes = []
    attempts = 0

    while queue and len(routes) < 3 and attempts < 10000:
        current_length, path = heapq.heappop(queue)
        attempts += 1

        current = path[-1]

        if current == goal:
            if all(is_distinct(path, old) for old in routes):
                routes.append(list(path))

            continue

        for neighbor, edge_length in graph[current]:
            if neighbor not in path:
                new_path = path + (neighbor,)

                heapq.heappush(
                    queue,
                    (current_length + edge_length, new_path)
                )

    return routes
