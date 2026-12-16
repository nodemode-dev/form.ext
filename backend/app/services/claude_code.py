"""Claude Code in the Studio, as the Form family runs it: the person's own `claude` binary, started in the open extension
project's folder with the formext MCP server (and formMCP, when it is installed) and the form.ext skills, either as a
terminal tab (a PTY) or in stream-JSON mode for the Chat tab, its messages streamed to the window over a WebSocket.
Sign-in stays Claude Code's own: nothing here reads or stores a credential."""

import asyncio
import json
import logging
import os
import secrets
import subprocess
import sys
import threading
import time
from pathlib import Path

from app.cli import allowed_tools
from app.services import agent_lookup, agents, consent, paths, sources, terminal
from app.services.workspace import WorkspaceError, workspace

log = logging.getLogger("formext.claude_code")
KEEP_ENV = agent_lookup.KEEP_ENV
OVERRIDES = {"claude": ("FORMEXT_CLAUDE_BIN",), "codex": ("FORMEXT_CODEX_BIN",), "cursor": ("FORMEXT_CURSOR_BIN",), "antigravity": ("FORMEXT_ANTIGRAVITY_BIN",), "grok": ("FORMEXT_GROK_BIN",),
             "opencode": ("FORMEXT_OPENCODE_BIN",), "ollama": ("FORMEXT_OLLAMA_BIN",)}
agent_lookup.register("opencode", "OpenCode", ("opencode",), setting="opencodeBin", install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), setting="ollamaBin", install="curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="irm https://ollama.com/install.ps1 | iex", windows=("local:Programs/Ollama",), mac_files=("Ollama.app/Contents/Resources/ollama",))
agent_lookup.PROGRAMS["grok"]["title"] = "Grok Build"
SHELL_WAIT = 10.0
CHECK_WAIT = 15.0
OTHERWISE = ""
MODES = {"ask": "manual", "auto-edits": "acceptEdits", "plan": "plan"}
INSTALL = "irm https://claude.ai/install.ps1 | iex" if sys.platform == "win32" else "curl -fsSL https://claude.ai/install.sh | bash"
MISSING = f"Claude Code is not installed. Install it with: {INSTALL}"
PERMISSION_WAIT = 600
TAB_SERVER = "formext_tab"
LOG_KEEP = 3000
BESIDE = (".formext", "tab")
PASTE = ("\x1b[200~", "\x1b[201~")
FILES: dict[str, list[Path]] = {}
_cache: dict = {"at": 0.0, "value": None}


def note(folder: str, project: str | None) -> str:
    where = f"the extension project {project}" if project else "no extension project yet"
    host = sources.project_source(project)
    source = (
        f"The source code of the host app ({host[0]}) is on this computer at {host[1]}, read-only and added to your directories: read it for the app's real commands, document fields and events. "
        if host else "Call the formext source tool with the host app's id to bring that app's source code onto this computer, then read it for the app's real commands, document fields and events. "
    )
    return (
        "You are Claude Code inside form.ext, the Form family's extension studio, in its Terminal panel under the editor. "
        f"Your working directory is {folder} ({where}). "
        f"Make, check, preview, package and run Form extensions with the {TAB_SERVER} MCP server's tools (form.ext's own tools, connected for this tab): start with status, then docs for the contract and for the host app, "
        "and use the formext-harness and formext-hosts skills. " + source + "To understand a host app and to drive it, load that app's own skill (see formext-hosts) and, when the formmcp server is available, "
        "its app_tools and call_app. Ask the person before run_in_app, publish and delete."
    )


def project_folder(project: str | None) -> str:
    if project:
        try:
            return str(workspace.dir(project))
        except WorkspaceError:
            pass
    return str(terminal.workroot())


def own_front() -> list:
    return [paths.repo_root()] if terminal.source_checkout() else []


def own_extra() -> dict:
    return {"CLAUDE_PROJECT_DIR": str(paths.repo_root())} if terminal.source_checkout() else {}


def child_env(path: str | None = None) -> dict:
    return agent_lookup.child_env(path, front=own_front(), extra=own_extra(), shell_timeout=SHELL_WAIT)


def setting(kind: str) -> str | None:
    return None


def located(kind: str, fresh: bool = False) -> agent_lookup.Found:
    """One of the agent programs, found by the family's finder and asked for its version in the child environment."""
    found = agent_lookup.find(kind, setting=setting(kind), override_vars=OVERRIDES.get(kind, ()), shell_timeout=SHELL_WAIT, fresh=fresh)
    return agent_lookup.check(found, child_env(found.path), CHECK_WAIT, fresh)


def usable(kind: str) -> agent_lookup.Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def said(found: agent_lookup.Found) -> str:
    return agent_lookup.sentence(found, agent_lookup.install(found.program), OTHERWISE)


def cli() -> str | None:
    return located("claude").path


def _signed_in(path: str) -> bool | None:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return True
    try:
        out = agent_lookup.run([path, "auth", "status"], child_env(path), CHECK_WAIT)
    except (OSError, subprocess.SubprocessError):
        return None
    try:
        data = json.loads(out.stdout)
    except ValueError:
        return None
    return bool(data.get("loggedIn")) if isinstance(data, dict) and "loggedIn" in data else None


def info(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    found = located("claude", fresh)
    signed = _signed_in(found.path) if found.state == "runs" else None
    _cache["value"], _cache["at"] = agent_lookup.answer(found, INSTALL, OTHERWISE) | {"signedIn": signed, "install": INSTALL, "formmcp": agents.formmcp_command() is not None}, time.time()
    return _cache["value"]


def tab_config(port: int) -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    servers = agents.mcp_servers(terminal.engine_url(port))
    servers = {(TAB_SERVER if name == "formext" else name): entry for name, entry in servers.items()}
    servers[TAB_SERVER]["env"]["FORMEXT_INAPP_TOKEN"] = token
    folder = paths.home() / "AgentTokens"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / f"mcp-{secrets.token_hex(8)}.json"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps({"mcpServers": servers}))
    consent.open_tab(token, str(path))
    return token, str(path)


def _private_file(path: Path, text: str) -> Path:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def note_file(token: str, text: str) -> str:
    folder = paths.home() / "AgentTokens"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = _private_file(folder / f"note-{secrets.token_hex(8)}.txt", text)
    FILES.setdefault(token, []).append(path)
    return str(path)


def spaced(word: str) -> bool:
    return any(c in word for c in " \t")


def beside(folder: str, token: str, *files: str) -> list[str]:
    home = Path(folder).joinpath(*BESIDE)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    out = []
    for file in files:
        copy = _private_file(home / f"{secrets.token_hex(8)}{Path(file).suffix}", Path(file).read_text(encoding="utf-8"))
        FILES.setdefault(token, []).append(copy)
        out.append(os.path.join(*BESIDE, copy.name))
    return out


def windows_words(path: str, mcp_file: str, token: str, folder: str, text: str) -> tuple[str, str, str]:
    note_path = note_file(token, text)
    path, mcp_file, note_path = agent_lookup.short_name(path), agent_lookup.short_name(mcp_file), agent_lookup.short_name(note_path)
    if spaced(mcp_file) or spaced(note_path):
        mcp_file, note_path = beside(folder, token, mcp_file, note_path)
    return path, mcp_file, note_path


def release(token: str | None) -> None:
    consent.close_tab(token)
    for gone in FILES.pop(token, []) if token else []:
        try:
            gone.unlink()
            if gone.parent.name == BESIDE[-1] and gone.parent.parent.name == BESIDE[0]:
                gone.parent.rmdir()
        except OSError:
            pass


def type_when_ready(session: terminal.Session, text: str, limit: float = 45.0) -> None:
    def wait() -> None:
        started, seen, still = time.time(), "", 0.0
        while session.alive and time.time() - started < limit:
            time.sleep(0.3)
            now = session.scrollback()[-2000:]
            still = still + 0.3 if now and now == seen else 0.0
            seen = now
            if still >= 1.5:
                terminal.write(session.id, PASTE[0] + text + PASTE[1] + "\r")
                return
    threading.Thread(target=wait, name=f"first-message-{session.id}", daemon=True).start()


def extra_dirs(project: str | None = None) -> list[str]:
    root = paths.repo_root()
    out = ["--add-dir", str(root)] if terminal.source_checkout() else []
    host = sources.project_source(project)
    if host:
        out += ["--add-dir", str(host[1])]
    return out


class Agent:
    def __init__(self) -> None:
        self.proc: subprocess.Popen | None = None
        self.gen = 0
        self.mode = "ask"
        self.session: str | None = None
        self.project: str | None = None
        self.state = "idle"
        self.log: list[dict] = []
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.waiting: dict[str, dict] = {}
        self.names: dict[str, str] = {}
        self.streamed: set[str] = set()
        self.message_id = ""
        self.stderr_tail: list[str] = []
        self.token: str | None = None

    def describe(self) -> dict:
        return {"running": self.proc is not None and self.proc.poll() is None, "state": self.state, "mode": self.mode, "session": self.session, "project": self.project}


AGENT = Agent()


def _deliver(msg: dict) -> None:
    for q in list(AGENT.subscribers):
        if q.qsize() < 4000:
            q.put_nowait(msg)


def publish(msg: dict, keep: bool = True) -> None:
    if keep:
        with AGENT.lock:
            AGENT.log.append(msg)
            del AGENT.log[:-LOG_KEEP]
    terminal.call_in_loop(_deliver, msg)


def set_state(state: str) -> None:
    AGENT.state = state
    publish({"type": "state", **AGENT.describe()}, keep=False)


def backlog() -> list[dict]:
    with AGENT.lock:
        return list(AGENT.log)


def _write(obj: dict) -> bool:
    proc = AGENT.proc
    if proc is None or proc.poll() is not None or proc.stdin is None or proc.stdin.closed:
        return False
    try:
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()
        return True
    except (BrokenPipeError, ValueError, OSError):
        return False


def _respond(request_id: str, body: dict) -> None:
    _write({"type": "control_response", "response": {"subtype": "success", "request_id": request_id, "response": body}})


def summary(name: str, inp: dict) -> str:
    if name == "Bash":
        return str(inp.get("command") or "")[:400]
    path = inp.get("file_path") or inp.get("notebook_path") or inp.get("path")
    if path:
        return str(path)[:400]
    if not inp:
        return ""
    return json.dumps(inp, ensure_ascii=False)[:240]


def _decide(request_id: str, req: dict, gen: int) -> None:
    name, inp = str(req.get("tool_name") or ""), req.get("input") or {}
    if AGENT.mode == "plan" or name == "ExitPlanMode":
        return _respond(request_id, {"behavior": "deny", "message": "Plan mode is on in form.ext: describe the plan and the person will switch modes to carry it out."})
    if name == "AskUserQuestion":
        return _respond(request_id, {"behavior": "deny", "message": "Questions cannot be shown here: ask in your reply instead."})
    gate = {"event": threading.Event(), "allow": False}
    AGENT.waiting[request_id] = gate
    publish({"type": "permission", "id": request_id, "tool": name, "summary": summary(name, inp)})
    gate["event"].wait(PERMISSION_WAIT)
    AGENT.waiting.pop(request_id, None)
    publish({"type": "permission_done", "id": request_id, "allowed": bool(gate["allow"])})
    if AGENT.gen != gen:
        return
    if gate["allow"]:
        _respond(request_id, {"behavior": "allow", "updatedInput": inp})
    else:
        _respond(request_id, {"behavior": "deny", "message": f"The person declined this {name} call. Do not retry it the same way; say what you would have done instead."})


def answer(request_id: str, allow: bool) -> bool:
    gate = AGENT.waiting.get(request_id)
    if gate is None:
        return False
    gate["allow"] = allow
    gate["event"].set()
    return True


def _text_of(c) -> str:
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(str(x.get("text") or "") for x in c if isinstance(x, dict) and x.get("type") == "text")
    return ""


def _on_stream(e: dict) -> None:
    t = e.get("type")
    if t == "message_start":
        AGENT.message_id = str((e.get("message") or {}).get("id") or time.time())
    elif t == "content_block_start":
        block = e.get("content_block") or {}
        kind = block.get("type")
        if kind in ("text", "thinking"):
            AGENT.streamed.add(AGENT.message_id)
            publish({"type": "block", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "kind": kind})
    elif t == "content_block_delta":
        d = e.get("delta") or {}
        piece = d.get("text") if d.get("type") == "text_delta" else d.get("thinking") if d.get("type") == "thinking_delta" else None
        if piece:
            publish({"type": "delta", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "text": piece})


def _on_assistant(message: dict) -> None:
    mid = str(message.get("id") or "")
    for i, b in enumerate(message.get("content") or []):
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use":
            name, inp, tid = str(b.get("name") or ""), b.get("input") or {}, str(b.get("id") or "")
            AGENT.names[tid] = name
            publish({"type": "tool", "id": tid, "name": name, "summary": summary(name, inp)})
        elif b.get("type") in ("text", "thinking") and mid not in AGENT.streamed:
            key = "text" if b["type"] == "text" else "thinking"
            publish({"type": "block", "id": f"{mid}:{i}", "kind": b["type"]})
            publish({"type": "delta", "id": f"{mid}:{i}", "text": str(b.get(key) or "")})


def _on_results(message: dict) -> None:
    content = message.get("content")
    if not isinstance(content, list):
        return
    for b in content:
        if not isinstance(b, dict) or b.get("type") != "tool_result":
            continue
        tid, text, bad = str(b.get("tool_use_id") or ""), _text_of(b.get("content"))[:20_000], bool(b.get("is_error"))
        publish({"type": "tool_result", "id": tid, "text": text[:2000], "error": bad})


def _read(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stdout:
        if AGENT.gen != gen:
            return
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t, parent = ev.get("type"), ev.get("parent_tool_use_id")
        if t == "stream_event" and not parent:
            _on_stream(ev.get("event") or {})
        elif t == "assistant":
            _on_assistant(ev.get("message") or {})
        elif t == "user" and not parent:
            _on_results(ev.get("message") or {})
        elif t == "system" and ev.get("subtype") == "init":
            AGENT.session = ev.get("session_id") or AGENT.session
            set_state("busy" if AGENT.state == "busy" else "ready")
        elif t == "control_request":
            req = ev.get("request") or {}
            if req.get("subtype") == "can_use_tool":
                threading.Thread(target=_decide, args=(ev.get("request_id"), req, gen), daemon=True).start()
            else:
                _respond(ev.get("request_id"), {})
        elif t == "result":
            AGENT.session = ev.get("session_id") or AGENT.session
            bad = bool(ev.get("is_error")) or ev.get("subtype") not in (None, "success")
            text = str(ev.get("result") or "")
            if bad and ("login" in text.lower() or "api key" in text.lower()):
                text += " Open a terminal, run claude and sign in with /login, then send again."
            publish({"type": "result", "ok": not bad, "text": text if bad else "", "costUsd": ev.get("total_cost_usd")})
            set_state("ready")
    if AGENT.gen != gen:
        return
    tail = " ".join(AGENT.stderr_tail[-3:]).strip()
    AGENT.proc = None
    publish({"type": "notice", "text": f"Claude Code stopped{': ' + tail if tail else '.'}"})
    set_state("exited")


def _drain(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stderr:
        if AGENT.gen != gen:
            return
        AGENT.stderr_tail.append(line.rstrip())
        del AGENT.stderr_tail[:-20]


def chat_argv(path: str, mcp_file: str, folder: str, project: str | None, mode: str, env: dict, note_path: str | None = None) -> list[str]:
    told = ["--append-system-prompt-file", note_path] if note_path else ["--append-system-prompt", note(folder, project)]
    args = [path, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
            "--permission-prompt-tool", "stdio", "--permission-mode", MODES[mode], *told, "--mcp-config", mcp_file, *extra_dirs(project)]
    if AGENT.session:
        args += ["--resume", AGENT.session]
    return agent_lookup.start_argv(args, env)


def chat_launch(path: str, mcp_file: str, folder: str, project: str | None, mode: str, token: str, env: dict) -> list[str]:
    try:
        return chat_argv(path, mcp_file, folder, project, mode, env)
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    path, mcp_file, note_path = windows_words(path, mcp_file, token, folder, note(folder, project))
    return chat_argv(path, mcp_file, folder, project, mode, env, note_path)


def start(mode: str = "ask", fresh: bool = False, port: int | None = None, project: str | None = None) -> dict:
    if mode not in MODES:
        raise ValueError("The mode is ask, auto-edits or plan.")
    found = info()
    if not found["installed"]:
        raise LookupError(found["said"])
    folder = project_folder(project)
    running = AGENT.proc is not None and AGENT.proc.poll() is None
    if running and AGENT.mode == mode and not fresh and AGENT.project == project:
        return AGENT.describe()
    if running or AGENT.proc is not None:
        stop(quiet=True)
    if fresh or AGENT.project != project:
        AGENT.session = None
        with AGENT.lock:
            AGENT.log.clear()
    AGENT.mode = mode
    AGENT.project = project
    AGENT.token, mcp_file = tab_config(port or 8640)
    env = child_env(found["path"])
    try:
        argv = chat_launch(found["path"], mcp_file, folder, project, mode, AGENT.token, env)
    except OSError as exc:
        release(AGENT.token)
        AGENT.token = None
        raise RuntimeError(f"Claude Code could not start: {exc}")
    AGENT.gen += 1
    gen = AGENT.gen
    AGENT.stderr_tail.clear()
    AGENT.streamed.clear()
    AGENT.names.clear()
    set_state("starting")
    try:
        proc = subprocess.Popen(argv, cwd=folder, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    except OSError as exc:
        release(AGENT.token)
        AGENT.token = None
        set_state("exited")
        raise RuntimeError(f"Claude Code could not start: {exc}")
    AGENT.proc = proc
    threading.Thread(target=_read, args=(proc, gen), name="claude-read", daemon=True).start()
    threading.Thread(target=_drain, args=(proc, gen), name="claude-err", daemon=True).start()
    _write({"type": "control_request", "request_id": "formext-init", "request": {"subtype": "initialize", "hooks": None}})
    set_state("ready")
    return AGENT.describe()


def send(text: str) -> None:
    if AGENT.proc is None or AGENT.proc.poll() is not None:
        raise LookupError("Claude Code is not running: start it first.")
    publish({"type": "user", "text": text})
    if not _write({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}, "parent_tool_use_id": None, "session_id": ""}):
        raise RuntimeError("Claude Code did not take the message.")
    set_state("busy")


def stop(quiet: bool = False) -> dict:
    proc = AGENT.proc
    AGENT.gen += 1
    AGENT.proc = None
    release(AGENT.token)
    AGENT.token = None
    for gate in list(AGENT.waiting.values()):
        gate["allow"] = False
        gate["event"].set()
    if proc is not None:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
        except OSError:
            pass
    if not quiet:
        publish({"type": "notice", "text": "Stopped."})
    set_state("stopped")
    return AGENT.describe()


_open_lock = threading.Lock()


def program() -> str | None:
    found = located("claude")
    return found.path if found.state == "runs" else None


def terminal_env(port: int, path: str | None = None, extra: dict | None = None) -> dict:
    return agent_lookup.child_env(path, base=terminal.base_env(port), front=own_front(), extra=own_extra() | (extra or {}), shell_timeout=SHELL_WAIT)


def terminal_argv(path: str, mcp_file: str, folder: str, project: str | None, prompt: str | None, resume: str | None, note_path: str | None = None) -> list[str]:
    told = ["--append-system-prompt-file", note_path] if note_path else ["--append-system-prompt", note(folder, project)]
    cmd = [path, "--mcp-config", mcp_file, "--allowedTools", *allowed_tools(TAB_SERVER), *told, *extra_dirs(project)]
    if resume:
        cmd += ["--resume", resume]
    if prompt:
        cmd.append(prompt)
    return agent_lookup.start_argv(cmd)


def launch(path: str, mcp_file: str, folder: str, project: str | None, prompt: str | None, resume: str | None, token: str) -> tuple[list[str], str | None]:
    """The tab's words, and a first prompt to type once the tab is ready when it cannot be passed. On Windows, when cmd.exe would
    refuse the words, the note goes in a private file, every path by its short name, the settings and note beside the folder when
    a path still has a space, and last the prompt is held back to be typed."""
    try:
        return terminal_argv(path, mcp_file, folder, project, prompt, resume), None
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    path, mcp_file, note_path = windows_words(path, mcp_file, token, folder, note(folder, project))
    try:
        return terminal_argv(path, mcp_file, folder, project, prompt, resume, note_path), None
    except agent_lookup.CommandLineRefused:
        if not prompt:
            raise
    return terminal_argv(path, mcp_file, folder, project, None, resume, note_path), prompt


def open_terminal(port: int, prompt: str | None = None, resume: str | None = None, cols: int = 100, rows: int = 30,
                  fresh: bool = False, project: str | None = None) -> dict:
    """The person's own Claude Code in a terminal tab, in the open project's folder and connected to the formext tools. A live tab for the
    same project is reused (a prompt is typed into it) unless fresh or resume asks for another; LookupError when the program is not installed."""
    with _open_lock:
        folder = project_folder(project)
        running = next((s for s in terminal.SESSIONS.values() if s.kind == "claude" and s.alive and s.cwd == folder), None)
        if running is not None and not fresh and not resume:
            if prompt:
                terminal.write(running.id, PASTE[0] + prompt.replace("\r\n", "\n").replace("\r", "\n") + PASTE[1] + "\r")
            return running.describe()
        found = usable("claude")
        if found.state != "runs":
            raise LookupError(said(found))
        path = found.path
        title = "Claude Code (from Chat)" if resume else "Claude Code"
        token, mcp_file = tab_config(port)
        try:
            cmd, later = launch(path, mcp_file, folder, project, prompt, resume, token)
            session = terminal.open_session(folder, cols, rows, title, cmd, terminal_env(port, path), "claude")
        except BaseException:
            release(token)
            raise
        session.on_close.append(lambda: release(token))
        if later:
            type_when_ready(session, later)
        return session.describe()
