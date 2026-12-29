# Changelog

## v0.16.3 · 2026-12-29

A small release for Android. On macOS, Windows and Linux nothing changes.

- **Changed:** on Android the engine answers only form.ext's own window. An outside agent has to be allowed to read as well as to change something.

## v0.16.2 · 2026-12-25

A fix release about not losing work: unsaved files, the files you prepare for the registry, and projects that share an id.

### Your files

- **Fixed:** closing the window or quitting with unsaved files asks whether to save them all, discard them or stay, in every open project. Before, the changes were gone.
- **Fixed:** Save All leaves a file alone that another program changed and opens it so you can choose; saving a single such file asks first. A change that a formatter or an agent makes right after you save now shows in the editor.
- **Fixed:** a file with Windows line endings keeps them, and a script in a folder opened in place stays executable.
- **Fixed:** Package, Install with FormPortal, Prepare Submission, Submit to Registry and Open pull request ask about unsaved changes. Before, they used the last saved files without saying so.
- **Fixed:** a folder with `node_modules` can be copied in.

### Publish and the registry

- **Fixed:** the LICENSE, the texts and the screenshot you finish for the registry are kept. Missing texts are written into your project (form.ext asks first for a folder opened in place). Before, the next submit deleted what you had written.
- **Changed:** a submission holds the package, its source and its texts. Everything else stays on your computer and is listed under Left out; Choose Files, or `submit --include`, adds from that list. Names that start with a dot and key files never go, and the pull request dialog shows every file that becomes public.
- **Fixed:** when the registry would leave out a file of the extension, form.ext says which one and sends nothing. Before, the pull request could arrive without the extension's page.
- **Fixed:** an id or version that is not in the contract's form is refused before anything is written.
- **Fixed:** two projects with the same id keep a submission each, and Publish says when the project changed after you prepared it. The builds of a deleted project go to the trash folder with it, so a new project of that name starts empty.
- **Changed:** package addresses and the texts name formai.tools, the family's site, instead of formai.studio, which stays its mirror.

### Check

- **Fixed:** working code is no longer called broken because of a name: `cache.fetch(...)`, a property named `localStorage`, a file name with a space, a word in a title. Browser storage inside a `try` with a `catch` is a warning.
- **Fixed:** calls made with variables or under another name for the SDK, calls to FormCite, re-exports of a missing file and repeated panel or command ids are seen. For a permission it finds no call for, Check now says to look at the code first.
- **New:** Prepare Submission and Install with FormPortal can go on past code errors after asking, as Package does (`publish --anyway`). Contract errors always stop.

### Run in App, Preview and the contract

- **Fixed:** a project is listed once in an app's `dev.json`, also after its id or app changed, deleting it takes it out, and every entry has a button to take it out. One malformed entry no longer stops the page or the app's other development extensions.
- **New:** FormTray extensions can ask for the `apps` permission. The contract kit in `contract/` has it, for FormTray only, and Preview's FormTray checks it as FormTray does.
- **Fixed:** extensions for FormTxt, FormCel and FormCite can be imported. No released version of these apps loads extensions yet, and Check and Run in App say so. They also say when an app does not take FormCite calls yet, and the Hello example loads in the apps again.
- **Fixed:** Allow now in Preview works for extensions that use FormCite.
- **Improved:** Preview keeps an extension to its own package, its own frame and public internet addresses, and the desktop window's key goes to the window's own page only.
- **Fixed:** the packaged Linux app starts git, gh and the Form apps with the system's own libraries. On a Mac, Send to FormPortal reaches a FormPortal that is already open.

- Checked here, on Linux: the type check, the interface build, the engine tests (655 passed), the interface tests (268 passed), `cargo check` and the tests of the desktop shell, all 36 starters and the registry's 13 packages in Check, all 36 starters in Preview in Chrome, and the desktop window itself with the engine from source: closing with and without unsaved files, more than one press of the close button, Cancel, save all and discard.
- Not run for this version: anything on Windows or macOS, an installed app, the packaged engine, a pull request on GitHub, an Android build, and the browser demo, which still says 0.14.0.

## v0.16.1 · 2026-12-23

A small fix release.

- **Fixed:** right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). Text fields, the code editor and the terminal keep Cut, Copy and Paste.
- **Fixed:** the same goes for an extension's own panel in Preview in the desktop app. The panel stays isolated as before and its text fields keep Cut, Copy and Paste. A right-click menu the extension draws itself still opens when it listens on an element or on `document`.
- Checked here, on Linux: the type check, the interface build, the interface tests (268 passed), `cargo check` of the desktop shell, and right-clicks in Chrome over Home, Preferences, the Studio with its terminal and Preview, an extension's panel with the desktop shell's script added, and the splash.
- Not run for this version: the desktop app itself, anything on Windows or macOS, the engine tests, an Android build, and the browser demo, which still says 0.14.0.

## v0.16.0 · 2026-12-21

One command for the MCP server in every Form app, a side panel you can drag, menus by keyboard, and a Windows start that no longer waits on a Windows service.

- **New:** `formext run mcp` starts the MCP server, the same words in every Form app; `mcp` and `--mcp` still work, and so does the installed app's own program. `--check` prints the app, its version and the number of tools, then stops.
- **New:** drag the edge of the side panel to make it wider or narrower, double-click it to put it back, or use the arrow on the edge to fold it away. The width is remembered.
- **New:** the agent dock shows its tour the first time you open it and not again. Preferences, Developer, Agent dock, "Show agent dock tour again" brings it back.
- **New:** the menus and Preferences work with the arrow keys, long menus scroll and stay inside the window, and the Preferences window can be moved and remembers its place.
- **New:** every list to choose from has the app's own look, on Linux and Windows too.
- **Changed:** Preferences has the family's gear.
- **Fixed:** on Windows the engine starts from a folder of plain files, not one packed file that is unpacked at each start. Two ways a start could hang are closed: it no longer asks a Windows service (WMI) that may never answer, and nothing it loads or starts can wait on the pipe it is started with, which stopped FormWav on one PC. Neither was reported for form.ext.
- **Fixed:** the theme, the panel widths and the other window settings are kept when the engine starts on another port.
- **Fixed:** opening Preferences no longer reads every provider key from the system's password store, which on a Mac could ask for your password once per key. When the password store refuses a new key, form.ext puts it in its encrypted file instead of failing.
- Checked here, on Linux: the MCP server over stdio with all three commands (33 tools), the engine tests (654 passed; one about the author of a pull request fails on this machine, and fails on the last version too), the interface tests (268 passed), the type check, the interface build, `cargo check` of the desktop shell, and the window in Chrome.
- Not run for this version: anything on Windows or macOS, the frozen engine, the desktop app itself, an Android build, and the browser demo, which still says 0.14.0.

## v0.15.1 · 2026-12-16

A small fix release.

### Fixed

- The Android app builds again: the build fetches Python's Android runtime from Google's mirror when Maven Central turns it away, and checks it against a pinned fingerprint.
- The Android build's notices step no longer stops on a clean machine with "No module named 'packaging'".

## v0.15.0 · 2026-12-15

form.ext for Android, your own language model provider and the Assistant, OpenCode and Ollama, form.ext's own titlebar, and FormPortal's apps folder honoured.

- **New:** form.ext for Android 14 and newer (64-bit Arm), on tablets, Samsung DeX and Chromebook-class devices first and on phones too. The same window and engine as the desktop app run inside the app: the desktop layout on a wide window with a mouse, touch-sized controls on tablets, one column on phones. The Run pane lists the Form apps installed on the device; Run serves a project to the app, Send hands it the built package, Open starts it. A `.formpkg` shared to form.ext becomes a new project. Build it with `setup/build_android`.
- **New:** on Android the dock's Termux agents tab starts Claude Code, Codex, OpenCode or Grok Build inside Termux, listing only the ones Termux has, and explains the two setup steps when they are missing.
- **New:** Android builds carry FormSlot, the family's codebase memory for agents, as its own program reached over MCP (View, FormSlot Status). The FormSlot code in Android builds of this app is licensed under GPL-3.0. Source: https://github.com/nodemode-dev/formslot.
- **New:** Preferences, Providers: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible address. List Models asks the provider for its models; keys stay in the system keychain, or in form.ext's encrypted keys file where there is none (on Android sealed with a key from the Android Keystore), and go only to that provider. For OpenCode, form.ext uses OpenCode's current inference address and picks the right endpoint for each model.
- **New:** the Assistant (View, Assistant, Ctrl or Cmd Shift A), off until you turn it on in Preferences, Providers. It answers in a small panel and runs form.ext's own commands, the same ones as the menus.
- **New:** OpenCode and Ollama join the agent programs. An OpenCode tab is connected to the formext tools; an Ollama tab runs the model chosen for Ollama in Providers, and a running Ollama server is noted even when the program is not installed. `./formext agents install opencode` sets OpenCode up for your account. Grok is now labelled Grok Build.
- **New:** on Linux and Windows form.ext draws one titlebar with the app icon, the menus, the title and the minimise, maximise and close buttons; drag its empty space to move the window and double-click it to maximise. On Linux, Preferences, General, Window, "Use the desktop's titlebar" gives the window back to your desktop's titlebar, with the menus in a row under it.
- **Changed:** on macOS the menus are only ever in the menu bar at the top of the screen, also when building it fails.
- **Fixed:** form.ext reads FormPortal's apps folder the way FormPortal does, including a folder you moved and a folder chosen for one app, so the Run pane and `formext cli apps` show where each app is and say when an install is outside that folder.
- **Changed:** the skills copied from the other Form apps are named `formext-` plus their own name (for example `formext-formpdf-harness`), so they no longer clash with the apps' own skills installed beside them. `./formext agents install` installs them under the new names.
- **Note:** on Android, Run and Send reach nothing on a device until the host apps read form.ext's served extensions and accept a shared `.formpkg`; form.ext's side is ready. Form apps reach each other's engines only when they are signed with the same key, and the Run pane says when one is not.
- Checked here, on Linux: the engine tests (579 passed with pytest, 76 with unittest) and the interface tests (268 passed), the type check and the interface build, `cargo check` of the desktop shell, the engine started on a free port with every router loaded, the MCP server over stdio (`initialize` and `tools/list`, 33 tools), the providers and Assistant routes, the Android host list and served extensions with the engine set to Android, and the skill and agent checks (`./formext agents sync --check`, `setup/hosts.py --check`).
- Not run for this version: an APK build and any run on an Android device (formcompiler builds the first APK), FormSlot itself, the frozen engine, anything on Windows or macOS, and the browser demo, which still says 0.14.0.

## v0.14.0 · 2026-12-11

Grok as the fifth agent, Install buttons, safer starts on Windows, the Linux AppImage fixes, 26 themes and the interface size.

- **New:** Grok (xAI's `grok`, Grok Build) is the fifth agent program beside Claude Code, Codex, Cursor and Antigravity. It gets a tab of its own in the Studio's Terminal panel with the formext tools connected through a private `.mcp.json` in its own folder, taken out when the tab closes. `FORMEXT_GROK_BIN` points at another copy.
- **New:** Install buttons. A program that is not on the computer has an Install button in the panel's More agents menu, and Claude Code's not-installed note has one too; the command palette has Install Claude Code, Codex, Cursor, Antigravity and Grok. One click runs the maker's own install command in a new tab (PowerShell on Windows, your login shell elsewhere) with the command shown, and the program opens when it is done.
- **New:** the panel opens on Claude Code when it is installed (the shared panel module 2.3.1), and the shared agent finder is 1.2.0.
- **New:** 26 themes, six of them light, with FORM-DARK and AMOLED Black true black on every surface, and an accent colour choice; text on the accent turns black or white so it stays readable. New users start on FORM-DARK with form.ext's blue. If you used form.ext before, your theme and the orange accent stay exactly as they were, and you can switch in Preferences, Interface.
- **New:** Interface size in Preferences, Interface: 75, 90, 100, 110, 125 or 150 %, or any size from 50 to 200 %. The View menu has Zoom In, Zoom Out and Actual Size (Ctrl or Cmd with `=`, `-` and `0`). The desktop app uses the window's own zoom, applied before the window first paints.
- **New:** the Linux AppImage adds form.ext to your applications menu, with its icon, the first time it starts. A notice says so with a Remove button, and Preferences, Interface, Desktop app has the switch to turn it off at any time. The deb and rpm are unchanged.
- **New:** Preferences, About names the version.
- **Fixed:** Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMEXT_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- **Fixed:** on Windows, Claude Code tabs and Chat could be refused when the instructions, a path with a space or a first prompt held characters the command interpreter reads. The instructions now go in a private file, paths are given by their short names, and a first prompt that would be refused is typed into the tab when it is ready. Chat already sent every message on standard input.
- **Fixed:** on Windows, the Terminal tab did not open when `COMSPEC` was quoted, empty or wrong; it now falls back to `cmd.exe`, then PowerShell.
- **Fixed:** the Windows installer stops a running form.ext engine before it replaces or removes files, so an update or uninstall no longer stops with an error.
- **Fixed:** a prompt of several lines sent to an open Claude Code tab arrives whole instead of going off at its first line. Cursor's install command shown on Windows is its PowerShell line.
- **Ports:** form.ext keeps 8640 and 5640. None of the eight family apps whose ports moved (FormTools, FormRig, FormFabric, FormCraft, FormBlocks, FormAvatar, FormSocial and FormNET's development client) is simulated or named with a port here, so nothing else changed.
- **The browser demo** in `demo/` is rebuilt and says 0.14.0.
- Checked here, on Linux: the engine tests, the interface tests, the type check and build, the agents and dock check, the notices check and `cargo check` of the desktop shell; the window in headless Chrome at 75 % and 150 %, the themes and the accent for a new user, an earlier user and a saved choice, and the demo from `file://`.
- Not run for this version: anything on Windows or macOS, a real Wayland desktop and a real AppImage, real installs and sign-ins of the five agent programs, and signed builds.

## v0.13.0 · 2026-11-30

The menus in the window fit the window and say when there is more below.

- **Fixed:** on Windows, Linux and in the browser demo, a menu in the window's menu bar had no height limit, so in a short window its last items ran off the bottom of the window and could not be reached. A menu is now at most three quarters of the window tall, never reaches past its bottom edge, and scrolls the rest. It still opens just under its name in the bar.
- **New:** a menu that is cut off fades out its last rows and shows a small pill with a down arrow at its bottom while items remain below. Both go away at the last item and come back when you scroll up. A menu that fits shows nothing, and with reduced motion turned on the hint appears and goes without a fade.
- **Changed:** an open menu now closes when the window is resized, as it already did when the window lost focus.
- The macOS menu bar, which is the system's, is unchanged. form.ext has no right-click menus, so nothing else changed.
- **The browser demo** in `demo/` is rebuilt and says 0.13.0.
- Checked here, on Linux, in the rebuilt browser demo in headless Chrome with the CPU slowed 4 times: every menu at 1280 by 800, 1000 by 480 and 800 by 320 opened 2 px under its name, inside the window and within three quarters of its height; at 800 by 320, File and Project were cut to 240 px and showed the hint, which was gone at their last item. The interface tests (268) and the frontend build passed.
- Not run for this version: the engine tests, the desktop shell, anything on macOS or Windows, the hint's fade timings, keyboard use and the 1871 by 1080 and 1280 by 720 sizes.

## v0.12.2 · 2026-11-29

The engine tests pass again. Nothing a person uses changed.

- **Fixed, tests only:** the code-rule tests reset the hello example's permissions but kept the `services: ["formcite"]` it gained in 0.12.0, so the checker rightly reported a service without `fcite.addon`, and 19 tests failed. They now remove `services` along with the permissions.
- **Fixed, tests only:** the host-list test looked for `manifest.extensions: formcut` at the start of a joined list. Since the family spec copy was refreshed, more apps declare extensions and FormCut is no longer first. The test now looks for FormCut anywhere in that list.

## v0.12.1 · 2026-11-27

A host now finds a running FormCite by itself, and the contract says plainly what an older host does.

- **Fixed:** the Python host looked for FormCite only on port 8330. FormCite's desktop app takes a new port each time it opens and writes it to `engine.json` in its data folder. `FamilyService` now uses, in order, the port it is given, the port in that file (`FORMCITE_DATA_DIR`, else `~/FormCite`), then 8330. A missing or unreadable file is skipped.
- **Changed, contract section 6a:** a 0.11.0 host refuses a package that asks for `fcite.addon`, so that package never reaches the bridge and never sees `-32601`. Only a package that does not ask for it sees `-32601` from an older bridge. API 1 cannot mark a permission optional, so an author who needs both hosts ships two builds.
- **Manual:** Preview always answers `fcite.call` from a simulated library. The manual now says how a real host reaches a real FormCite: the consent sentence, `pair()`, the approval in FormCite's Connections view, `collect()`, then `call()`.
- Checked here, on Linux: joined to a real FormCite 0.13.9 engine through the host bridge and `FamilyService`, the `hello` example showed one found title after the host's consent and the approval in FormCite; `-32001` with the permission off; `-32601` from the 0.11.0 bridge; `-32004` after access was removed in FormCite and `-32003` after a pairing was denied. `FamilyService` found an engine on port 8963 from `engine.json` with no port given, and fell back to 8330 when the file was missing, broken or held a port that was not a whole number.
- Not run for this version: `./formext test`; form.ext's own window; anything on macOS or Windows.

## v0.12.0 · 2026-11-27

An extension can ask FormCite for sources through the host app.

- **New optional contract call:** `fcite.call { service, method, params? }`, under the new permission `fcite.addon`. A package names the services it wants in a new `services` field, and the person is asked once per service: "Let {Name} search, cite and add to your FormCite library?". The one service in the catalog is `formcite`, with `search`, `get`, `cite`, `bibliography`, `add` and `import`.
- **Who makes the request:** the host app, never the extension's frame. The host may reach `127.0.0.1` for a cataloged service only; the extension never sees an address or a token, and `net.fetch` stays https only.
- **Answers a caller can rely on:** `-32001` when the permission or the service was not granted, `-32601` from a host that predates the call, `-32602` for an unknown service or method, `-32003` when FormCite is not running or has not approved the app, `-32004` with FormCite's own reason when it refuses.
- **Product ids:** `formtxt`, `formcel` and `formcite` are accepted in a manifest.
- **Preview:** carries a simulated FormCite, and the `hello` example searches it. Setting the local storage key `formext.sim.olderHost` to `1` makes Preview behave as an older host.
- Checked here, on Linux, in a built copy: `hello` showed one found title when allowed, `-32001` with the permission turned off, and `-32601` as an older host. `formpkg.py validate` accepted `hello` and refused an unknown service id.
- Not run for this version: `./formext test`, so it is not known whether an existing case needs the new schema values. A real, approved FormCite search through the Python host stopped at the pairing step, which needs a person to approve it in FormCite. The browser demo in `demo/` was not rebuilt. The desktop shell was not compiled. The kit in `contract/` has not been copied to the other Form apps or the registry.

## v0.11.0 · 2026-11-23

form.ext has a full test suite.

- `./formext test` runs two layers: interface logic (vitest with happy-dom, `frontend/tests/unit`) and the engine (pytest against the real FastAPI app, `tests/`). `./formext test unit` or `./formext test engine` runs one. `docs/TESTING.md` says how to run them and what a test must do to be accepted.
- 821 new cases run the app and check what a user or a calling program would notice: manifest and sandbox rules against the contract, packages read back with an independent zip reader, every shipped template scaffolded and validated, projects and files on disk with path escapes refused, a registry submission prepared with no network, every write route refused without the window key, keys and seals, the command line and the MCP server, the SDK and the host bridge run against each other, the simulated host apps, the in-browser demo engine, and panes mounted in a document. With the 41 cases that were already here, 862 pass.
- No app code changed. Where a test showed the app to be wrong, the test stays as a strict expected failure whose reason starts with `DEFECT:`. There is 1 such case: the MCP `move` tool lists `source` as required but leaves it out of its properties while refusing additional properties. `git grep -n "DEFECT:" tests frontend/tests` lists it.
- CI runs the tests on every pull request in one job, `test`, on Linux.
- Not run for this version: the browser demo in `demo/` was not rebuilt, so its built script still says 0.10.0. The desktop shell has no tests. The tests did not run on macOS or Windows.

## v0.10.0 · 2026-11-20

form.ext understands the Form family's shared style names, its browser demo is rebuilt, and the README says it is released.

- **Shared style names:** every style name FormVis uses now works in form.ext too, each one following form.ext's own colours, sizes and three themes, so a panel shared across the family looks right here without changes. Nothing in form.ext looks different: the screens were compared before and after in Studio Dark, light and AMOLED Black.
- **The browser demo is rebuilt:** the demo you open from `demo/index.html` now shows this version and everything added since 0.4.1, and it opens with no error in the browser's console (it no longer asks for a window key that only the app has).
- **The README's status** now says released, built and tested on macOS, Windows and Linux (the owner's statement).
- Checked here: on Linux, the demo built before and after and opened in three themes and three views, the value of every style name compared, the tests in `tests/` (41, none of which can start a real agent program), the agents check, the engine's self check, the hosts check and the frontend build as the repository's own checks run them.
- Not verified by this release: the desktop shell was not compiled on the build machine. No real agent program was run.

## v0.9.0 · 2026-11-20

The Windows engine opens no console window, the app waits a shorter time for its engine, and the terminal panel's guide names all four agent programs.

- **No console window on Windows:** the Windows engine is now built without a console window of its own. A build made with `FORMEXT_ENGINE_WINDOWED=0` keeps the console. macOS and Linux are unchanged.
- **Behaves differently:** the app now waits at most 90 seconds for its engine to come up, instead of 120, and then shows the dialog that says why.
- **Fixed on macOS:** an engine that was left behind and had just been ended could still be taken for running, and the next start was refused with "could not stop an engine that was left running". It now counts as gone.
- **The guide in the terminal panel:** when Claude Code is installed, the guide now also says that Codex, Cursor and Antigravity each get a button of their own when they are on this computer. The manual names all four programs where it says which of the Studio's own tabs are not asked.
- Checked here: on Linux, the Windows build script with stand-ins (the console switch on by default and off with `0`, never on Linux), the engine's self check with no output streams, the shell's start-up functions with the 90 second wait in a scratch build, the macOS fix with the Linux process folder hidden, the tests in `tests/` (41, none of which can start a real agent program), the agents check, the engine's self check, the hosts check and the frontend build as the repository's own checks run them.
- Not verified yet: anything on Windows or macOS. The desktop shell was not compiled on the build machine, so the release build is its first compile. No real agent program was run.

## v0.8.0 · 2026-11-19

form.ext starts and stops cleanly beside its engine, on Windows too, and a start that fails says why.

- **Nothing is left running after a quit:** on Windows the engine and everything it started (terminals, agent programs) now end when the app ends, however it ends, a quit and Task Manager alike. On every system the engine watches the app that started it and stops within about two seconds when that app is gone.
- **A start that fails says why:** when the app cannot start, a dialog now says what happened (the engine program is missing, it could not be started, it stopped and with which code, another copy holds the data folder, or the app waited too long), shows the engine's last lines and gives the path of the engine's log. The app goes only after the dialog is closed. Before, the app could close without a word.
- **One engine per data folder:** an engine that is started while another one serves the same data folder for a running app stops with one sentence that names the other. An engine that was left behind by an app that is gone is ended and replaced.
- **A double click on the engine opens the app:** the engine program in the install folder serves nothing on its own. Started by hand, it opens form.ext and stops, or says that it is a part of form.ext when the app is not near it.
- **The engine keeps a log:** `Logs/formext-engine.log` in the data folder, with the last three files kept. When the engine has no error output of its own, its errors go to `Logs/formext-engine-errors.log` beside it.
- **Behaves differently:** the app now waits at most 120 seconds for its engine to come up and then shows the dialog; before, it waited without limit. The development engine (`./formext boot`) is not affected by any of this: it has no log file, takes no lock and runs beside the desktop app as before.
- **Not covered:** an engine left behind by 0.7.0 or older is not found by the first start after the update, because those versions wrote no lock. It does not stop 0.8.0 from opening; end it in Task Manager or restart the computer once.
- Checked here: on Linux, with stand-ins for the app: a second engine refused while the first kept serving, the engine gone about a second after its app, a stuck engine replaced, damaged lock files replaced, the engine started alone with and without an app near it, the engine with no output streams, and a normal start; the tests in `tests/` (40, none of which can start a real agent program); the Windows-only code checked against the Windows interfaces without being run; the engine's self check, the hosts check and the frontend build as the repository's own checks run them.
- Not verified yet: anything on Windows or macOS. The desktop shell was not compiled on the build machine, so the release build is its first compile. No real agent program was run.

## v0.7.0 · 2026-11-19

Antigravity joins Claude Code, Codex and Cursor, and form.ext finds these programs however it was started.

- **Antigravity:** Google's Antigravity (the `agy` program) is the fourth agent program form.ext works with. The terminal panel shows an Antigravity button when the program is installed, and it opens in a tab of its own. `./formext agents install` also connects Antigravity, by adding form.ext's MCP server (and formMCP when it is installed) to `~/.gemini/config/mcp_config.json`; everything else in that file is kept, and a server of the same name that form.ext did not write is left alone.
- **Agent programs are found wherever they are installed:** an app started from the Dock, the Start menu or a desktop launcher does not get the PATH a terminal has, so form.ext could call an installed Claude Code, Codex or Cursor missing. It now also looks in the folders these programs are usually installed to and in the PATH of your own shell. When a program is not found, the message says where form.ext looked; when it is found but does not start, the message says so and gives the program's own error line.
- **The engine starts without a console:** an engine that is started with no output streams, as a desktop build on Windows starts it, no longer stops at start.
- **Behaves differently:** an Antigravity tab does not open in the project's folder. It opens in a folder of form.ext's own inside the data folder, because Antigravity reads its connection to form.ext from a file in its working folder and that file should not be written into your project. Chat is now started through your login shell, as the tabs already were. A program that is installed but cannot start is no longer offered as installed.
- **For agents:** the status answer for the agent programs lists four and says for each whether it runs, is broken or is missing, how it was found and where the search looked. `agents/manifest.json` lists the panel's six kinds of tab. `./formext agents status` has an Antigravity section.
- **Kept in step:** the terminal panel's files were replaced by the family's next version of them, unchanged, and the part that finds the agent programs is one file shared by the family's apps; `./formext agents sync --check` fails, naming the file, when either differs from its recorded copy.
- **Docs:** README, the manual, the wiki pages and the help texts name four agent programs.
- Checked here: with stand-ins for all four programs, on a scratch data folder and home: the status with the programs present, missing and broken; Codex, Claude Code and Antigravity tabs opened through the engine; the Antigravity tab's connection written and removed again with the rest of its file untouched; `agents install` for Antigravity; the engine started with its output streams closed and started normally; the tests in `tests/` (29, none of which can start a real agent program), the agents check and the frontend type check.
- Not verified yet: the real Antigravity, Claude Code, Codex and Cursor (stand-ins only), the Antigravity button and tab in a window (not looked at in a browser), the desktop shell (not compiled on the build machine), a production build, Windows and macOS.

## v0.6.0 · 2026-11-19

The Studio's Terminal tab is now the terminal panel every Form app shares, and it has Codex and Cursor tabs.

- **The shared terminal panel:** the Terminal tab in the Studio's bottom panel is now the Form family's shared terminal panel. It is where it was, next to Problems, Host calls and Output, with the same key (Mod+J), the same fold arrow and the same height. Shells, Claude Code and Chat work as before, and Chat's first line still names the working folder and says whether formMCP was found. A tab whose program has ended is shown struck through.
- **Codex and Cursor tabs:** the panel shows a Codex button and a Cursor button when those programs are installed, and each opens its program in a tab of its own in the project's folder. A new More agents menu gives the install command for the one that is missing, opens the Outside agents choice in Preferences, and has Show me around, a short tour of the panel.
- **The question for outside agents:** the question is now the shared panel's dialog. It names the agent when the engine knows who is asking, says what it asked to run, offers Deny, Allow once and Always allow, counts the requests that are waiting ("Request 1 of 2"), opens above any other dialog of the app, and closes by itself when the request is answered elsewhere or has run out of time. Escape still means Deny. What the three answers do has not changed.
- **A quieter start:** when the app opens on Home with the Terminal tab remembered, the panel asks the engine for nothing until the Studio is opened. Before, it started a shell behind Home.
- **Behaves differently:** after a reload the terminals come back with the last one in front, not the first, and a Chat tab is not reopened by itself. The panel's top row and the line you type in look slightly different (a larger send button, its mark in the accent colour), and Chat's first line sits lower in the empty pane. On macOS, Cmd+J is the panel's key and Ctrl+J typed in a shell now reaches the shell; before, it did nothing there.
- **For agents:** the MCP entry form.ext writes for its own Claude Code and Chat tabs is now named `formext_tab`, so it no longer shares a name with the `formext` entry that `./formext agents install` writes. In those tabs the tools are `mcp__formext_tab__*`; `./formext claude` and installed agents still use `formext`. `agents/manifest.json` lists the panel's five kinds of tab: shell, Claude Code, Codex, Cursor and Chat.
- **Kept in step:** the shared panel's files are a copy and are not edited here. `./formext agents sync --check` and the tests fail, naming the file, when one of them differs from the list that came with the panel, is missing or is extra.
- **Docs:** README and the manual name the Codex and Cursor tabs.
- Checked here: the panel in headless Chrome against the engine run from source, with stand-ins for Claude Code, Codex and Cursor: opening and folding with Mod+J, a command typed in a shell, a second shell, the Claude Code, Codex and Chat tabs, the keys, three themes, a reload, and the question through the MCP endpoint with each of its answers, with two requests waiting and under Blocked; a cold load with the tab remembered open under 4x CPU and network throttling; the tests in `tests/`, the engine self check, the agents and hosts checks and the frontend type check.
- Known: the panel stays at the bottom of the Studio at its set height; it has no right-hand position and is not resized by dragging. The tour does not start by itself; Show me around in the More agents menu runs it. The browser demo in `demo/` was not rebuilt for this release, so it still shows the 0.4.1 interface and says 0.4.1.
- Not verified yet: the desktop shell (not compiled on the build machine, so the release build is its first compile), the real Claude Code, Codex and Cursor, a whole Chat turn, the browser demo with the new panel, Windows and macOS.

## v0.5.0 · 2026-11-19

Changes are made in the form.ext window or asked there first, and there is a true-black theme.

- **Only the window changes things:** the engine takes changes only from the form.ext window: saving settings, opening a terminal or typing into one, answering a Chat permission card and every change to a project. Changes from outside the app's window are refused. Agents and the command line reach a running engine through its MCP endpoint, where the next point applies.
- **Outside agents ask first:** an agent or the command line that wants to change something asks in the form.ext window. Settings, Developer, Outside agents is Ask (the default), Allowed or Blocked. Under Ask the window shows Deny, Allow once and Always allow; with no window open the change is refused at once, and a question nobody answers is refused after two minutes. Reading always works. Only the window can change this setting; a change made to it outside the app turns it back to Ask, and the app says so once. Anyone who scripts form.ext with no window open chooses Allowed in the window first.
- **The Studio's own tabs:** the Claude Code and Chat tabs in the Studio's terminal panel are not asked that question under Ask or Allowed. Each tab gets its own pass when it opens, and the pass stops working when the tab closes. Blocked stops their changes too, so Blocked stops every agent's changes; reading still works. In those tabs Claude Code runs the tools that only read without asking, and asks before any other.
- **Sealed settings:** the FormPortal folder, the FormPortal command line and the Outside agents choice are sealed with a key kept in the system keychain. A change made outside the app reads as the default until it is saved again in Settings. Without a keychain they work as before. New dependency: keyring 25.7.0 (MIT).
- **New theme, AMOLED Black:** a true-black window for OLED screens, with panels told apart by their outlines.
- **Desktop:** the app waits as long as the engine needs to start, as before. If the engine starts but the window never gets what it needs to save, the app says the engine failed to start after 10 seconds instead of opening a window that cannot save.
- **For agents:** `agents/manifest.json` says what form.ext offers agents (33 MCP tools, 19 that only read, 14 that ask first, and 3 skills). `./formext agents sync` writes it and `--check` fails when it is out of date.
- **Hosts:** the list of apps that load extensions (`setup/hosts.json`) and `.claude/skills/HOSTS.md` are written from the family's list of apps by `setup/hosts.py`, and CI checks them. They change only when something they show changes.
- **Engine, for a later release:** the engine can start Codex and Cursor's agent in a terminal tab, say in one call whether Claude Code, Codex and Cursor are installed, say which agent is asking and when a question was answered or ran out of time, and let a window follow what outside agents are calling. The window does not use these yet: form.ext keeps its own terminal panel in this release.
- **Docs:** README, the wiki, the manual, the tool reference and the skills describe Ask, Allowed and Blocked and what a closed window means for an agent. The release page lists every place that holds the version.
- Checked here: the engine run from source with stand-ins for the window, the keychain, Claude Code, Codex and Cursor, under Ask, Allowed and Blocked, through the MCP endpoint and the command line; the question and AMOLED Black in Chrome under 4x CPU and network throttling; the engine self check, the tests in `tests/`, the agents and hosts checks and the frontend type check.
- Known: the browser demo in `demo/` was not rebuilt for this release, so it still shows the 0.4.1 interface and says 0.4.1.
- Not verified yet: the desktop shell (not compiled on the build machine, so the release build is its first compile), the frozen desktop engine, a real keychain, the real Claude Code, Codex and Cursor, Windows and macOS.

## v0.4.1 · 2026-11-11

- Fixed: two registry pull requests at once broke each other (one failed with "nothing to commit", the other could push the wrong folder), because both used the same working clone. The clone, commit and push steps now take a lock, in the engine and across processes, so the second waits for the first.
- Fixed: the kit's package check and the host accepted an `entry.ui` ending in `/` (`ui/index.html/`); both refuse it now, and so does the browser demo's port of the kit.
- Fixed: `formext.bat cli`, `mcp` and `agents` dropped arguments after the eighth; they now pass every argument, quoting unchanged. Traced, not run on Windows.
- The engine's self check (`--selfcheck`, run by CI) now checks both fixes and fails when either regresses.
- Fixed: an `entry.ui` whose last part is `.` (`ui/index.html/.`) or empty still passed the kit, the host and the demo; all three refuse it now, and the kit refuses a backslash as the host does. `./ui/index.html` and `ui//index.html` still pass.
- A second pull request waits at most 10 minutes for the first, then stops with "another pull request is still running", in the engine and across processes.
- The `.bat` scripts are checked out with Windows line endings (`.gitattributes`), so cmd.exe finds their labels reliably.
- The self check also runs two whole pull requests at once (with GitHub and git stubbed) and fails if their clone and push steps overlap, and checks that the wait gives up.
- Known, unchanged: Submit runs the registry's `tools/check.py` inside the engine process, an owner decision; two submits at once can leave the engine's standard output redirected (see `backend/HASHOUT_LOG.md#pr-lock`).

## v0.4.0 · 2026-11-10

The host app's source sits beside the project, the skills know the whole family, and the registry pull request opens from the window.

- **Host sources:** form.ext brings the source code of the app an extension is for onto the computer, read-only, in the data folder (`sources/[repository]/`): a shallow clone of the app's public repository, or an archive when git is not installed. A project made or opened in the window pulls its host's source in the background, and the Studio's project card shows where it stands with one button (Get, Update, Retry). New commands and MCP tools: `source`, `source_files`, `source_read`, `source_search`. Each answer names the docs to read first and the files that implement the extension host in that app. Claude Code started from the Studio gets the source as an extra directory, and `docs` answers an app's page from its pulled source when that is newer than the bundled one. FormPortal and the registry can be pulled the same way.
- **The family:** `family` lists every Form app with its repository, API page, starters, skills and source, and says whether formMCP, FormSkills and FormPortal are on the computer. `skills` lists an app's skills (bundled here, in its source, and released through `formskills-cli`) and installs the released ones on request.
- **Skills:** `formext-harness` pulls and reads the host's source before writing code (new `host-source` sub-skill) and names the commit it wrote against; `formext-hosts` gains `family.md` (how the apps, FormPortal, form.ext, the registry, formMCP and FormSkills fit together) and `sources.md` (where each host implements the contract). The host skills and three app API pages (form.md, FormVFX, FormSkills) are refreshed from the apps' current sources.
- **Submit to Registry:** there is no clone to set up. form.ext keeps its own copy of form.ext-registry and runs the registry's `tools/check.py` from it on every submit. **Open pull request** (Publish, or `submit --pull-request`) forks the registry into your GitHub account, pushes the folder on a branch and opens or updates the pull request, through GitHub's `gh`; it asks first, and refuses while the checks fail or a placeholder text is left. `submit --ready` says what the computer still needs. New starter READMEs carry the Permissions and Screenshot sections the registry asks for, and a missing LICENSE is written in full for Apache-2.0 and MIT.
- Checked here: clones of all fourteen family repositories; list, read and search over them; the archive path against a local mirror; `skills` through a locally built formskills-cli; submit with the registry's own checks; the pull request flow against local stand-ins for the registry, a fork and `gh`, from the command line and in the window; both panes in Chrome under 4x CPU and network throttling; the engine self check and the frontend build.
- Includes every v0.3.1 fix: main was merged into this release, and the browser demo bundle was rebuilt from the merged tree (v0.3.1 had edited its version strings by hand).
- Not verified yet: the pull request against GitHub itself, the archive download from GitHub, FormSkills' released catalogue (neither address is reachable from the build machine), Windows, and the frozen desktop engine.

## v0.3.1 · 2026-11-10

- Fixed: the contract kit's id, panel and command id and version patterns ended in `$`, which also matches before a trailing newline, so a manifest with such an id or version passed the check and the package file was named with a newline; they now end in `\Z` in the kit (`formpkg.py`, `formext_host.py`) and in the engine's own id patterns (`portal.py`, `workspace.py`, `keys.py`, `package.py`).
- Fixed: the kit's check accepted an `entry.ui` that the package would never contain (a hidden file or a `../` path); it now requires the entry to be one of the files that get packed.
- Fixed: `formext.bat cli`, `mcp` and `agents` passed the subcommand word twice and dropped the last argument; they now pass the arguments after it.
- Fixed: the kit's `entry.ui` check compares the normalised path, so `./ui/index.html` and `ui//index.html` pass as before, and `SHA_RE` in `package.py` and `library.py` now ends in `\Z` too.
- The tracked demo bundle `demo/assets/formext.js` was not rebuilt: its two version strings (`version:` in the health answer and `hy`) were edited by hand to 0.3.1.
- Fixed: a registry index entry whose `sha256` is not exactly 64 lowercase hex characters is refused before it is used in the package cache path.

## v0.3.0 · 2026-11-09

The browser demo opens inside the app.

- **Demos:** Home has a Demos section with the studio demo (Golden Hour, Mail Merge and Rating Desk in a sample workspace), and Help has Demo: The Studio with Sample Projects (the palette command `demo.studio`; on macOS in the system menu bar too). Opening it asks first, offers Save All when files are unsaved, and reloads the window on the demo's own engine and sample disk: nothing reaches the projects folder, publisher keys, settings or FormPortal's folder, no engine request is made, and the window's remembered project, pane and tabs stay yours. A Demo button in the title bar, Help, Leave the Demo, and Home's Leave Demo end it and remove what the demo made; quitting the app ends it too.
- **Demo:** the page engine moved from `demo/src/engine/` to `frontend/src/demo/engine/` and is shared by the browser demo and the app; the thirteen registry packages the demo shows ship in the app as files (`frontend/public/demos/studio/`, written by `scripts/demo-media.mjs`).
- Fixed: with the sidebar collapsed, the form.ext icon at the top left sat right of the icons below it and was clipped by the edge; it now centres over them.
- Not covered: Preview's grants and extension storage are kept by the contract kit's host bridge under its own keys, which a demo preview shares with a real preview of an extension with the same id.

## v0.2.3 · 2026-11-09

- The Library's registry shelf reads form.ext-registry: this build trusts the registry's index key (`backend/app/registry_keys.txt`), so the signed index and block list are read instead of refused with "this build trusts no registry key yet".

## v0.2.2 · 2026-11-08

- Fixed: the Intel Mac (macos-x64) desktop build's engine could not load package signing, so Library, Package, Publish and Run in App failed to start ("Symbol not found: _SSL_get0_group_name"). cryptography 49 and later ship no Intel Mac wheel, so it was compiled against another OpenSSL than the one the app carried. Intel Macs now install cryptography 48.0.1, whose wheel includes its own OpenSSL; every other platform keeps 50.0.2.
- Checked here: the engine's self check with cryptography 48.0.1, all thirteen routers. Not verified yet: the macos-x64 build, which FormCompiler runs.

## v0.2.1 · 2026-11-08

The README shows the new window, and the repository has the community files every Form repository has.

- **README:** nine new screenshots of the 0.2.0 window (Home in dark and light, New Extension, the Studio, Check, Preview in a simulated app, Package and Sign, the Terminal and Preferences) as WebP, replacing the old PNGs; the icon in light and dark; Home, Terminal and Claude Code, and Preferences sections.
- **Community:** `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` (extensions go to form.ext-registry, contract changes to the kit first, and the studio, its starters and its SDK here, with the GPL and Apache-2.0 parts named) and `SECURITY.md` (what is supported and what counts here); the README links them.

## v0.2.0 · 2026-11-08

form.ext takes the Form family's look: one window with a start page and a full-window Studio.

- **Start page:** the family sidebar (Home, Recent, Registry, Docs, Preferences, Help) with a 49 px icon rail, a greeting, a Make an extension card, Recent cards and a tile for each of the twelve apps. The sidebar is on this page only.
- **Studio:** the Edit pane is now a full-window editor: tool strip (project, Check, Preview, Run in App, Package, Publish), Files and Library, tabbed code, a Manifest, Permissions and Check inspector, and a bottom panel of Problems, Host calls and Output. Preview opens beside the code; Package, Run in App and Publish open as sheets.
- **Menus:** the macOS system menu bar (File, Edit, View, Project, Package, Publish, Help) built with `@tauri-apps/api/menu`; the same menus in the title row on Windows, Linux and in a browser.
- **Preferences:** Mod+, opens FormVis's Preferences dialog with eight sections wired to the engine's settings.
- **Desktop:** an overlay title bar with the traffic lights in the 38 px title row, the window title follows the open project, and the ground is #0a0a0a.
- **Icons:** the new form.ext app icon (the bundle icons, the README in light and dark) and in-app mark (sidebar, favicon, the splash at 72 px with its bar re-sampled from the mark), and every Form app's own icon art on Start, Recent, the project card and the switcher.
- **Terminal:** a Terminal tab in the Studio's bottom panel (View, Terminal, Mod+J) with real shells, a Claude Code tab and a Chat tab on `claude -p`, started in the open project's folder with formext and formMCP and the skills available. The engine owns the sessions over local-only, session-guarded routes; xterm, ptyprocess and pywinpty are in NOTICE.md.
- **Home:** a Home button and the app name in the title row, and File, Home (Mod+Shift+H) in both the macOS menu bar and the in-window menus, with no layout shift.
- **Scripts:** `formext_oc_install` (renamed from `oc_install`), `build_app` and Windows twins `formext.bat`, `formext_oc_install.bat` and `build_app.bat`.
- **Agents:** `./formext agents install|status|sync` (`--check` for CI) and `./formext claude`; the formMCP hub beside formext in `.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json`; the `formext-hosts` skill and the host apps' own skills copied unchanged, with sources in `.claude/skills/HOSTS.md`.
- **Studio details:** the Manifest inspector in grouped property rows, the Check tool pressed while its results show, Library cards that fit the left panel, no scrollbars anywhere, and zero layout shift as the Studio loads.

## v0.1.1 · 2026-11-07

form.ext reads and submits to form.ext-registry (`nodemode-dev/form.ext-registry`), the single source of official Form extensions.

- **Library:** the Examples shelf is now the Registry shelf. It downloads the registry's signed index (`registry.url`, `FORMEXT_REGISTRY_URL` overrides), checks `extensions.json.sig` with the registry keys compiled into the engine (`backend/app/registry_keys.txt`, comment lines only until the owners add theirs) and `FORMEXT_REGISTRY_PUBKEY`, and shows each extension with the Verified mark, its app, version, permissions and source link. Inspect and Import download the package and check its SHA-256 and publisher signature before the usual import. It says plainly when no key is trusted yet, when the registry is private or not published, unreachable, or the signature does not match. The local examples folders are gone.
- **Publish:** Submit to Registry writes the project in the registry's layout (`extensions/<id>/` with `package/`, the source, README, LICENSE, CHANGELOG and the `docs/screenshot.png` slot), runs the registry's own `tools/check.py` from a local checkout (`registry.checkout`), or form.ext's Check without one, and shows the `git` and `gh` commands that fork the registry and open the pull request.
- **Agents:** `submit` on the command line and as the 27th MCP tool; the harness skill teaches it.
- **Demo:** the page's Library shows the bundled registry packages as the registry's verified entries, and Submit to Registry runs in the page.
- **Contract:** `extensions.schema.json` takes the registry's `verified`, `registry_commit` and `source` entry fields.

## v0.1.0 · 2026-11-07

The first release of form.ext, the Form family's extension studio: make, preview, check, package, sign and publish extensions for every Form app, against the Form Extension Contract, API 1.

- **Home and New:** recent projects, Open Folder, Import .formpkg and the examples; a new project for any of the twelve host apps from a panel, command, or panel-with-commands starter that reads the app's document and runs a real command.
- **Edit:** a file tree, a CodeMirror 6 editor, a manifest form in two-way sync with `manifest.json`, the permission picker in the contract's plain words, panels and commands editors, and an unsaved-change guard.
- **Preview:** the extension in a simulated host for its app, using the contract's own host bridge, with a realistic document, an event injector, a log of every message, and permission and consent toggles.
- **Check:** the schema, the kit's package rules, what an API 1 host accepts, and lint for what the extension sandbox blocks, each problem with its file, line and fix. Bundled, minified SDK code is read correctly, so every first-party extension checks clean.
- **Run in App:** writes FormPortal's `dev.json` for the app so the installed app loads the extension live, lists the installed Form apps and opens them.
- **Package and Sign:** the kit's deterministic `.formpkg` with SHA-256 and size, a byte-for-byte reproducibility check, Ed25519 publisher keys with an optional passphrase, signing and verification the way FormPortal checks it.
- **Publish:** the extensions index entry, a submission folder for formai.studio, and Send to FormPortal.
- **Library:** import and inspect any `.formpkg` safely, compare two builds, and an Examples shelf of the first-party extensions.
- **Docs:** the manual, the contract, the SDK reference and each app's extension API page in the window.
- **Agents:** the `formext` command line and an MCP server with 26 tools over the same engine, wired for Claude Code, Codex and Cursor, with the `formext-harness` and `formext-skillset` skills.
- **SDK:** `@formai/ext` 0.1.0 in `sdk/`.
- **Desktop and demo:** a Tauri 2 shell with the family splash, and an offline browser demo of the real interface in `demo/`.
