"""The agent programs the Studio can run in a terminal tab: Claude Code (services/claude_code.py), Codex, Cursor's agent,
Antigravity (agy) and Grok (grok), each found by the family's finder (services/agent_lookup.py). One status answer for all five,
and the launch of the last four. Such a tab gets its own tab token in the child's environment (FORMEXT_INAPP_TOKEN, with FORMEXT_URL
and FORMEXT_MCP_URL beside it), never on a command line, and the token stops counting when the tab closes. Antigravity and Grok
read their MCP servers from a file, so their tabs run in form.ext's own folder inside the data folder and get the entry formext_tab
there, taken out again when the tab closes. A plain Terminal tab gets none."""

import json
import os
import secrets
import threading
import time
from pathlib import Path

from app.services import agent_lookup, claude_code, consent, paths, terminal

TOKEN_VAR = "FORMEXT_INAPP_TOKEN"
PROGRAMS = {
    "codex": {"bin": "codex", "title": "Codex", "install": agent_lookup.install("codex")},
    "cursor": {"bin": "cursor-agent", "title": "Cursor", "install": agent_lookup.install("cursor")},
    "antigravity": {"bin": "agy", "title": "Antigravity", "install": agent_lookup.install("antigravity")},
    "grok": {"bin": "grok", "title": "Grok", "install": agent_lookup.install("grok")},
}
TABS = ("codex", "cursor", "antigravity", "grok")
OWN_FOLDER = ("antigravity", "grok")
TITLES = {"claude": "Claude Code", **{kind: p["title"] for kind, p in PROGRAMS.items()}}
TAB_HEADER = "X-Formext-Inapp"
_cache: dict = {"at": 0.0, "value": None}


def find(kind: str) -> str | None:
    return claude_code.located(kind).path


def tab_folder(kind: str) -> Path:
    """The working folder of a program that reads its MCP servers from a file in its workspace (Antigravity, Grok): form.ext's own,
    inside the data folder, so a tab's token is never written into a folder of the person's extension project."""
    folder = paths.home() / "agent-tabs" / kind
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _mcp_file(folder: Path) -> Path:
    return folder / ".mcp.json" if folder.name == "grok" else folder / ".agents" / "mcp_config.json"


def _entry(folder: Path, port: int, token: str) -> dict:
    url = terminal.engine_url(port) + "/mcp"
    if folder.name == "grok":
        return {"type": "http", "url": url, "headers": {TAB_HEADER: token}}
    return {"serverUrl": url, "headers": {TAB_HEADER: token}}


def _servers(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise OSError(f"{path} is not an MCP servers file form.ext can read, so it was left alone")
    return data


def _replace(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    os.replace(part, path)


def write_tab_entry(folder: Path, port: int, token: str) -> None:
    """The tab's own entry, formext_tab, in [folder]/.agents/mcp_config.json (Antigravity) or [folder]/.mcp.json in Claude Code's
    form (Grok): the engine's address and the tab's token. Every other entry and key in the file is kept; the file is replaced
    whole and is the user's alone."""
    path = _mcp_file(folder)
    data = _servers(path)
    data.setdefault("mcpServers", {})[claude_code.TAB_SERVER] = _entry(folder, port, token)
    _replace(path, data)


def remove_tab_entry(folder: Path, token: str) -> None:
    """Takes the tab's entry out when the tab closes, only while it still carries this tab's token; nothing else is touched."""
    path = _mcp_file(folder)
    try:
        data = _servers(path)
        entry = data.get("mcpServers", {}).get(claude_code.TAB_SERVER)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get(TAB_HEADER) != token:
            return
        del data["mcpServers"][claude_code.TAB_SERVER]
        _replace(path, data)
    except (OSError, ValueError):
        return


def status(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    out = {"claude": {"title": "Claude Code"} | {k: v for k, v in claude_code.info(fresh=fresh).items() if k != "formmcp"}}
    for kind, p in PROGRAMS.items():
        found = claude_code.located(kind, fresh)
        out[kind] = agent_lookup.answer(found, p["install"], claude_code.OTHERWISE) | {"signedIn": None, "install": p["install"], "title": p["title"]}
    _cache["value"], _cache["at"] = out, time.time()
    return out


def open_terminal(kind: str, port: int, cols: int = 100, rows: int = 30, project: str | None = None) -> dict:
    if kind not in TABS:
        raise ValueError(f"There is no agent program called {kind}.")
    p = PROGRAMS[kind]
    found = claude_code.usable(kind)
    if found.state != "runs":
        raise LookupError(claude_code.said(found))
    path = found.path
    own = tab_folder(kind) if kind in OWN_FOLDER else None
    folder = str(own) if own else claude_code.project_folder(project)
    argv = agent_lookup.start_argv([path])
    token = secrets.token_urlsafe(32)
    env = claude_code.terminal_env(port, path, {TOKEN_VAR: token, "FORMEXT_MCP_URL": terminal.engine_url(port) + "/mcp"})
    consent.open_tab(token, "")
    try:
        if own:
            write_tab_entry(own, port, token)
        session = terminal.open_session(folder, cols, rows, p["title"], argv, env, kind)
    except BaseException:
        consent.close_tab(token)
        if own:
            remove_tab_entry(own, token)
        raise
    session.on_close.append(lambda: consent.close_tab(token))
    if own:
        session.on_close.append(lambda: remove_tab_entry(own, token))
    return session.describe()


def _forget_when_done(session: terminal.Session) -> None:
    def wait() -> None:
        while session.alive:
            time.sleep(1.0)
        agent_lookup.forget()
        _cache["value"] = None
        claude_code._cache["value"] = None
    threading.Thread(target=wait, name=f"install-{session.id}", daemon=True).start()


def install_tab(kind: str, cols: int = 100, rows: int = 30) -> dict:
    """A terminal tab, "Install [Program]", running the maker's install command for this computer (PowerShell on Windows, the login
    shell elsewhere) in the home folder, with the command written at its top. A second press while it runs gives the same tab. When
    it ends the finder forgets what it found, so the dock's next status sees the new program."""
    if kind not in TITLES:
        raise KeyError(f"There is no agent program called {kind}.")
    argv = agent_lookup.install_argv(kind)
    if not argv:
        raise LookupError(f"form.ext has no install command for {TITLES[kind]} on this computer.")
    title = f"Install {TITLES[kind]}"
    running = next((s for s in terminal.SESSIONS.values() if s.kind == "shell" and s.alive and s.title == title), None)
    if running is not None:
        return running.describe()
    session = terminal.open_session(str(Path.home()), cols, rows, title, argv, terminal.base_env(), "shell")
    session.keep(f"\x1b[2m{agent_lookup.install(kind)}\x1b[0m\r\n")
    _forget_when_done(session)
    return session.describe() | {"install": agent_lookup.install(kind)}
