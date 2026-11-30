import os
import sys
import time
from pathlib import Path

import pytest

from .conftest import PNG, make_remote

SHOT = {"docs/screenshot.png": {"base64": PNG}}
SCRIPT = """import os, subprocess, sys, time
from pathlib import Path


class Result:
    def __init__(self, name):
        self.name, self.passed, self.errors, self.notes = name, [], [], []


class registry:
    @staticmethod
    def load_blocklist():
        return set(), None


def published_index(url, probe):
    probe.notes.append("index read")
    return {{}}


def check_extension(folder, args, published, base, changed, blocked):
    r = Result("extensions/" + folder.name)
    r.passed.append("ran")
{body}
    return r
"""


def registry_with(remotes, body: str) -> None:
    lines = "\n".join("    " + line for line in body.strip("\n").splitlines())
    make_remote(remotes, "form.ext-registry", {"tools/check.py": SCRIPT.format(body=lines)})


def submit(client, pid):
    return client.post(f"/api/publish/{pid}/registry")


def notes(out) -> dict:
    found = {}
    for line in out["checks"]["report"].splitlines():
        text = line.strip()
        if text.startswith("note  ") and "=" in text:
            key, _, value = text[6:].partition("=")
            found[key] = value
    return found


def gone(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def test_the_registry_check_runs_in_a_process_of_its_own_and_its_result_is_reported(client, make_project, remotes):
    registry_with(remotes, 'r.notes.append(f"pid={os.getpid()}")')
    p = make_project(files=SHOT)
    res = submit(client, p["id"])
    assert res.status_code == 200, res.text
    out = res.json()
    assert out["checks"]["by"] == "registry"
    assert out["checks"]["ok"] is True
    assert "ok    ran" in out["checks"]["report"]
    assert "note: index read" in out["checks"]["report"]
    assert int(notes(out)["pid"]) != os.getpid()
    assert "process of its own" in out["checks"]["note"]


def test_the_registry_check_gets_none_of_the_engines_secrets_and_a_scratch_home(client, make_project, remotes, monkeypatch):
    monkeypatch.setenv("FORMEXT_EXAMPLE_API_KEY", "value-only-the-engine-has")
    monkeypatch.setenv("GH_TOKEN", "value-only-the-engine-has")
    registry_with(remotes, """
r.notes.append("names=" + ",".join(sorted(os.environ)))
r.notes.append("home=" + os.environ.get("HOME", ""))
if "value-only-the-engine-has" in os.environ.values():
    r.errors.append("an engine secret reached the check")
""")
    p = make_project(files=SHOT)
    res = submit(client, p["id"])
    assert res.status_code == 200, res.text
    out = res.json()
    assert out["checks"]["ok"] is True, out["checks"]["report"]
    seen = notes(out)
    names = set(seen["names"].split(","))
    assert "FORMEXT_EXAMPLE_API_KEY" not in names and "GH_TOKEN" not in names
    assert "value-only-the-engine-has" not in out["checks"]["report"]
    assert seen["home"] and seen["home"] != os.environ["HOME"]
    assert not Path(seen["home"]).exists()


def test_a_registry_check_cannot_change_the_engines_own_environment(client, make_project, remotes):
    registry_with(remotes, """
os.environ["FORMEXT_SET_BY_A_CHECK"] = "1"
sys.modules["json"] = None
""")
    p = make_project(files=SHOT)
    try:
        res = submit(client, p["id"])
        assert "FORMEXT_SET_BY_A_CHECK" not in os.environ
        assert sys.modules.get("json") is not None
    finally:
        os.environ.pop("FORMEXT_SET_BY_A_CHECK", None)
        if sys.modules.get("json") is None:
            sys.modules.pop("json", None)
    assert res.status_code == 200, res.text
    assert client.get(f"/api/publish/{p['id']}").status_code == 200


def test_what_the_check_and_the_programs_it_starts_print_is_kept_in_the_report(client, make_project, remotes):
    registry_with(remotes, """
print("said on standard output")
print("said on standard error", file=sys.stderr)
subprocess.run([sys.executable, "-c", "print('said by a program the check started')"], check=True)
""")
    p = make_project(files=SHOT)
    res = submit(client, p["id"])
    assert res.status_code == 200, res.text
    report = res.json()["checks"]["report"]
    assert "said on standard output" in report
    assert "said on standard error" in report
    assert "said by a program the check started" in report


@pytest.mark.skipif(os.name == "nt", reason="the stopped programs are looked up with os.kill(pid, 0), which ends a program on Windows")
def test_a_registry_check_over_its_time_limit_is_stopped_with_the_programs_it_started(client, make_project, remotes, monkeypatch):
    monkeypatch.setenv("FORMEXT_REGISTRY_CHECK_TIMEOUT", "1")
    registry_with(remotes, """
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
(folder.parent / (folder.name + ".pids")).write_text(f"{os.getpid()} {child.pid}")
time.sleep(20)
""")
    p = make_project(files=SHOT)
    started = time.monotonic()
    res = submit(client, p["id"])
    took = time.monotonic() - started
    assert res.status_code == 400, res.text
    assert "did not finish within 1 second, so it was stopped" in res.json()["detail"]
    assert took < 15
    folder = Path(client.get(f"/api/publish/{p['id']}").json()["registry"]["folder"])
    pids = [int(n) for n in (folder.parent / (folder.name + ".pids")).read_text().split()]
    deadline = time.monotonic() + 5
    while not all(gone(n) for n in pids) and time.monotonic() < deadline:
        time.sleep(0.1)
    assert all(gone(n) for n in pids)


def test_on_windows_a_finished_registry_check_answers_even_where_taskkill_cannot_run(client, make_project, remotes, monkeypatch):
    from app.services import registry_check

    monkeypatch.setattr(registry_check, "WINDOWS", True)
    registry_with(remotes, 'r.notes.append("finished=yes")')
    p = make_project(files=SHOT)
    res = submit(client, p["id"])
    assert res.status_code == 200, res.text
    assert notes(res.json())["finished"] == "yes"


def test_on_windows_a_registry_check_over_its_time_limit_is_still_stopped_where_taskkill_cannot_run(client, make_project, remotes, monkeypatch):
    from app.services import registry_check

    monkeypatch.setattr(registry_check, "WINDOWS", True)
    monkeypatch.setenv("FORMEXT_REGISTRY_CHECK_TIMEOUT", "1")
    registry_with(remotes, "time.sleep(20)")
    p = make_project(files=SHOT)
    started = time.monotonic()
    res = submit(client, p["id"])
    assert time.monotonic() - started < 15
    assert res.status_code == 400, res.text
    assert "did not finish within 1 second, so it was stopped" in res.json()["detail"]


def test_a_registry_check_missing_a_function_it_needs_is_refused_with_a_sentence(client, make_project, remotes):
    make_remote(remotes, "form.ext-registry", {"tools/check.py": "def published_index(url, probe):\n    return {}\n"})
    p = make_project(files=SHOT)
    res = submit(client, p["id"])
    assert res.status_code == 400
    detail = res.json()["detail"]
    assert "could not run on the folder" in detail
    assert "AttributeError" in detail or "Result" in detail
