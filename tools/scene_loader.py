
import json


def load_scene(file_path):
    """
    Load and validate scene information from a JSON file.
    """

    try:
        with open(file_path, "r") as file:
            scene = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError("Malformed scene JSON") from error

    required_fields = [
        "id",
        "bounds",
        "start",
        "goal",
        "max_altitude",
        "max_distance",
        "clearance",
        "obstacles",
        "preference"
    ]

    for field in required_fields:
        if field not in scene:
            raise ValueError(f"Missing required field: {field}")

    if scene["preference"] not in ("shortest", "clearance"):
        raise ValueError("Invalid scene preference")

    return scene


if __name__ == "__main__":

    scene = load_scene("datasets/case_a.json")

    print("Scene Loaded Successfully!")
    print(scene)
