from unittest.mock import Mock

from agent.planner import PlannerAgent


def test_llm_mock_response():
    mock_llm = Mock()

    mock_llm.generate_response.return_value = (
        '{"preference": "clearance"}'
    )

    agent = PlannerAgent(llm_client=mock_llm)

    preference = agent.understand_request(
        "Find the safest route"
    )

    assert preference == "clearance"
    mock_llm.generate_response.assert_called_once()

def test_invalid_llm_response():
    mock_llm = Mock()

    mock_llm.generate_response.return_value = (
        '{"preference": "random"}'
    )

    agent = PlannerAgent(llm_client=mock_llm)

    import pytest

    with pytest.raises(ValueError):
        agent.understand_request("Find a safe route")

def test_malformed_llm_response():
    mock_llm = Mock()

    mock_llm.generate_response.return_value = "invalid json"

    agent = PlannerAgent(llm_client=mock_llm)

    import pytest

    with pytest.raises(ValueError):
        agent.understand_request("Find a safe route")

def test_invalid_route_rejected(monkeypatch):
    import json
    from pathlib import Path
    import agent.planner as planner_module

    scene_path = Path("datasets/case_a.json")

    with open(scene_path, "r") as file:
        scene = json.load(file)

    invalid_route = [
        scene["start"],
        scene["goal"]
    ]

    monkeypatch.setattr(
        planner_module,
        "generate_routes",
        lambda *args: [invalid_route]
    )

    agent = PlannerAgent()
    routes = agent.plan_routes(scene)

    assert routes == []

def test_simulated_tool_failure(monkeypatch):
    import json
    from pathlib import Path
    import pytest
    import agent.planner as planner_module

    with open("datasets/case_a.json", "r") as file:
        scene = json.load(file)

    def failing_tool(*args):
        raise RuntimeError("Simulated tool failure")

    monkeypatch.setattr(
        planner_module,
        "generate_routes",
        failing_tool
    )

    agent = PlannerAgent()

    with pytest.raises(RuntimeError, match="Simulated tool failure"):
        agent.plan_routes(scene)
