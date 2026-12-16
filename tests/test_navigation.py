
import json
from pathlib import Path

from agent.planner import PlannerAgent
from tools.validator import segment_to_box_distance


def load_scene(case_name):
    path = Path("datasets") / f"{case_name}.json"

    with open(path, "r") as file:
        return json.load(file)


def test_obstacle_distance():
    distance = segment_to_box_distance(
        (0, 0, 0),
        (5, 0, 0),
        (2, 2, 2),
        (3, 3, 3)
    )

    assert round(distance, 3) == 2.828


def test_case_a():
    scene = load_scene("case_a")
    routes = PlannerAgent().plan_routes(scene)

    assert len(routes) == 3

    for route in routes:
        assert route["length_m"] > 0
        assert route["min_clearance_m"] >= scene["clearance"] - 0.001


def test_case_b():
    scene = load_scene("case_b")
    routes = PlannerAgent().plan_routes(scene)

    assert len(routes) >= 1

    for route in routes:
        assert route["length_m"] > 0


def test_case_c():
    scene = load_scene("case_c")
    routes = PlannerAgent().plan_routes(scene)

    assert routes == []
