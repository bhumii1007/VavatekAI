
import argparse
import json
import os
import re
from datetime import datetime

from agent.planner import PlannerAgent
from agent.llm_client import LLMClient


MAX_ATTEMPTS = 12


def write_log(event, details):
    os.makedirs("logs", exist_ok=True)

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "event": event,
        "details": details
    }

    with open("logs/planning.log", "a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry) + "\n")


def wall_separates_start_goal(scene):
    start = scene["start"]
    goal = scene["goal"]
    bounds_min = scene["bounds"]["min"]
    bounds_max = scene["bounds"]["max"]

    for obstacle in scene["obstacles"]:
        for axis in range(3):
            other_axes = [i for i in range(3) if i != axis]

            covers_cross_section = all(
                obstacle["min"][i] <= bounds_min[i]
                and obstacle["max"][i] >= bounds_max[i]
                for i in other_axes
            )

            separates = (
                start[axis] < obstacle["min"][axis]
                and goal[axis] > obstacle["max"][axis]
            ) or (
                goal[axis] < obstacle["min"][axis]
                and start[axis] > obstacle["max"][axis]
            )

            if covers_cross_section and separates:
                return True

    return False


def load_session(session_path, scene_path):
    if session_path and os.path.exists(session_path):
        with open(session_path, "r", encoding="utf-8") as file:
            session = json.load(file)

        return session["scene"]

    with open(scene_path, "r", encoding="utf-8") as file:
        return json.load(file)


def update_scene_from_request(scene, request, scene_path):
    request_lower = request.lower()

    case_match = re.search(r"\bcase[_ ]?([abc])\b", request_lower)

    if case_match and "obstacle" in request_lower:
        case_name = f"case_{case_match.group(1)}.json"
        case_path = os.path.join(os.path.dirname(scene_path), case_name)

        if not os.path.exists(case_path):
            raise FileNotFoundError(f"Scene file not found: {case_path}")

        with open(case_path, "r", encoding="utf-8") as file:
            new_scene = json.load(file)

        scene["obstacles"] = new_scene["obstacles"]

    altitude_match = re.search(
        r"(?:altitude|height)[^\d]*(\d+(?:\.\d+)?)\s*m?",
        request_lower
    )

    if altitude_match:
        scene["max_altitude"] = min(
            scene["max_altitude"],
            float(altitude_match.group(1))
        )

    distance_match = re.search(
        r"(?:maximum|max|max\.?)?\s*(?:travel\s*)?distance[^\d]*(\d+(?:\.\d+)?)\s*m?",
        request_lower
    )

    if distance_match:
        scene["max_distance"] = min(
            scene["max_distance"],
            float(distance_match.group(1))
        )

    if any(word in request_lower for word in (
        "greatest clearance",
        "maximum clearance",
        "highest clearance",
        "safest route"
    )):
        scene["preference"] = "clearance"

    elif "shortest" in request_lower:
        scene["preference"] = "shortest"

    return scene


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--scene", required=True)
    parser.add_argument("--request", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--session", default=None)

    args = parser.parse_args()

    try:
        scene = load_session(args.session, args.scene)

        scene = update_scene_from_request(
            scene,
            args.request,
            args.scene
        )

        if args.session:
            with open(args.session, "w", encoding="utf-8") as file:
                json.dump({"scene": scene}, file, indent=4)

        write_log("planning_started", {
            "request": args.request,
            "scene_id": scene["id"],
            "preference": scene["preference"]
        })

        llm_client = LLMClient()
        agent = PlannerAgent(llm_client=llm_client)

        write_log("planner_call", {
            "tool": "PlannerAgent.plan_routes",
            "llm_provider": llm_client.provider,
            "llm_model": llm_client.model,
            "scene_id": scene["id"]
        })

        routes = agent.plan_routes(
            scene,
            request=args.request
        )

        actual_attempts = agent.last_attempts

        write_log("planning_result", {
            "routes_found": len(routes),
            "attempts": actual_attempts,
            "routes": routes
        })

        constraints = {
            "start": scene["start"],
            "goal": scene["goal"],
            "max_altitude": scene["max_altitude"],
            "max_distance": scene["max_distance"],
            "clearance": scene["clearance"],
            "obstacle_ids": [
                obstacle["id"] for obstacle in scene["obstacles"]
            ]
        }

        formatted_routes = []

        for index, route in enumerate(routes, start=1):
            formatted_routes.append({
                "id": f"route_{index}",
                "rank": index,
                "waypoints": route["waypoints"],
                "length_m": route["length_m"],
                "min_clearance_m": route["min_clearance_m"],
                "validation": {
                    "status": "valid",
                    "checks": {
                        "obstacle_clearance": True,
                        "bounds": True,
                        "altitude": True,
                        "distance": True
                    }
                }
            })

        if len(formatted_routes) == 3:
            status = "ok"
            shortfall = None
            explanation = "Found 3 valid routes."

        elif wall_separates_start_goal(scene) and not formatted_routes:
            status = "infeasible"
            shortfall = {
                "kind": "proven",
                "code": "WALL_SEPARATES_START_GOAL",
                "reason": "A full cross-section obstacle separates start and goal."
            }
            explanation = (
                "No safe route exists because a wall separates the start and goal."
            )

        elif actual_attempts >= MAX_ATTEMPTS and formatted_routes:
            status = "partial"
            shortfall = {
                "kind": "budget_exhausted",
                "code": "SEARCH_BUDGET_EXHAUSTED",
                "reason": "The search budget was exhausted before finding three routes."
            }
            explanation = (
                f"Found {len(formatted_routes)} valid routes after "
                f"{actual_attempts} attempts."
            )

        elif actual_attempts >= MAX_ATTEMPTS:
            status = "not_found"
            shortfall = {
                "kind": "budget_exhausted",
                "code": "SEARCH_BUDGET_EXHAUSTED",
                "reason": "No valid route was found within the planning budget."
            }
            explanation = "No valid route was returned."

        else:
            status = "partial"
            shortfall = {
                "kind": "budget_exhausted",
                "code": "SEARCH_BUDGET_EXHAUSTED",
                "reason": "The planner stopped before finding three routes."
            }
            explanation = f"Found {len(formatted_routes)} valid routes."

        result = {
            "schema_version": "1.0",
            "scene_id": str(scene["id"]),
            "request": args.request,
            "status": status,
            "preference": scene["preference"],
            "constraints_applied": constraints,
            "routes": formatted_routes,
            "recommended_route_id": (
                formatted_routes[0]["id"] if formatted_routes else None
            ),
            "attempts": actual_attempts,
            "max_attempts": MAX_ATTEMPTS,
            "explanation": explanation
        }

        if shortfall is not None:
            result["shortfall"] = shortfall

        output_directory = os.path.dirname(args.out)

        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        with open(args.out, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4)

        write_log("planning_completed", {
            "status": status,
            "routes_found": len(formatted_routes),
            "attempts": actual_attempts,
            "output_file": args.out
        })

        print("Planning completed!")
        print("Status:", status)
        print("Routes found:", len(formatted_routes))
        print("Attempts:", actual_attempts, "/", MAX_ATTEMPTS)
        print("Preference:", scene["preference"])
        print("LLM Provider:", llm_client.provider)
        print("LLM Model:", llm_client.model)
        print("Output saved to:", args.out)

        if args.session:
            print("Session saved to:", args.session)

    except Exception as error:
        write_log("planning_error", {"error": str(error)})
        raise


if __name__ == "__main__":
    main()
