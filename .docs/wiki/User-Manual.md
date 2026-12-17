# form.ext User Manual

form.ext is the studio where you make extensions for the Form apps. You pick an app, start from a working project, edit it with the manifest kept in sync, try it in a simulated copy of the app, check it against the Form Extension Contract, run it in the real app, build and sign the `.formpkg`, and publish it.

These pages follow the full manual in the repository, `docs/MANUAL.md` (also under Help, Docs: form.ext Manual in the app), and are checked against the app's code for v0.15.1. Where the two differ, these pages say what the app does today.

## The window at a glance

| Part | What it is |
|---|---|
| Title row | On macOS the open project and the app name; on Linux and Windows also the menus (form.ext, File, Edit, View, Project, Package, Publish, Help) and the window buttons. At the right: Commands, the theme toggle and Preferences |
| Start page | Home, New, Registry and Docs, with a sidebar (Home, Recent, Registry, Docs, Preferences, Help) that folds to an icon rail |
| Studio | The full-window editor for one project: Files and Library on the left, the code editor in the middle, the Manifest, Permissions and Check inspector on the right, and Problems, Host calls, Output and Terminal below |
| Sheets | Run in App, Package and Publish open over the Studio |
| Status bar | The engine's state, the open project, the version |

Mod is Cmd on macOS and Ctrl elsewhere.

## Pages of this manual

| Page | Covers |
|---|---|
| [[Manual-Home-and-New]] | Home, opening projects and folders, importing a package, making a new extension |
| [[Manual-Studio]] | The file tree, the code editor, the manifest form, saving, the bottom panel |
| [[Manual-Preview-and-Check]] | Trying the extension in a simulated app, and Check |
| [[Manual-Library]] | Importing, inspecting and comparing packages, and the Registry shelf |
| [[Manual-Run-Package-Publish]] | Run in App, Package and Sign, Publish and Submit to Registry |
| [[Manual-Agents-and-Assistant]] | The Terminal, Claude Code, Chat and other agents, outside agents, providers and the Assistant |
| [[Manual-Menus-and-Preferences]] | Every menu item, every shortcut and every Preferences section |
| [[Manual-Android]] | form.ext on Android tablets and phones |

## Your first extension, step by step

1. **New Extension** (Mod+N). Choose **FormCut**, the **Panel** starter, name it Beat Board, **Create Extension**.
2. The Studio opens the project's app.js. Change a label and save (Mod+S).
3. **Preview** (Split) shows the panel running in a simulated FormCut. Press its buttons and watch the log.
4. **Check** (F7) lists anything a host or its sandbox would refuse, by file and line.
5. **Run in App** (F5) lists the extension for FormCut. Open FormCut: it is in the Extensions menu, marked Development.
6. **Package** builds `beat-board-0.1.0.formpkg`; **Sign** it with your publisher key; **Publish** prepares it for formai.tools and FormPortal.

## Files form.ext uses

| File | What it is |
|---|---|
| A project folder | Its package folder (exactly what goes into the `.formpkg`) and your own notes beside it |
| `manifest.json` | The extension's description, permissions, panels and commands |
| `.formpkg` | The built, deterministic package |
| `settings.json` | Your Preferences, in form.ext's data folder |

The data folder is `FORMEXT_HOME` when set, otherwise `ai.nodemode.formext` in the system's app-data folder. Preferences, General, Settings storage shows it.
