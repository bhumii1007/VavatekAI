
import math


def distance_3d(point1, point2):
    """
    Calculate Euclidean distance between two 3D points.
    """
    return math.sqrt(
        (point2[0] - point1[0]) ** 2
        + (point2[1] - point1[1]) ** 2
        + (point2[2] - point1[2]) ** 2
    )


def point_to_box_distance(point, box_min, box_max):
    """
    Calculate minimum distance between a point
    and an axis-aligned 3D box.
    """
    distance_squared = 0

    for i in range(3):
        if point[i] < box_min[i]:
            difference = box_min[i] - point[i]
        elif point[i] > box_max[i]:
            difference = point[i] - box_max[i]
        else:
            difference = 0

        distance_squared += difference ** 2

    return math.sqrt(distance_squared)

if __name__ == "__main__":
    point1 = (0, 0, 0)
    point2 = (3, 4, 0)

    result = distance_3d(point1, point2)

    print("Distance:", result)

    point = (5, 5, 5)
    box_min = (0, 0, 0)
    box_max = (2, 2, 2)

    clearance = point_to_box_distance(point, box_min, box_max)

    print("Obstacle Clearance:", clearance)
