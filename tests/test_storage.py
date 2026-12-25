import json

import pytest

from storage import SaveManager


def test_save_and_load(tmp_path):
    path = tmp_path / "bunker_save.json"
    manager = SaveManager(path)
    state = {"room": "airlock", "flashlight_charge": 100}
    manager.save(state)
    loaded = manager.load()
    assert loaded == state


def test_load_missing_file(tmp_path):
    manager = SaveManager(tmp_path / "missing.json")
    with pytest.raises(FileNotFoundError):
        manager.load()


def test_load_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not valid json", encoding="utf-8")
    manager = SaveManager(path)
    with pytest.raises(ValueError):
        manager.load()


def test_load_non_dict_json(tmp_path):
    path = tmp_path / "list.json"
    path.write_text(json.dumps([1, 2, 3]), encoding="utf-8")
    manager = SaveManager(path)
    with pytest.raises(ValueError):
        manager.load()