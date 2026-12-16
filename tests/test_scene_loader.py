import pytest

from tools.scene_loader import load_scene


def test_malformed_scene_json(tmp_path):
    scene_file = tmp_path / "invalid.json"
    scene_file.write_text("{invalid json")

    with pytest.raises(ValueError, match="Malformed scene JSON"):
        load_scene(scene_file)


def test_missing_required_field(tmp_path):
    scene_file = tmp_path / "incomplete.json"

    scene_file.write_text('{"id": "TEST"}')

    with pytest.raises(ValueError, match="Missing required field"):
        load_scene(scene_file)
