"""FormSlot, the family's codebase memory for agents, reached over MCP on stdio as its own program. Android builds carry it as
jniLibs/arm64-v8a/libformslot.so (GPL-3.0, never linked into form.ext); FORMEXT_FORMSLOT_BIN names it. On a computer a
formslot on PATH is used when there is one. One process per engine, started on first use, stopped with the engine."""

from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import threading

from app import __version__
from app.services.outside_env import outside_env

PROTOCOL = "2025-11-25"
WAIT = 60.0
_lock = threading.Lock()
_held: dict = {}


class FormSlotError(RuntimeError):
    pass


def program() -> str | None:
    given = os.environ.get("FORMEXT_FORMSLOT_BIN", "")
    if given and os.path.isfile(given) and os.access(given, os.X_OK):
        return given
    return shutil.which("formslot")


def _send(proc: subprocess.Popen, message: dict) -> None:
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()


def _read(proc: subprocess.Popen, answers: dict, arrived: threading.Condition) -> None:
    for line in proc.stdout:
        try:
            got = json.loads(line)
        except ValueError:
            continue
        if not isinstance(got, dict) or not isinstance(got.get("id"), int):
            continue
        with arrived:
            if got["id"] in answers:
                answers[got["id"]] = got
                arrived.notify_all()
    with arrived:
        arrived.notify_all()


def _answer(proc: subprocess.Popen, mid: int) -> dict:
    answers, arrived = _held["answers"], _held["arrived"]
    with arrived:
        arrived.wait_for(lambda: answers.get(mid) is not None or proc.poll() is not None, WAIT)
        answer = answers.pop(mid, None)
    if answer is None:
        stop()
        raise FormSlotError("FormSlot gave no answer in time, so it was stopped; it starts again on the next call")
    if "error" in answer:
        raise FormSlotError(str((answer["error"] or {}).get("message") or answer["error"]))
    return answer.get("result") or {}


def _process() -> subprocess.Popen:
    proc = _held.get("proc")
    if proc is not None and proc.poll() is None:
        return proc
    path = program()
    if not path:
        raise FormSlotError("FormSlot is not in this build")
    proc = subprocess.Popen([path, "mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1, env=outside_env())
    answers: dict = {0: None}
    arrived = threading.Condition()
    _held.update(proc=proc, next=1, answers=answers, arrived=arrived)
    threading.Thread(target=_read, args=(proc, answers, arrived), name="formslot-reader", daemon=True).start()
    _send(proc, {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": "form.ext", "version": __version__}}})
    _held["server"] = _answer(proc, 0).get("serverInfo")
    _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
    return proc


def _call(method: str, params: dict) -> dict:
    with _lock:
        proc = _process()
        mid = _held["next"]
        _held["next"] = mid + 1
        with _held["arrived"]:
            _held["answers"][mid] = None
        _send(proc, {"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
        return _answer(proc, mid)


def status() -> dict:
    path = program()
    if not path:
        return {"available": False, "said": "FormSlot is not in this build.", "tools": []}
    try:
        tools = _call("tools/list", {}).get("tools") or []
    except (FormSlotError, OSError) as exc:
        return {"available": False, "said": f"FormSlot did not start: {exc}", "tools": []}
    return {"available": True, "server": _held.get("server"), "tools": [{"name": t.get("name"), "description": t.get("description", "")} for t in tools if isinstance(t, dict)]}


def call(name: str, args: dict) -> dict:
    return _call("tools/call", {"name": name, "arguments": args})


def stop() -> None:
    proc = _held.pop("proc", None)
    if proc is not None and proc.poll() is None:
        proc.terminate()


atexit.register(stop)
