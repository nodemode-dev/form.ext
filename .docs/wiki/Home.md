# form.ext

The extension studio of the Form family. form.ext makes extensions for every Form app that loads them (FormVis, FormCut, FormWav, FormPDF, FormDeck, FormLit, Form.md, FormEncoder, FormVFX, FormMCP, FormTray and FormSkills): it writes a working project from a starter, edits it with the manifest kept in sync, runs it in a simulated copy of the app, checks it against the Form Extension Contract, loads it live in the real app, builds and signs the deterministic `.formpkg`, and prepares it for FormPortal and formai.tools.

Every step is also a command line command and an MCP tool, so Claude Code and other agents make extensions the same way people do.

**Current version:** v0.16.1 · **Stack:** Python 3.12 and FastAPI (engine), vanilla TypeScript and Vite with CodeMirror 6 (interface), Rust and Tauri 2 (desktop shell), Kotlin and Chaquopy (Android shell) · **Platforms:** macOS, Windows, Linux, Android (in testing), web (from source, and a browser demo in `demo/`)

## Status at a glance

| Area | State |
|---|---|
| New, Studio (edit with the manifest in sync), Preview, Check, Library | Stable, in daily use on desktop |
| Package, Reproduce, Sign, Publish, Send to FormPortal | Stable |
| Run in App through the dev.json in FormPortal's folder | Stable on desktop |
| Submit to Registry and the one-step pull request | Working; needs `git` and a signed-in `gh` |
| MCP server (33 tools), command line, outside-agent setting | Stable; CI runs the engine and interface tests |
| Providers and the Assistant (v0.15.0) | **In testing**: no live provider calls in the release checks |
| Own titlebar on Linux and Windows (v0.15.0) | **In testing**: not run on Windows or macOS for the release |
| Android app (v0.15.0, v0.15.1) | **In testing**: no APK run on a device for the release. Run and Send reach nothing until the host apps read form.ext's served extensions; see [[Android]] |
| Browser demo (`demo/`) | Still says 0.14.0 (not rebuilt for v0.15.0 or v0.15.1) |

## Where to go

- Using the app: [[User-Manual]], then [[Manual-Home-and-New]] · [[Manual-Studio]] · [[Manual-Preview-and-Check]] · [[Manual-Library]] · [[Manual-Run-Package-Publish]] · [[Manual-Agents-and-Assistant]] · [[Manual-Menus-and-Preferences]] · [[Manual-Android]]. The full manual is `docs/MANUAL.md`, also under Docs in the app.
- Workflow guides for extension authors: [[Making-Extensions]] · [[Shipping]] · [[Contract]] · [[SDK]] · [[Form-Family]]
- New machine or new contributor: [[Getting-Started]]
- How the parts fit together: [[Architecture]]
- Subsystems: [[Desktop]] · [[Android]] · [[Agents-and-MCP]]
- Conventions, CI and branches: [[Development-Workflow]] (and `.docs/BRANCHING.md`)
- Shipping a version: [[Releasing]]
- Something broke: [[Troubleshooting]]

## Editing this wiki

The source of truth is `.docs/wiki/` in this repository. Change pages there on a `docs/*` branch and merge the pull request. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes `.docs/wiki` to the GitHub wiki on every push to `main` that touches it, so direct edits in the GitHub wiki UI are overwritten by the next publish. The GitHub wiki must have one page created by hand once before the first publish; until then the workflow stops and says so.

Formatting rule for every page: no emoji, and no em dash (use an interpunct `·`, a comma, a colon or parentheses).
