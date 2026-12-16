
import json
import os
import re
from datetime import datetime

from tools.route_generator import generate_routes
from tools.validator import validate_route
from tools.route_selector import select_best_routes


MAX_ATTEMPTS = 12
MAX_TOOL_RETRIES = 3


def write_log(event, details):
    os.makedirs("logs", exist_ok=True)

    entry = {
        "timestamp": datetime.now().isoformat(),
        "event": event,
        "details": details
    }

    with open("logs/planning.log", "a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")


class PlannerAgent:

    def __init__(self, llm_client=None):
        self.name = "Vavatek Navigation Planner"
        self.llm_client = llm_client
        self.last_attempts = 0

    def interpret_request(self, request, scene=None):

        default_preference = (
            scene.get("preference", "shortest")
            if scene else "shortest"
        )

        constraints = {
            "preference": default_preference,
            "max_altitude": None,
            "max_distance": None
        }

        if self.llm_client is None:
            write_log("request_understood", {
                "constraints": constraints,
                "source": "default"
            })
            return constraints

        current_altitude = (
            scene.get("max_altitude") if scene else None
        )
        current_distance = (
            scene.get("max_distance") if scene else None
        )

        prompt = f"""
You are a drone navigation request interpreter.

User request:
{request}

Current maximum altitude: {current_altitude}
Current maximum distance: {current_distance}
Default preference: {default_preference}

Extract the user's requested navigation constraints.

Return ONLY a JSON object in this format:
{{
  "preference": "shortest",
  "max_altitude": null,
  "max_distance": null
}}

Rules:
- Use "shortest" for shortest route.
- Use "clearance" for greatest or maximum obstacle clearance.
- Set max_altitude to a number only if the user specifies a new altitude limit.
- Set max_distance to a number only if the user specifies a distance limit.
- Otherwise use null for both values.
- Do not invent constraints.
- Return JSON only.
"""

        response = self.llm_client.generate_response(prompt)

        match = re.search(r"\{.*\}", response, re.DOTALL)

        if not match:
            raise ValueError("LLM did not return valid JSON")

        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError as error:
            raise ValueError("LLM returned malformed JSON") from error

        preference = data.get("preference", default_preference)

        if preference not in ("shortest", "clearance"):
            raise ValueError("Invalid LLM preference")

        constraints["preference"] = preference

        for key in ("max_altitude", "max_distance"):
            value = data.get(key)

            if value is not None:
                if not isinstance(value, (int, float)) or isinstance(value, bool):
                    raise ValueError(f"Invalid {key} constraint")

                if value <= 0:
                    raise ValueError(f"{key} must be positive")

                constraints[key] = float(value)

        write_log("request_understood", {
            "constraints": constraints,
            "source": "llm"
        })

        return constraints

    def understand_request(self, request, default_preference="shortest"):

        constraints = self.interpret_request(
            request,
            {"preference": default_preference}
        )

        return constraints["preference"]

    def plan_routes(self, scene, request=None):

        self.last_attempts = 0

        constraints = self.interpret_request(
            request or "Find the best safe route",
            scene
        )

        scene["preference"] = constraints["preference"]

        if constraints["max_altitude"] is not None:
            scene["max_altitude"] = min(
                scene["max_altitude"],
                constraints["max_altitude"]
            )

        if constraints["max_distance"] is not None:
            scene["max_distance"] = min(
                scene["max_distance"],
                constraints["max_distance"]
            )

        start = tuple(scene["start"])
        goal = tuple(scene["goal"])

        bounds_min = tuple(scene["bounds"]["min"])
        bounds_max = tuple(scene["bounds"]["max"])

        obstacles = scene["obstacles"]

        max_altitude = scene["max_altitude"]
        max_distance = scene["max_distance"]
        clearance = scene["clearance"]

        valid_routes = []
        rejected_routes = []
        seen_routes = set()

        while self.last_attempts < MAX_ATTEMPTS and len(valid_routes) < 3:

            self.last_attempts += 1

            write_log("route_generation_started", {
                "attempt": self.last_attempts,
                "start": start,
                "goal": goal,
                "obstacle_count": len(obstacles)
            })

            routes = None

            for retry in range(MAX_TOOL_RETRIES + 1):
                try:
                    routes = generate_routes(
                        start,
                        goal,
                        obstacles,
                        bounds_min,
                        bounds_max,
                        max_altitude,
                        clearance
                    )
                    break

                except Exception as error:
                    write_log("tool_retry", {
                        "attempt": self.last_attempts,
                        "retry": retry + 1,
                        "error": str(error)
                    })

                    if retry == MAX_TOOL_RETRIES:
                        write_log("tool_failure", {
                            "attempt": self.last_attempts,
                            "error": str(error)
                        })
                        raise

            write_log("route_generation_completed", {
                "attempt": self.last_attempts,
                "candidate_routes": len(routes)
            })

            for index, route in enumerate(routes, start=1):

                result = validate_route(
                    route,
                    bounds_min,
                    bounds_max,
                    max_altitude,
                    max_distance,
                    clearance,
                    obstacles
                )

                signature = tuple(tuple(point) for point in route)

                if result["valid"] and signature not in seen_routes:

                    seen_routes.add(signature)

                    valid_routes.append({
                        "waypoints": route,
                        "length_m": result["length_m"],
                        "min_clearance_m": result["min_clearance_m"]
                    })

                    write_log("route_validation", {
                        "attempt": self.last_attempts,
                        "route_id": f"route_{len(valid_routes)}",
                        "status": "valid",
                        "length_m": result["length_m"],
                        "min_clearance_m": result["min_clearance_m"]
                    })

                elif not result["valid"]:

                    rejected_routes.append({
                        "route_id": f"attempt_{self.last_attempts}_route_{index}",
                        "errors": result["errors"]
                    })

                    write_log("route_validation", {
                        "attempt": self.last_attempts,
                        "route_id": f"attempt_{self.last_attempts}_route_{index}",
                        "status": "invalid",
                        "errors": result["errors"]
                    })

            write_log("attempt_completed", {
                "attempt": self.last_attempts,
                "valid_routes_found": len(valid_routes)
            })

        selected_routes = select_best_routes(
            valid_routes,
            scene["preference"]
        )

        write_log("decision_summary", {
            "preference": scene["preference"],
            "attempts": self.last_attempts,
            "valid_routes": len(valid_routes),
            "rejected_routes": len(rejected_routes),
            "selected_routes": len(selected_routes)
        })

        return selected_routes


if __name__ == "__main__":

    with open("datasets/case_a.json", "r", encoding="utf-8") as file:
        scene = json.load(file)

    agent = PlannerAgent()

    best_routes = agent.plan_routes(scene)

    print("Best Valid Routes:")
    print("Attempts:", agent.last_attempts)

    for route in best_routes:
        print(route)
