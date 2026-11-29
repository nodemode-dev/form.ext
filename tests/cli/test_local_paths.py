import json

import pytest

from .conftest import cli, cli_json, make_home

CHECK = "from pathlib import Path\nPath(__file__).with_name('ran.txt').write_text('ran', encoding='utf-8')\nraise SystemExit(0)\n"


@pytest.fixture(scope="module")
def studio(tmp_path_factory):
    home = make_home(tmp_path_factory.mktemp("paths"), "allowed")
    made = cli(home, "new", "Path Board", "--app", "formwav", "--starter", "panel")
    assert made.returncode == 0, made.stderr
    return home


def saved_settings(home):
    try:
        return json.loads((home / "settings.json").read_text(encoding="utf-8"))
    except OSError:
        return {}


def test_a_checkout_given_to_submit_is_used_for_that_submit_and_not_saved(studio, tmp_path):
    clone = tmp_path / "my-registry"
    (clone / "tools").mkdir(parents=True)
    (clone / "tools" / "check.py").write_text(CHECK, encoding="utf-8")
    cli(studio, "submit", "path-board", "--checkout", str(clone))
    assert (clone / "tools" / "ran.txt").read_text(encoding="utf-8") == "ran"
    assert (saved_settings(studio).get("registry") or {}).get("checkout", "") == ""


def test_package_refuses_to_write_over_a_file_that_is_not_a_formpkg(studio, tmp_path):
    keep = tmp_path / "notes.txt"
    keep.write_text("my notes\n", encoding="utf-8")
    code, answer = cli_json(studio, "package", "path-board", "--out", str(keep))
    assert code != 0
    assert ".formpkg" in answer["error"]
    assert keep.read_text(encoding="utf-8") == "my notes\n"


def test_package_saves_to_a_file_name_ending_in_formpkg(studio, tmp_path):
    target = tmp_path / "board.formpkg"
    code, answer = cli_json(studio, "package", "path-board", "--out", str(target))
    assert code == 0
    assert answer["saved"] == str(target.resolve())
    assert target.read_bytes()[:2] == b"PK"
    assert [p.name for p in tmp_path.iterdir()] == ["board.formpkg"]


def test_package_saves_into_a_new_folder_named_with_a_trailing_slash(studio, tmp_path):
    folder = tmp_path / "builds"
    code, answer = cli_json(studio, "package", "path-board", "--out", str(folder) + "/")
    assert code == 0
    saved = [p.name for p in folder.iterdir()]
    assert len(saved) == 1 and saved[0].endswith(".formpkg")
    assert answer["saved"] == str((folder / saved[0]).resolve())
