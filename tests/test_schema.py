import json
from pathlib import Path
from jsonschema import validate


def test_all_results_match_schema():
    project_root = Path(__file__).resolve().parent.parent

    schema_path = project_root / "schema" / "result.schema.json"

    with open(schema_path, "r") as file:
        schema = json.load(file)

    for case in ["case_a", "case_b", "case_c"]:
        result_path = (
            project_root / "results" / f"{case}_result.json"
        )

        with open(result_path, "r") as file:
            result = json.load(file)

        validate(instance=result, schema=schema)