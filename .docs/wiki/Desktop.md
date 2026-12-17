# Desktop

```bash
./formext desktop dev       # the app over the running engine and interface
./formext freeze            # the engine as the sidecar src-tauri/binaries/formext-engine-<target triple>
./formext desktop build     # interface build, freeze, then tauri build
./build_app                 # the same start to finish: tools check, installs, freeze, tauri build, bundle; log in build_app.log
```

On Windows run `build_app.bat`. The packaged app carries no repository skills: run `agents install` to give Claude Code, Codex and Cursor the skills and servers, and Antigravity and OpenCode the servers.

The shell is Tauri 2 with the family splash: a 16 px rounded `#0a0a0a` card with the family gradient bar, shown for at least 2.6 s and until the interface reports its first paint. It starts the frozen engine on a free loopback port (`FORMEXT_PORT=0`), reads the port, and loads the interface from it. The engine exits with the app.

`setup/freeze_backend` makes one PyInstaller file with the built interface, `contract/`, `templates/` and `docs/` packed inside, then runs its self-check (`--selfcheck` imports every router and the kit). The frozen engine also answers `cli ...` and `mcp ...`, so the installed app carries the command line and the MCP server.

Linux builds need the WebKitGTK 4.1 development packages.

## Menus and the titlebar

On macOS the menus (form.ext, File, Edit, View, Project, Package, Publish, Help) are only in the system menu bar, built by `frontend/src/shell/native-menu.ts` from `frontend/src/shell/menus.ts`. On Linux and Windows form.ext draws one titlebar (`frontend/src/shell/titlebar.ts`, `src-tauri/src/titlebar.rs`) with the icon, the menus, the title and minimise, maximise and close; drag empty space to move the window, double-click to maximise. On Linux, Preferences, Interface, Window, Use the desktop's titlebar gives the window back to the desktop with the menus in a row under it.

## Shell modules

| Path | What it does |
|---|---|
| `src-tauri/src/main.rs` | The app: splash, engine start, window, commands |
| `src-tauri/src/engine_start.rs`, `src-tauri/src/packaged.rs` | Starting the frozen engine and finding it in the bundle |
| `src-tauri/src/reveal.rs`, `src-tauri/src/traffic_lights.rs` | The reveal after first paint and the macOS window buttons |
| `src-tauri/src/ui_scale.rs` | The interface size, applied before the first paint |
| `src-tauri/src/desktop_entry.rs` | The Linux AppImage's applications menu entry |
| `src-tauri/src/system_wayland.rs` | The AppImage on Wayland uses the system's libraries (`FORMEXT_BUNDLED_WAYLAND=1` keeps its own) |
| `src-tauri/src/win_job.rs` | On Windows, the engine ends with the app |

The Windows installer stops a running engine before it replaces or removes files.

Related: [[Architecture]] · [[Releasing]] · [[Troubleshooting]]
