"""Runs a registry clone's tools/check.py in a process of its own: a clean environment with a scratch home, a time limit,
its output kept, and the whole process tree stopped when the limit passes."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from app.services import paths, registry_check_worker
from app.services.workspace import WorkspaceError

TIMEOUT_VAR = "FORMEXT_REGISTRY_CHECK_TIMEOUT"
TIMEOUT = 300.0
OUTPUT_LIMIT = 64_000
STOP_WAIT = 5
WINDOWS = sys.platform == "win32"
PASSED_VARS = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "TZ", "TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT")


def timeout() -> float:
    raw = os.environ.get(TIMEOUT_VAR, "").strip()
    try:
        value = float(raw) if raw else TIMEOUT
    except ValueError:
        return TIMEOUT
    return value if value > 0 else TIMEOUT


def child_env(home: Path, base: dict | None = None) -> dict:
    source = os.environ if base is None else base
    env = {k: source[k] for k in PASSED_VARS if source.get(k)}
    env.update({
        "HOME": str(home),
        "USERPROFILE": str(home),
        "APPDATA": str(home / "AppData" / "Roaming"),
        "LOCALAPPDATA": str(home / "AppData" / "Local"),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "XDG_CACHE_HOME": str(home / ".cache"),
        "npm_config_cache": str(home / ".npm"),
        "GIT_TERMINAL_PROMPT": "0",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
    })
    return env


def command(script: Path, checkout: Path, folder: Path, url: str, answer: Path) -> list[str]:
    args = [str(script), str(checkout), str(folder), url, str(answer)]
    if paths.frozen():
        return [sys.executable, "registry-check", *args]
    return [sys.executable, "-I", registry_check_worker.__file__, *args]


def _stop(proc: subprocess.Popen) -> None:
    if WINDOWS:
        if proc.poll() is None:
            try:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=STOP_WAIT * 2, check=False)
            except (OSError, subprocess.SubprocessError):
                pass
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
    try:
        proc.kill()
    except OSError:
        pass
    try:
        proc.wait(timeout=STOP_WAIT)
    except subprocess.TimeoutExpired:
        pass


def _start(argv: list[str], cwd: Path, env: dict, log) -> subprocess.Popen:
    flags = (getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)) if WINDOWS else 0
    return subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                            start_new_session=not WINDOWS, creationflags=flags)


def _output(log: Path) -> str:
    try:
        data = log.read_bytes()
    except OSError:
        return ""
    text = data[-OUTPUT_LIMIT:].decode("utf-8", errors="replace").strip()
    return ("(earlier output cut)\n" + text) if len(data) > OUTPUT_LIMIT else text


def _seconds(value: float) -> str:
    shown = f"{value:g}"
    return f"{shown} second" + ("" if shown == "1" else "s")


def run(script: Path, checkout: Path, folder: Path, url: str) -> tuple[dict, str]:
    """The script's answer ({name, passed, errors, notes, probe_notes}) and everything it printed."""
    limit = timeout()
    with tempfile.TemporaryDirectory(prefix="formext-registry-check-", ignore_cleanup_errors=True) as tmp:
        box = Path(tmp)
        home = box / "home"
        home.mkdir()
        answer, log_path = box / "answer.json", box / "output.txt"
        try:
            with open(log_path, "wb") as log:
                proc = _start(command(script, checkout, folder, url, answer), checkout, child_env(home), log)
                try:
                    code = proc.wait(timeout=limit)
                except subprocess.TimeoutExpired:
                    _stop(proc)
                    raise WorkspaceError(f"the registry's tools/check.py in {checkout} did not finish within {_seconds(limit)}, so it was stopped") from None
        except OSError as e:
            raise WorkspaceError(f"the registry's tools/check.py in {checkout} could not be started ({e})") from None
        _stop(proc)
        output = _output(log_path)
        try:
            out = json.loads(answer.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            tail = output.splitlines()[-1] if output else f"exit code {code}"
            raise WorkspaceError(f"the registry's tools/check.py in {checkout} could not run on the folder ({tail})") from None
    if not isinstance(out, dict) or out.get("error"):
        reason = out.get("error") if isinstance(out, dict) else "no answer"
        raise WorkspaceError(f"the registry's tools/check.py in {checkout} could not run on the folder ({reason})")
    return out, output
