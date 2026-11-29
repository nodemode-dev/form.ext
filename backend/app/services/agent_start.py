"""How form.ext starts an agent program. On Windows a .cmd or .bat launcher would go through the command interpreter, which reads
its own special characters in the words, so an npm launcher is followed to the node script or program it runs and that is started
directly; any other launcher is started through the interpreter only when every word is plain."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from app.services import agent_lookup

SHIM_TARGET = re.compile(r'"%dp0%\\([^"%]+)"\s+%\*')
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
SPECIAL = set('&|<>^()!')


class RefusedWord(OSError):
    pass


def _shim(path: str, env: dict) -> list[str] | None:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = SHIM_TARGET.findall(text)
    if not found:
        return None
    folder = Path(path).parent
    target = folder / found[-1].replace("\\", os.sep)
    if not target.is_file():
        return None
    if target.suffix.lower() == ".exe":
        return [str(target)]
    beside = folder / "node.exe"
    node = str(beside) if beside.is_file() else shutil.which("node", path=env.get("PATH"))
    return [node, str(target)] if node else None


def plain(word: str) -> bool:
    if CONTROL.search(word) or "%" in word or '"' in word:
        return False
    quoted = not word or " " in word or "\t" in word
    return quoted or not (SPECIAL & set(word))


def start_argv(cmd: list, env: dict | None = None, platform: str | None = None) -> list[str]:
    words = [str(c) for c in cmd]
    env = os.environ if env is None else env
    if not (agent_lookup.windows(platform) and words and words[0].lower().endswith((".cmd", ".bat"))):
        return agent_lookup.start_argv(words, env, platform)
    direct = _shim(words[0], env)
    if direct:
        return [*direct, *words[1:]]
    bad = next((w for w in words if not plain(w)), None)
    if bad is not None:
        raise RefusedWord(f"{Path(words[0]).name} is a command script, and one of its words cannot be passed to it safely (a control character, %, a double quote, or one of & | < > ^ ( ) ! outside a quoted word)")
    return agent_lookup.start_argv(words, env, platform)


def run(cmd: list, env: dict, timeout: float = 15.0, platform: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(start_argv(cmd, env, platform), capture_output=True, text=True, errors="replace", timeout=timeout, env=env, stdin=subprocess.DEVNULL)
