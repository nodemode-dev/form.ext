"""The agent programs the Studio can run in a terminal tab: Claude Code (services/claude_code.py), Codex, Cursor's agent,
Antigravity (agy), Grok Build (grok), OpenCode (opencode) and Ollama (ollama), each found by the family's finder
(services/agent_lookup.py). One status answer for all of them, and the launch of every one but Claude Code. Such a tab gets its own
tab token in the child's environment (FORMEXT_INAPP_TOKEN, with FORMEXT_URL and FORMEXT_MCP_URL beside it), never on a command line,
and the token stops counting when the tab closes. Antigravity, Grok Build and OpenCode read their MCP servers from a file, so their
tabs run in form.ext's own folder inside the data folder and get the entry formext_tab there, taken out again when the tab closes.
An Ollama tab runs the model chosen for Ollama in Preferences, Providers (or the first one Ollama has) and gets no tools; when the
program is not installed but a server answers at that address, the status says so. A plain Terminal tab gets none."""

import json
import os
import secrets
import subprocess
import threading
import time
from pathlib import Path

from app.services import agent_lookup, claude_code, consent, paths, providers, settings, terminal
from app.services.outside_env import outside_env

TOKEN_VAR = "FORMEXT_INAPP_TOKEN"
PROGRAMS = {
    "codex": {"bin": "codex", "title": "Codex", "install": agent_lookup.install("codex")},
    "cursor": {"bin": "cursor-agent", "title": "Cursor", "install": agent_lookup.install("cursor")},
    "antigravity": {"bin": "agy", "title": "Antigravity", "install": agent_lookup.install("antigravity")},
    "grok": {"bin": "grok", "title": "Grok Build", "install": agent_lookup.install("grok")},
    "opencode": {"bin": "opencode", "title": "OpenCode", "install": agent_lookup.install("opencode")},
    "ollama": {"bin": "ollama", "title": "Ollama", "install": agent_lookup.install("ollama")},
}
TABS = ("codex", "cursor", "antigravity", "grok", "opencode", "ollama")
OWN_FOLDER = ("antigravity", "grok", "opencode")
OPENCODE_SCHEMA = "https://opencode.ai/config.json"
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
    if folder.name == "opencode":
        return folder / "opencode.json"
    return folder / ".mcp.json" if folder.name == "grok" else folder / ".agents" / "mcp_config.json"


def _entry(folder: Path, port: int, token: str) -> dict:
    url = terminal.engine_url(port) + "/mcp"
    if folder.name == "opencode":
        return {"type": "remote", "url": url, "oauth": False, "headers": {TAB_HEADER: token}}
    if folder.name == "grok":
        return {"type": "http", "url": url, "headers": {TAB_HEADER: token}}
    return {"serverUrl": url, "headers": {TAB_HEADER: token}}


def _table(data: dict, folder: Path) -> dict:
    if folder.name == "opencode":
        data.setdefault("$schema", OPENCODE_SCHEMA)
        return data.setdefault("mcp", {}).setdefault("servers", {})
    return data.setdefault("mcpServers", {})


def _servers(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    opencode = path.name == "opencode.json"
    outer = (data.get("mcp", {}) if opencode else data) if isinstance(data, dict) else None
    held = outer.get("servers" if opencode else "mcpServers", {}) if isinstance(outer, dict) else None
    if not isinstance(held, dict):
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
    _table(data, folder)[claude_code.TAB_SERVER] = _entry(folder, port, token)
    _replace(path, data)


def remove_tab_entry(folder: Path, token: str) -> None:
    """Takes the tab's entry out when the tab closes, only while it still carries this tab's token; nothing else is touched."""
    path = _mcp_file(folder)
    try:
        data = _servers(path)
        table = _table(data, folder)
        entry = table.get(claude_code.TAB_SERVER)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get(TAB_HEADER) != token:
            return
        del table[claude_code.TAB_SERVER]
        _replace(path, data)
    except (OSError, ValueError):
        return


def status(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    out = {"claude": {"title": "Claude Code"} | {k: v for k, v in claude_code.info(fresh=fresh).items() if k != "formmcp"}}
    for kind, p in PROGRAMS.items():
        found = claude_code.located(kind, fresh)
        out[kind] = agent_lookup.answer(found, p["install"], claude_code.OTHERWISE) | {"signedIn": None, "install": p["install"], "title": p["title"], "label": p["title"]}
    server = _ollama()
    if not out["ollama"].get("installed") and server.get("base_url") and providers.answers(server):
        out["ollama"]["server"] = server["base_url"]
        out["ollama"]["note"] = f"An Ollama server answers at {server['base_url']}; choose Ollama in Preferences, Providers to use its models in the Assistant panel."
    _cache["value"], _cache["at"] = out, time.time()
    return out


def _ollama() -> dict:
    return providers.find(providers.normalised(settings.get().get("providers")), "ollama") or {}


def _ollama_argv(path: str) -> tuple[list[str], str]:
    model = str(_ollama().get("model") or "")
    if not model:
        try:
            listed = subprocess.run([path, "list"], capture_output=True, text=True, timeout=15, stdin=subprocess.DEVNULL, env=outside_env())
            rows = [line.split()[0] for line in (listed.stdout or "").splitlines()[1:] if line.strip()]
            model = rows[0] if rows else ""
        except (OSError, subprocess.SubprocessError):
            model = ""
    if model:
        return [path, "run", model], ""
    return [path, "list"], "Ollama has no model on this computer yet: run ollama pull and a model name in a terminal, then open Ollama again.\r\n"


def open_terminal(kind: str, port: int, cols: int = 100, rows: int = 30, project: str | None = None) -> dict:
    if kind not in TABS:
        raise ValueError(f"There is no agent program called {kind}.")
    p = PROGRAMS[kind]
    found = claude_code.usable(kind)
    if found.state != "runs":
        raise LookupError(claude_code.said(found))
    path = found.path
    if kind == "ollama":
        argv, said = _ollama_argv(path)
        session = terminal.open_session(str(Path.home()), cols, rows, p["title"], agent_lookup.start_argv(argv), claude_code.terminal_env(port, path), kind)
        if said:
            session.keep(said)
        return session.describe()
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
