# Getting Started

## Download the app

formcompiler builds and releases form.ext for macOS, Windows and Linux; this repository holds the source. Take the desktop app from the release on the nodemode-dev/form.ext releases page or from formai.tools. For Android, take `form.ext-<version>-android-arm64.apk` from the release when it carries one: it needs Android 14 or later on an arm64 device, and it is in testing (see [[Android]] and [[Manual-Android]]).

To look before installing, open `demo/index.html` in a browser: the browser demo runs the window with sample projects and no engine.

## Requirements

Node 20.19+ and Python 3.12. The desktop app also needs Rust and the Tauri 2 toolchain. `./formext doctor` checks the toolchain, the installs and the ports.

## Install and run

```bash
./formext_oc_install        # the engine venv (backend/venv) and the interface packages
./formext           # the engine on 127.0.0.1:8640 and the interface on http://localhost:5640
```

`./build_app` makes the desktop app start to finish (log in `build_app.log`). Windows: `formext_oc_install.bat`, `formext.bat`, `build_app.bat`. `./formext claude` starts Claude Code here, and `./formext agents install` connects Claude Code, Codex, Cursor, Antigravity and OpenCode for your account (Grok Build reads the repository's `.mcp.json`).

| System | Install | Run | Desktop build |
|---|---|---|---|
| macOS | `./formext_oc_install` | `./formext` | `./build_app` |
| Linux | `./formext_oc_install` | `./formext` | `./build_app` (needs the WebKitGTK 4.1 development packages) |
| Windows | `formext_oc_install.bat` | `formext.bat` | `build_app.bat` |
| Android APK | | | `setup/build_android [VERSION]` on Linux or macOS; see [[Android]] |

Tests: `./formext test unit` (interface) and `./formext test engine` (engine), as CI runs them; see [[Development-Workflow]].

`./formext backend` and `./formext frontend` start one half each. One process serving the built interface: `./formext build`, then `./formext serve` (http://127.0.0.1:8640).

## The first extension

1. **New**: choose an app (FormCut), a starter (Panel), a name (Beat Board), Create. The project opens in the Studio at its app.js (package/ui/app.js inside the project).
2. **Preview**: the panel runs in a simulated FormCut, with a real-looking timeline, the consent dialog and a log of every message.
3. **Check** (F7): what the contract, the sandbox or a host would refuse, at its file and line. Clicking a problem opens Edit there.
4. **Run in App** (F5): FormCut lists the extension under Extensions as a Development extension and reloads it on every save.
5. **Package**: the deterministic `beat-board-0.1.0.formpkg`, its SHA-256, a reproducibility check, and a signature with your publisher key.
6. **Publish**: the index entry and submission folder for formai.tools, and Send to FormPortal.

Mod+K lists every command. Mod is Cmd on macOS and Ctrl elsewhere.

## Where things are kept

Projects, builds, publisher keys, submissions and settings live in form.ext's data folder: `FORMEXT_HOME` when set, otherwise `ai.nodemode.formext` in the OS app-data folder. A folder opened with Open Folder stays where it is and is edited in place.
