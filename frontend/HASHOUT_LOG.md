# HASHOUT_LOG · frontend · form.ext

Living log for the interface: the shell, the shared styles and the build files. Source files stay comment-free; what they would have said lives here. Each pane keeps its own `src/panes/<name>/HASHOUT_LOG.md`.

Current build version: v0.10.0
Last updated: 2026-11-20 · v0.10.0 every FormVis token name resolves, names only (#fv-names), and the browser demo claims no window key (#window-key). Before: v0.9.0 the shared panel at module 2.2.1 (#panel-221). Before: v0.8.0 the version only. Before: v0.7.0 the shared panel at module 2.2.0 and Antigravity as the fourth agent tab (#panel-four). Before: v0.6.0 the Form family's shared terminal panel and its question for outside agents (#family-panel). Before: v0.5.0 the window key, the question for outside agents and AMOLED Black (#window-key, #agent-consent, #amoled). Before: v0.4.1 the demo's `engine/kit.ts` refuses an `entry.ui` ending in `/` (`demo/HASHOUT_LOG.md`). Before: v0.4.0 the host source row in the Studio and Open pull request in Publish (`panes/studio/HASHOUT_LOG.md#source`, `panes/publish/HASHOUT_LOG.md#pull-request`). Before: v0.3.1 the version only. Before: v0.3.0 the demo opens in the app (#in-app-demo). Before: v0.2.1 the README's screenshots and the community files

---

## Org-navi-map

```
frontend/
├── index.html            static window skeleton, critical style, pre-paint theme boot
├── vite.config.ts        port 5640, host false, /api proxied (with WebSocket) to 127.0.0.1:8640
├── public/               favicon art, Inter and JetBrains Mono woff2
└── src/
    ├── main.ts           imports the four style sheets, then boot()
    ├── styles/
    │   ├── tokens.css     FormPortal's Studio Dark tokens plus the form.ext block at the end
    │   ├── base.css       fonts, reset, scrollbars, small utilities
    │   ├── components.css buttons, fields, checks, switches, lists, tabs, chips, cards, empty states, pane head and body, tables, notices
    │   └── shell.css      the window grid, top bar, sidebar, status bar, dialog, palette, toasts
    ├── shell/
    │   ├── index.ts       the public surface panes import from ('../../shell')
    │   ├── types.ts       PaneDef, ShellContext, ProjectRef (the plan's interfaces, unchanged)
    │   ├── shell.ts       pane discovery, layout, openPane, built-in commands, boot
    │   ├── api.ts         fetch wrapper (ctx.api)
    │   ├── events.ts      /api/live WebSocket with reconnect, local emitter (ctx.events)
    │   ├── project.ts     the open project (ctx.project)
    │   ├── dialog.ts      confirm and form dialogs (ctx.dialog)
    │   ├── toast.ts       ctx.notify
    │   ├── commands.ts    command registry and key bindings (ctx.commands)
    │   ├── palette.ts     command palette and quick pick
    │   ├── theme.ts       dark and light, extension theme tokens
    │   ├── icons.ts       the inline currentColor icon set and the brand mark
    │   ├── products.ts    the thirteen product ids, names and glyphs
    │   ├── dom.ts         esc, h, qs, key labels
    │   ├── storage.ts     guarded localStorage
    │   ├── browser-menu.ts the family's rule for the browser's right-click menu (#browser-menu)
    │   └── version.ts     VERSION
    ├── sim/              the simulated hosts of the twelve apps for Preview (notes: panes/preview/HASHOUT_LOG.md)
    ├── demo/             the in-app demo and the browser demo's page engine (see #in-app-demo)
    └── panes/<name>/     one folder per pane, owned by its module
```

Module notes: `panes/home` and `panes/new` in `panes/new/HASHOUT_LOG.md`; `panes/run` and `panes/publish` in `panes/run/HASHOUT_LOG.md`; `panes/docs/HASHOUT_LOG.md` also covers `docs/`, `.docs/wiki/` and `sdk/`; `panes/preview/HASHOUT_LOG.md` covers `src/sim/`. The CodeMirror 6 and Lezer packages the Edit pane bundles are pinned in `package.json` (exact versions) and listed in `NOTICE.md`.

---

## v0.16.2 · Vite 8.3.8 {#vite-8-3-8}
- refers-to: package.json · package-lock.json
- kind: decision

GHSA-p4f5-76q4-ffq7 (critical, Vite 8.3.0 to 8.3.6) lets a development server that is open to the network run foreign code. This one never is (`server.host` is false), and Vite does not ship in the app, so nobody was at risk. Pinned exactly; the lock file is npm's own and moves nothing but Vite and its bundler.

## v0.16.2 · one place that knows what is unsaved, and the desktop window asks before it closes {#unsaved}
- refers-to: src/shell/unsaved.ts (new) · src/shell/close-guard.ts (new) · src/shell/shell.ts :: boot · src/shell/native-menu.ts · src/demo/commands.ts :: settled · src/panes/studio/HASHOUT_LOG.md#disk-first · ../src-tauri/HASHOUT_LOG.md#close-guard
- kind: decision
- logged: v0.16.2 · 2026-12-25 EST

- The Studio's buffers were private to it. It now hands `unsaved.ts` two functions, `list` and `save`, for one project or for all; everything else asks there.
- `settleUnsaved(project, sentence)` stands before everything that packs the project: Build Package and Reproduce (`panes/package`), Install with FormPortal (`panes/run`), Prepare Submission, Submit to Registry and Open pull request (`panes/publish`). They read the saved files and used to do so silently while the editor held newer ones. A conflict with the disk found while saving stops the step. Sign and Send to FormPortal work on a finished package and do not ask; Run in App loads the folder live and does not either.
- `beforeunload` does not run when a native window closes, so unsaved files were lost. `close-guard.ts` listens for the shell's `formext-close-requested` and answers after `settleClose`: save all and close, discard, or stay. The shell holds the close only while `holdClose(true)` stands, so with nothing unsaved the window closes at once and a page that hangs cannot keep it open.
- The macOS app menu's Quit is a plain item with the system item's name and shortcut (`app-quit`): the system's own ends the app without a close request. The shell handles it, not the page.
- Switching the demo on or off saved only the open project's files and then said that some could not be saved; it saves every project's now.

## v0.16.1 · right-click does not open the browser's menu {#browser-menu}
- refers-to: src/shell/browser-menu.ts (new) · src/main.ts · public/splash.html · ../contract/host/host-bridge.ts :: mount
- kind: decision
- logged: v0.16.1 · 2026-12-23 EST

- The window is a web page, so a right-click opened the web view's own menu (Back, Refresh, Save as, Print). `browser-menu.ts` is the family's file, the same bytes in every app: one listener on `document`, bubble phase, that touches no element.
- The menu stays only where text is typed. `closest("input")` alone would also keep it on sliders, checkboxes and colour swatches, so the types that take no typing are named and left out.
- The terminal keeps it: xterm moves its text box under the pointer on a right-click, so the menu there is Cut, Copy and Paste.
- Android is skipped: a long press selects text there and no browser menu exists.
- The splash has no script of ours to import from, so it carries one line of its own.
- The browser demo (`data-demo="page"`) shares `main.ts` but runs in a visitor's browser, so it does not call it. The in-app demo does.
- This file cannot cover an extension's frame in Preview: the contract mounts it with `sandbox="allow-scripts"`, so its origin is opaque and the page cannot reach its document. That isolation stays. The desktop shell puts the same rule in every frame (`../src-tauri/HASHOUT_LOG.md#browser-menu`).

## v0.16.0 · the family pass: gear, menus by keyboard, lists, Preferences, the tour and the side panel {#family-pass}
- refers-to: src/shell/icons.ts :: settings · src/shell/menubar.ts :: key, altUp, openByKey, leave · src/shell/dropdown.ts, side-seam.ts, src/dock-tour.ts (new) · src/shell/settings.ts · src/panes/studio/zones.ts :: syncTerminal · src/dock-adapter.ts :: strings.tourClose · index.html (boot script, `.fx-seam`) · src/styles/seam.css, dropdown.css (new), settings.css, shell.css · ../src-tauri/src/window_store.rs (new), main.rs, build.rs, capabilities/default.json
- kind: feature
- logged: v0.16.0 · 2026-12-21 EST

- The gear is FormDeck's path, on every opener; the openers carry `data-prefs-open` and say whether Preferences is open.
- The menu bar took no keys but Escape. It now takes lone Alt, Alt with a letter, F10, arrows, Home, End, letters, Enter, Escape and Tab as FormVis does. A menu opens on press, 4 px under its button, and keeps inside the window's right edge. Shortcuts read Ctrl+Shift+L, not CtrlShiftL.
- Every `<select>` shows the app's own list; the select stays the truth and fires `change`. One shared panel serves them all. Search shows from 15 options.
- Preferences: the tab highlight no longer walks through every tab after a click (700 ms mute), the last card becomes current at the end, the wire is drawn once a frame, the tabs take arrows, Home and End, Tab stays inside, the window moves by its head and remembers where (`formext.prefs.spot`), and from 560 to 900 px the tabs are icons.
- The dock is hosted by the Studio, so its module always answers that the tour was seen and it never showed by itself. `dock-tour.ts` keeps `formext.dockTour` and starts it on the first opening of the Terminal tab; the flag is set when it starts. Not in the demo, on Android, or while the window is still loading. No file in `src/dock/` changed.
- The thin `.fx-edge` handle became the family's seam: drag 180 to 420 px, double-click for 232, arrow keys, and an arrow tab that folds the panel to its icons. The panel's labels used to go below 205 px of width; they now go only in the fold.
- The engine takes a random port, and localStorage belongs to a port, so theme, widths and the tour's flag were lost at every start of the desktop app. `window_store.rs` (FormPath's) keeps a copy in the app's config folder and puts it back before any page script. The window key is not in localStorage.

## v0.15.0 · the titlebar, providers and the Assistant, the agent dock and Android {#android-suite}
- refers-to: index.html (boot script, titlebar row, window buttons, resize edges, Assistant panel) · src/shell/titlebar.ts, providers.ts, android.ts (new) · src/shell/shell.ts :: registerBuiltins, boot · src/shell/settings.ts :: SECTIONS, rowHtml, getPath, onInput · src/shell/menus.ts · src/dock-adapter.ts · src/dock-termux.ts (new) · src/panes/run/index.ts · src/panes/studio/zones.ts · src/styles/shell.css, settings.css, tokens.css
- kind: feature (sprint contracts C2, C3, C4, C5)
- logged: v0.15.0 · 2026-12-15 EST

- Titlebar (C4): the header was already one row with the menus; on Linux and Windows it gains the app icon at the start and minimise, maximise or restore and close at the end, all in `index.html` and shown by `has-own-titlebar`, which the boot script sets from `window.__FORMEXT_TITLEBAR` before the first paint (no flash). Resize edges are fixed strips at `--z-window-edge`, shown on Linux only (Windows keeps its own resize border without decorations). Dragging and double-click to maximise come from `data-tauri-drag-region` on the header. Preferences, General, Window holds "Use the desktop's titlebar" on Linux. On macOS a failed native menu now says so and keeps the in-window menu bar hidden: no menu bar is drawn in a window on macOS.
- Providers and the Assistant (C2): a `providers` row kind in Preferences mounts `ProvidersGroup` in a Providers section; it talks only to `/api/providers`, so the settings queue never carries a key or an address. The Assistant is a fixed panel in `index.html` (hidden, `--z-assistant`), opened by the `assistant.toggle` command (View, Assistant, Mod+Shift+A); it hands the command list to the model as tools and runs what the model asks for through `commands.run`, so every action is one the menus offer. The demo commands and the Assistant itself are left out of its tools.
- Agent dock (C3): OpenCode and Ollama are extra kinds of the shared dock 2.3.1 (its files unchanged), labelled from the status answer's `label`; the `grok` string reads Grok Build. Install commands for all seven are registered in the Studio.
- Android (C5): `android.ts` holds the bridge calls (each one a token answered through `__formextAndroidDone`) and the form-factor classes `fx-form-desktop`, `fx-form-tablet`, `fx-form-phone` and `fx-form-keyboard`, set first by the boot script from `__FORM_PLATFORM__` and again on the `form-platform` event. Tablet and phone take the next control size up from the existing tokens; the menu bar row stays on every form factor, with or without a keyboard (contract C4 as revised), and scrolls sideways when the window is too narrow for it; phone drops the sidebar to one column. The dock on Android has only the Termux agents tab, listing what Termux reports. The Run pane opens host apps and sends packages through the bridge; a `.formpkg` shared to form.ext is imported as a new project.

## The pane contract {#panes}
- refers-to: src/shell/shell.ts :: discover, buildLayout, openPane
- kind: interface
- logged: v0.1.0 · 2026-11-07

A pane is `src/panes/<name>/index.ts` exporting `export const pane: PaneDef` and importing its own `<name>.css`. The shell finds every pane with `import.meta.glob('../panes/*/index.ts', { eager: true })`, sorts them by group (make, ship, learn; no group means make) then `order`, and builds the sidebar and one `section.fx-pane[data-pane=id]` per pane before the window is shown. A pane mounts the first time it is opened; its container is absolutely filling the main area (`.fx-pane`, `overflow: auto`), so a pane that wants its own scrolling uses `.pane-fill` with a `.pane-head` and a `.pane-body`. `mount` may return a cleanup function. A pane that throws in `mount` shows an error state in its own container; the rest of the window keeps working.

`icon` is a name from `icons.ts` (`home`, `new`, `edit`, `preview`, `checklist`, `run`, `package`, `publish`, `docs`, `library` and the rest) or a whole `<svg>` string. The suggested ids and orders: home 0, new 10, edit 20, preview 30, check 40, library 50 (make); run 10, package 20, publish 30 (ship); docs 10 (learn).

The window stays hidden (`#app` visibility) until the first pane has mounted and the last open project has been restored (at most 1.5 s, then the next frame), so the first paint is the final layout: the project button, the status bar path and each pane's project-dependent parts are filled before anything shows. A `.pane-fill > .pane-head` never shrinks (`flex: none`), so a pane body whose content grows cannot squeeze its head, and the engine status item keeps a minimum width so its label change does not move the items beside it (v0.1.0 integration, measured CLS 0 under 4x CPU). The selected pane is in the hash (`#/edit`) and in localStorage, so a reload comes back to it.

---

## ShellContext in practice {#ctx}
- refers-to: src/shell/types.ts · api.ts · events.ts · project.ts · dialog.ts · commands.ts
- kind: interface
- logged: v0.1.0 · 2026-11-07

- `ctx.api.get('/api/projects')`: paths may start with `/api/`, with `/` (prefixed with `/api`) or be bare. JSON bodies are sent as JSON; `FormData`, `Blob`, `ArrayBuffer` and typed arrays go raw, strings as text. Answers: JSON parsed, text types as a string, anything else as an `ArrayBuffer`. A failure throws `ApiError` (`status`, `detail`, and a `message` taken from FastAPI's `detail`); status 0 means the engine is not reachable.
- `ctx.events.on(name, cb)` hears the engine's `/api/live` messages (`{ name, data }`) and the shell's own: `live.status` `{ connected }`, `shell.project` (the ProjectRef or null), `shell.theme` `{ mode, tokens }`, `pane.open` `{ id, args }` (sent every time `openPane` runs, after the pane has mounted). `'*'` hears everything as `{ name, data }`. It returns the unsubscribe function.
- `ctx.openPane(id, args)`: shows the pane, mounting it first if needed, then emits `pane.open`. The event comes after `mount`, so a pane that subscribes inside `mount` hears the call that mounted it too; `lastArgs(id)` from the shell's index gives the last arguments at any time.
- `ctx.project`: `open(id)` reads `GET /api/projects/{id}` and tells every `onChange` subscriber; the last project reopens after a reload. An engine `project.changed` for the open project re-reads it and tells subscribers only when the name, product, folder or manifest changed (so editing a source file does not re-render panes); `project.deleted` closes it. `chooseProject()` (shell index) opens the project picker the top bar uses.
- `ctx.dialog.confirm(title, body, ok)`: a button label starting with Delete, Remove, Discard, Overwrite or Replace is drawn as a danger button. `ctx.dialog.form(title, html)`: the HTML is placed inside the dialog's `<form>`; it resolves with its `FormData` on OK (after the browser's own validity check, so `required` and `pattern` work) or `null`. An element with `data-ok="Create"` names the OK button; any element with `data-wide` widens the dialog. Dialogs queue.
- `ctx.commands.register({ id, title, keys, run })`: listed in the palette (Ctrl or Cmd+K, also Ctrl+Shift+P); `keys` like `Mod+S`, `Mod+Shift+B` or `F5` (Mod is Cmd on macOS, Ctrl elsewhere); keys without a modifier do not fire while typing in a field or a CodeMirror editor. Registering the same id again replaces it. A rejected or thrown `run` becomes an error toast. Built in: Mod+1 to Mod+9 go to the panes in sidebar order, Mod+O opens a project, Mod+Shift+L switches the theme.
- `ctx.notify(message, level)`: toasts at the bottom right, four at most, errors stay 8 s.

Beyond the context, `src/shell/index.ts` exports `icon`, `appIcon(product, large?)`, `PRODUCTS`, `HOSTS` (the twelve host apps), `productName`, `esc`, `h`, `theme` (`mode()`, `tokens()` as the contract's flat extension tokens, `set`, `toggle`), `palette.pick(items, placeholder)` (a quick pick that resolves with the chosen id or null), `storage`, `lastArgs` and `VERSION`. `window.formextShell` carries the same for scripts and the demo.

---

## Styles {#styles}
- refers-to: src/styles/*
- kind: decision
- logged: v0.1.0 · 2026-11-07

`tokens.css` is a copy of FormPortal's `design/tokens.css` (the family's Studio Dark vocabulary, light theme under `[data-theme="light"]`) with one block added at the end: form.ext's hue `--hue-ext` `#4f6bff` (indigo, the farthest free colour from every hue in FormPortal's `app-hues.json`), the family gradient, the shell sizes, status colours (`--success`, `--warning`, `--info`, `--error`) and the layer aliases `--z-pane`, `--z-shell`, `--z-menu`, `--z-dialog-scrim`, `--z-dialog`, `--z-palette`, `--z-toasts`, `--z-tip`. Every `z-index` in the interface uses one of these tokens. `[data-product="<id>"]` sets `--hue` for each of the thirteen products, which `.app-icon` and `.chip.hue` use.

Components are plain classes: `.btn` (`.primary`, `.danger`, `.ghost`, `.sm`, `.lg`, `.icon`), `.field` with `.input`, `.select`, `.textarea` (`.code`), `.check`, `.switch`, `.list` and `.list-row` (`.interactive`, `aria-selected`), `.tabs` and `.tab` (`aria-selected`), `.chip` (`.accent`, `.success`, `.warning`, `.error`, `.info`, `.hue`), `.card`, `.grid-cards`, `.empty`, `.pane-head`, `.pane-body`, `.pane-fill`, `.toolbar`, `.section` and `.section-title`, `.kbd`, `.badge`, `.table`, `.code-block`, `.notice`, `.spinner`, `.split`.

---

## Theme boot {#theme}
- refers-to: index.html :: inline script · src/shell/theme.ts
- kind: decision
- logged: v0.1.0 · 2026-11-07

Studio Dark is the default whatever the system says; the light theme is the top bar's toggle. The choice is `localStorage['formext.theme']`, read by the inline script before any style sheet, which sets `data-theme` and `color-scheme` on the root, and the critical style paints the matching ground (`#111111` or `#ecebe6`), so a reload never flashes the other theme or white.

## AMOLED Black {#amoled}
- refers-to: index.html :: inline script and critical style · src/styles/tokens.css :: `:root[data-theme="amoled"]`, `:root[data-oled]` · src/shell/theme.ts · src/shell/settings.ts :: themes row · src/styles/settings.css :: `.pf-swatch.ob` · src/shell/shell.ts :: renderTheme · src/styles/shell.css :: `.fx-dialog` · src/panes/home/home.css :: `.home-start`
- kind: decision
- logged: unreleased

The family's true-black theme for OLED screens, id `amoled`, label "AMOLED Black", the third swatch in Preferences, Interface, Theme. form.ext is not on the formvis theme system: its picker is two swatches and `ThemeMode`, its tokens are `--bg-*`, `--border-*`, `--text-*` with the shell names (`--ground`, `--pane`, `--float`, `--ink`, `--edge`) derived from them, so the profile is a `:root[data-theme="amoled"]` block of the family table's values in those names (`--bg-primary` and `--bg-secondary` `#000000`, `--bg-tertiary` `#141414`, borders `#262626` and `#3a3a3a`, text `#ededed`, `#a6a6a6`, `#858585`). The accent stays form.ext's orange. `theme.ts` keeps an `OLED` table and sets `data-oled` on the root for an oled mode, touching it only when it changes; `color-scheme` is dark for it. The toggle in the top bar stays light or dark (from AMOLED it goes to light); its icon is now replaced only when it changes, because the switch between two dark modes rebuilt the button's SVG.

Pre-paint: the inline script accepts `amoled`, has its own `OLED` table and sets `data-oled` beside `data-theme`; the critical style paints `html[data-oled]` black. The same style now hides the body-level overlays (`.fx-scrim`, `.fx-dialog`, `.fx-palette`) until `app-ready`: from the dev server their markup showed unstyled for the first frame (the palette's search icon as a white ring across the window, the dialog buttons) before the CSS arrived. That predates AMOLED, but it was the only non-black on the first frame.

`:root[data-oled]` carries the true-black exceptions, on the flag and not the theme id: hover and soft dividers at 10% and 12% white, and the three hard-coded near-blacks found by measuring (every element over 12,000 px2 with a fill that was not black, on Home and in the Studio): `--main` (`#050505`, the window and Studio ground), `--bar` (`#0c0c0c`, title bar, status bar and the Studio panels) and `--terminal` (`#0c0f10`). Two rules hang on it outside the tokens: the Home start card's blue gradient and the dialogs (`.fx-dialog`, so the consent dialog too) are black, with their borders. Left as they are: fields (`#141414`, by the spec) and the Home demo art (an illustration).

Checked against the Vite dev server and an engine from source, headless Chrome 1440 by 900, 4x CPU throttle, 150 ms and 1.6 Mbit/s, cache off: cold load and hard reload with `amoled` saved, every frame from navigation to ready (about 30 each, ready at 37 to 47 s) black at the window's corners and centre and at the corners and centre of each large surface (no sample non-black where the settled window is black; samples that land on text are counted apart). Live switch Studio Dark to AMOLED Black and back: 3309 elements with the same identity, no node added or removed, no box moved. The consent dialog under AMOLED: black with a `#3a3a3a` border, text `#ededed` and `#a6a6a6`, Deny refused the call.

---

## Fonts {#fonts}
- refers-to: public/fonts · src/styles/base.css
- kind: decision
- logged: v0.1.0 · 2026-11-07

Inter (400, 500, 600) and JetBrains Mono (400, 500) latin woff2 are copied from `@fontsource` into `public/fonts` and declared with `font-display: block`; the Inter files and JetBrains Mono 400 (the code font of Docs, Check and Edit) are preloaded, so text never reflows when the font arrives (without the mono preload Docs measured CLS 0.0013 as table columns widened). Both are OFL-1.1.

---

## README screenshots and icon {#readme-shots}

- refers-to: README.md · assets/*.webp · assets/app-icon
- kind: decision
- logged: v0.2.0 · 2026-11-08

The README's screenshots predated the redesign, the Terminal and the Home button. They are now taken from the running interface and engine (`./formext`, with the first-party `.formpkg` files from `demo/packs` imported into a separate data folder) with Playwright at 1440 by 900 and device scale 2, saved as WebP quality 85 in `assets/`: Home in dark and light, New, the Studio editor, Check, Preview with the simulated FormLit, Package and Sign, the Terminal (Mod+J) and Preferences. The old PNGs, including Run, Library, Docs and Publish, which need FormPortal or the registry to show anything real, are removed and those two features are described in text. The header icon was already the owner's new art (`assets/app-icon`, the same pixels as the design files); the `<picture>` now has one dark source with the light icon as the fallback.

---

## Home control {#home}

- refers-to: index.html · src/shell/shell.ts · src/shell/menus.ts · src/styles/shell.css
- kind: decision
- logged: v0.2.0 · 2026-11-08

The sidebar shows only on the start pages, so inside the Studio there was no way back except the File menu. The family answers with three: the app name in the title row, a Home button first in the right-hand group, and File, Home with Mod+Shift+H. All three run one command, `shell.home`, so the macOS menu bar, the in-window menus, the buttons and the shortcut cannot disagree. Both buttons exist in `index.html` at their final size (the name already had its box, the button is one of the 28 px `.fx-tb-r` cells), and script only paints the icon and sets `aria-current` on Start, so nothing is added after first paint and nothing shifts.

## Family redesign: title row, start-only sidebar, menus, Preferences {#redesign}
- refers-to: index.html · src/shell/shell.ts · src/shell/menus.ts · src/shell/native-menu.ts · src/shell/menubar.ts · src/shell/settings.ts · src/styles/shell.css · src/styles/settings.css
- kind: decision
- logged: v0.2.0 · 2026-11-08

The window follows the approved fourth-pass design (`/home/claude/design/formext`). The family sidebar (Home, Recent, Registry, Learn, Docs; Preferences and Help at the foot; 49 px rail through the edge handle, key `formext.rail`) shows only on the start pages, so every pane declares `view`: `start`, `studio` or `part`. The root carries `data-layout` and `data-rail`, set by the boot script in `index.html` before the first paint, so a reload never shows the other layout. The top row is 38 px (`--title-h`): menus on the left where they are in the window, the open project (macOS only, where the menus are the system's), the app name and three 28 px buttons. The ground is #0a0a0a and the panels use the kit palette tokens (`--main`, `--bar`, `--raise`); the primary button is white in dark and ink in light, and orange stays the accent.

Menus come from one list (`menus.ts`, the groupings of PRESENT.md) used twice: `native-menu.ts` builds the macOS menu bar with `@tauri-apps/api/menu` (app menu first; system Undo, Copy and the rest are predefined items, so `text_edit` is not needed), and `menubar.ts` draws the same list in the title row elsewhere. `has-native-menus` and `has-overlay-titlebar` are set by the boot script when Tauri runs on a Mac, so the in-window menus never flash before the native ones. Preferences (`settings.ts`) is FormVis's SettingsDialog in form.ext's tokens: rail with wire and port, foldable cards, Done; one `GET /api/settings` at boot and a debounced `PUT` per change; `settings.changed` carries the result (editor font size is the `--edit-font` variable, tab size and wrapping reach the editor for files opened afterwards). The Layout row of the mock (hide the inspector) is not built: the inspector is a tab strip, not a toggled column.

Part panes keep their own query helper but it falls back to `document.querySelector`, since their pieces move out of their root into the Studio's zones; class names are pane-unique. Receiving zones carry the old pane class (`pv-pane`, `check-pane`) so the pane stylesheets still apply.

## The demo opens in the app {#in-app-demo}
- refers-to: src/demo/mode.ts · src/demo/commands.ts · src/demo/inapp.ts · src/demo/transport.ts · src/demo/downloads.ts · src/demo/engine/ · src/main.ts · src/shell/api.ts · src/shell/storage.ts · src/shell/events.ts · src/shell/menus.ts · src/panes/home/ · index.html · ../scripts/demo-media.mjs
- kind: decision
- logged: v0.3.0 · 2026-11-09

The family rule is that every demo opens from inside the app. form.ext's demo is not a document but the studio in a prepared state (Golden Hour, Mail Merge and Rating Desk, a publisher key, a simulated FormPortal folder), so opening it puts the real window into a demo mode that cannot reach the user's data. The browser demo already had the engine for that: a TypeScript port of every route over a virtual disk. It moved from `demo/src/engine/` to `src/demo/engine/` unchanged except for import paths and one line in `seed.ts` (the sample project id is stored through `storage`), and the request path moved to `src/demo/transport.ts`; `demo/src/api.ts` now re-exports the shell's `ApiError` and the shared transport, so both demos run the same code and `instanceof ApiError` holds in each.

How it switches: Open Demo (Home, Demos; Help, Demo: The Studio with Sample Projects; the palette command `demo.studio`) asks first, offers Save All when the Studio's `beforeunload` guard reports unsaved files (the guard is asked with a synthetic cancelable event, so the Studio needs no new export), clears `formext.demo.*`, sets `sessionStorage['formext.demo'] = 'studio'` and reloads on `#/home`. A reload rather than an in-place swap means no pane keeps a real project's buffers, terminals or sockets. The boot script in `index.html` turns the flag into `data-demo="studio"` before the first paint; `main.ts` then imports `src/demo/inapp.ts` (its own chunk, so the normal window does not load the engine port), which installs a transport into `shell/api.ts` (`useTransport`: every `request` and `apiUrl` goes to the page engine, never to `fetch`), fetches the thirteen registry packages from `public/demos/studio/`, seeds the sample disk and only then boots the shell. `events.connect()` opens no `/api/live` socket in demo mode, the Terminal and Chat routes answer 404 from the page engine, so no shell starts, and the health answer reads "demo in this window" in the status bar. Measured: zero engine requests and zero files written under the engine's data folder during a demo session.

Storage: `storage.ts` maps every `formext.*` key except the theme and the rail width to `formext.demo.*` while in demo mode, and the boot script reads `formext.demo.pane`, so the last project, the last pane, open tabs and pane filters of the user are never overwritten and the layout is right on first paint. The page engine's disk is `formext.demo.disk`, inside the same prefix, so Leave the Demo (the Demo button in the title bar, Help, Leave the Demo, or Home's Leave Demo) removes it all with one sweep, drops the flag and reloads into the user's own projects. The flag lives in sessionStorage, so quitting the app also ends the demo. Not covered: the contract kit's host bridge keeps Preview grants and extension storage in its own `localStorage` keys (`formext.store.<id>`), which the kit owns and this repository does not edit; a demo preview of Golden Hour shares that sandbox store with a real preview of an extension with the same id.

No layout shift: the Demo button sits in `.fx-tb-r` in `index.html` at its final size and is shown by `:root[data-demo="studio"]`; the Home Demos card has both button sets in its first markup and CSS picks one. The browser demo build sets `data-demo="page"`, which hides Home's Demos section and makes `demo.studio` its existing Start Over. The registry packages ship as files written by `node scripts/demo-media.mjs` from `demo/packs/packages.js` (13 packages, 207,997 bytes). The MCP server has no window channel, so no MCP tool opens the demo; agents use the palette command in the window.

## The window key {#window-key}

- refers-to: src/shell/window-key.ts · src/shell/api.ts · src/main.ts · src/panes/studio/terminal.ts · src/panes/studio/chat.ts
- kind: decision
- logged: unreleased

The engine refuses every POST, PUT, PATCH and DELETE without the header `X-Formext-Window-Key` (backend `HASHOUT_LOG.md#window-key`). `main.ts` starts `loadWindowKey()` beside `boot()` (never in the demo, which has no engine: not in the in-app demo, and not in the browser demo, `data-demo="page"`, where the claim was a fetch of `file:///api/window/key` that the console showed as an error until v0.10.0): the desktop shell's `window.__FORMEXT_WINDOW_KEY` first, read once and deleted; otherwise the key this tab kept in `sessionStorage` (`formext.window-key`); otherwise the one-time `POST /api/window/key`, which only a source run (no shell) offers. `request()` in `api.ts`, the one helper every pane uses, waits for that and sends the header on every call; after a 403 on a write in a source run it claims once more and retries once, which recovers when the engine was restarted (a new engine has a new key and an unclaimed bootstrap). A second tab of a source run gets no key and its writes are refused: one window per engine launch.

Sockets: the terminal stream and the Chat stream send `windowHello()` (`{"type": "window", "key"}`) as their first message on open; the engine closes them with 4403 otherwise. `/api/live` carries only events and stays as it was. There are no other raw `fetch`, XHR, `sendBeacon` or `EventSource` calls outside `api.ts` and the demo (whose `demo/inapp.ts` reads its own static files). Nothing is drawn, so nothing moves.

Checked in headless Chrome against Vite and a running engine: the page boots (Home), claims the key once, `PUT /api/settings` and a terminal from the page succeed with the header, the terminal socket echoes a command after the hello, a reload writes with the stored key and claims nothing, and after the engine restarts the first write is refused, reclaimed and retried. Not checked: the packaged window (no shell build here).

## FormVis token names, names only {#fv-names}

- refers-to: src/styles/tokens.css
- kind: decision
- logged: v0.10.0 · 2026-11-20

form.ext keeps its own palette and its three themes, and every token name of FormVis's token file (`frontend/src/styles/tokens.css` at FormVis `origin/main`, 154 names) now resolves here, so a stylesheet or a shared module written in FormVis's names works in form.ext unchanged. 54 of those names were already defined and keep form.ext's values, the z-index values included (`--z-raised` 100, `--z-chrome` 300, `--z-overlay` 600, `--z-toast` 800 and the rest of the site scale). The other 100 are one block after the form.ext block, each defined from a form.ext token where one means the same thing, otherwise with FormVis Studio Dark's value: `--bg-node` and `--surface-2` from `--raise`, `--canvas-bg` from `--main`, `--cta-bg`, `--cta-text` and `--text-on-cta` from the primary button's `--pri-bg` and `--pri-ink`, `--cta-bg-hover` with the primary button's own hover mix, `--transition-fast`, `--transition-normal` and `--ease-glass` from `--dur-fast`, `--dur` and `--ease-out`, `--space-8` from `--sp-6`, `--ok` from `--success`, `--warn` from `--warning`, `--danger` from `--error`, `--z-under` from `--z-behind`, `--z-modal` and `--z-settings` from `--z-dialog`, `--z-context` from `--z-menu`, and `--cv-titlebar-h`, `--cv-status-h`, `--cv-rail-w`, `--cv-row-h` from `--title-h`, `--statusbar-h`, `--sidebar-rail-w`, `--row`. FormVis's derived names (`--surface-*`, `--line-*`, `--accent-soft` and its kin, `--glass-*`) keep FormVis's expressions, which read form.ext's own `--bg-*`, `--border-*`, `--text-*` and accent, so they follow every theme. `--fs-16` and `--fs-18` are pixels, because this root's `rem` is 13px. FormVis's light-theme values of `--group-head`, `--line-0` and `--surface-raised` and its true-black values of `--surface-1` and `--line-0` sit under `[data-theme="light"]` and `[data-oled]`. No existing name was given another value and no rule was changed; nothing in form.ext reads the new names yet (the `--ok`, `--warn` and `--danger` in `src/sim/apps/` are keys of the simulated apps' own token maps, not reads of this root).

Checked: the browser demo built from the tip before and after, opened from `file://` at 1440 by 900 in Studio Dark, light and AMOLED Black on Home, the Studio with Golden Hour and Docs: the resolved value of all 344 names on the root was dumped in each theme; the 244 that resolved before are unchanged and the 100 new ones resolve. In the first run the nine screenshots were the same bytes; in two more runs eight were, and the AMOLED Studio differed in 379 pixels, the bracket highlight of CodeMirror's first and last line, which the same build without the change also drew in its first run (its timing, not a token).

## Home side panel and About {#home-about}

- refers-to: src/shell/shell.ts :: side brand · src/shell/settings.ts :: About
- kind: decision
- logged: v0.14.0 · 2026-12-11

The start layout's side panel already opens with the family header FormDeck has: the form.ext mark (`appArt('formext')`), the name and "by nodemode.ai", so it is unchanged. The About dialog already says the version from `version.ts`; Preferences, About now starts with "form.ext [version] by nodemode.ai." from the same constant.

## Interface size {#ui-scale}

- refers-to: src/shell/ui-scale.ts · src/main.ts · src/shell/shell.ts :: registerBuiltins, boot · src/shell/menus.ts · src/shell/settings.ts :: scale row · src/styles/settings.css · ../src-tauri/HASHOUT_LOG.md#ui-scale
- kind: decision
- logged: v0.14.0 · 2026-12-11

`ui-scale.ts` is the family's file, unchanged (`formai.uiScale` in storage). `bootScale()` runs first in `main.ts`, before the shell is built, so in a browser the CSS zoom is in place before the window is revealed; in the desktop app the shell has already set the page zoom. `syncScale()` at boot copies the desktop app's saved value into storage. Preferences, Interface, "Interface size": a select with 75, 90, 100, 110, 125 and 150 % and Custom, and beside it a number box from 50 to 200 that applies on change (Enter or leaving the box); both are always there, so nothing appears or shifts, and both follow a change made from the menu or the keys (`formai:ui-scale`). The View menu and the palette have Zoom In, Zoom Out and Actual Size (`view.zoom-*`, shown as Mod+=, Mod+- and Mod+0); the keys go through `scaleChord` in a capture listener that marks the event handled, so the command table does not run them twice. Nothing in form.ext used those chords (the code editor and the Preview frame have no zoom of their own). form.ext had no zoom or size setting before, so there is nothing to carry over. The window has no translation tables; the new words are English like the rest.

Checked in headless Chrome against the built interface: 75 % and 150 % from storage give the zoom, the select and the box at those values, Mod+= goes to 110 % and Mod+0 back to 100 %. In a browser tab the page at 75 % fills three quarters of the viewport and at 150 % runs past it, the family's known limit of CSS zoom with viewport units; the desktop app uses the web view's zoom instead.

## 26 themes, FORM-DARK and the accent {#family-themes}

- refers-to: src/styles/themes.css · src/shell/themes.ts · src/shell/theme.ts · index.html :: inline script · src/styles/tokens.css · src/shell/settings.ts :: themes row · src/styles/settings.css · src/shell/storage.ts
- kind: decision
- logged: v0.14.0 · 2026-12-11

The window offers the family's 26 themes, six light. form.ext's own three are the family's Studio Dark, Light and AMOLED Black under their old ids (`dark`, `light`, `amoled`), so a saved choice still means the same thing; the other 23 come from the family set with ids as there. `themes.css` holds one `:root[data-theme]` block each, the family variables mapped onto form.ext's (`--bg-*`, `--border-*`, `--text-*` as they are, `--bg-node` to `--raise`, `--canvas-bg` to `--main`, `--bar` from `--bg-primary`); `themes.ts` lists id, label, light, oled and the swatch colours. Every rule that meant "the light theme" now hangs on `data-tone="light"`, which the boot script and `setTheme` set for any light theme; `data-oled` is set for AMOLED Black and FORM-DARK, and under it `--raise` and `--float` are black too, so menus and raised surfaces are true black.

New users (no `formext.*` key in storage) start on FORM-DARK with the accent #4f6bff, the app's hue, and the boot script saves both at once, so the keys the first session writes do not make the next start look like an older user's. Anyone who already used form.ext keeps what they had: a saved theme stays, a window with keys but no saved theme stays on Studio Dark, and with no saved accent the old orange #f97316 stays. Nothing is migrated or rewritten. The accent is new: Preferences, Interface, Theme has eight accent swatches, saved as `formext.accent` (shared with the demo like the theme). The boot script and `setAccent` set `--accent-color` and `--accent-contrast` (black or white by contrast, the family's `accentInk`) on the root before the first paint; `--text-on-accent`, which every accent-filled element already used, reads `--accent-contrast`. (`--accent-ink` was taken by FormVis's derived names.) The top bar's toggle and Mod+Shift+L go between Light and FORM-DARK. Preview's simulated app follows light or dark from the tone.

## The applications menu notice and setting {#desktop-entry}

- refers-to: src/shell/desktop-entry.ts · src/shell/toast.ts · src/shell/shell.ts :: revealed · src/shell/settings.ts · src/styles/shell.css · src/styles/settings.css · ../src-tauri/HASHOUT_LOG.md#desktop-entry
- kind: decision
- logged: v0.14.0 · 2026-12-11

In the desktop app, once the window is revealed, `checkDesktopEntry` asks `desktop_entry_status`; when the outcome is `added` (only the first start of an AppImage, or after the setting is turned back on) the app's own toast says "form.ext was added to your applications menu. You can remove it now or turn this off at any time in Settings." with a Remove button that calls `desktop_entry_set(false)`. `notify` takes an optional action for this: one button after the message, and the toast stays 15 s. Preferences, Interface has a group "Desktop app" with the switch "Add to the applications menu (AppImage)"; the group carries `data-when="__appimage"`, so outside an AppImage it is hidden from the first paint and never appears. The switch reads and writes the shell's state, not `settings.json`. form.ext's window has no translation tables, so the sentences are English only, like every other sentence in it.

## The shared panel at module 2.3.1 {#panel-231}

- refers-to: src/dock/ · ../setup/agents.py · ../tests/test_dock_module.py · ../agents/manifest.json
- kind: decision
- logged: v0.14.0 · 2026-12-11

`src/dock/` is module 2.3.1, every file copied unchanged from the family's reference folder, `CONTRACT.md` and `MANIFEST.json` included. 2.3.0 adds Grok as a further kind, the Install buttons (shown only when the adapter gives `install`) and Claude Code as the first tab; 2.3.1 gives the Install buttons the adapter's `classes.button` too. `setup/agents.py` `DOCK_VERSION` says 2.3.1 and `DOCK.tabs` lists `grok` after `antigravity`, so `agents/manifest.json` does as well. An adapter written for 2.2.x compiles unchanged; Grok and Install are wired in the adapter in their own changes. This supersedes #panel-221 below.

## The shared panel at module 2.2.1 {#panel-221}

- refers-to: src/dock/ · ../setup/agents.py · ../tests/test_dock_module.py · ../docs/MANUAL.md
- kind: decision
- logged: v0.9.0 · 2026-11-20

`src/dock/` is module 2.2.1, every file of the folder copied unchanged from FormVis commit 23b01889 (`git show` per file, `MANIFEST.json` included); three files differ from 2.2.0: `strings.ts` (the guide's `tourInstalledBody` and `tourReadyBody` now end with "Codex, Cursor and Antigravity each get a button of their own here when they are on this computer."), `CONTRACT.md` and `MANIFEST.json`. `setup/agents.py` `DOCK_VERSION` says 2.2.1. The adapter needed no change. form.ext carries no translations of the panel's sentences, so there was nothing to translate. The manual's sentence about the Studio's own tabs under Ask now names all four programs, as the Preferences note already did. There is no Preferences field for where Claude Code is (the four programs are found by the shared finder, with `FORMEXT_CLAUDE_BIN`, `FORMEXT_CODEX_BIN`, `FORMEXT_CURSOR_BIN` and `FORMEXT_ANTIGRAVITY_BIN` already alike), so no program path was added.

## The shared panel at module 2.2.0, and Antigravity as the fourth agent tab {#panel-four}

- refers-to: src/dock/ · src/dock-adapter.ts · ../setup/agents.py · ../agents/manifest.json · ../tests/test_dock_module.py · ../backend/HASHOUT_LOG.md#antigravity-tab
- kind: decision
- logged: v0.7.0 · 2026-11-19

`src/dock/` is now module 2.2.0, copied whole from FormVis (commit ddc893ae; 15 files and `MANIFEST.json`, each hash checked against the manifest; `agents.ts` is new) and still never edited here. `setup/agents.py` `DOCK_VERSION` says 2.2.0. This supersedes "module 2.1.0" in #family-panel below; the rest of that entry holds. In 2.2.0 the panel takes its agent kinds from the adapter, so a fourth program is the adapter's to name.

The adapter is `DockAdapter<'antigravity'>`: `tabs().builtin` lists `antigravity` after `cursor`, `agentStatus()` passes the engine's `antigravity` answer on (`signedIn` stays null), the terminal record is `DockTerminal<'antigravity'>`, and `terminal.open('antigravity', ...)` goes to the same `POST /api/terminal/agent` as Codex and Cursor. `StudioDock.dock` is `Dock<'antigravity'>`. `keyHeaders: () => ({})` was left as it is (2.2.0 makes it optional). The optional steps of the module's moving notes (automation ids, `status` on a record, `note`) were not taken.

`agents/manifest.json` lists the tab (`dock.tabs`), written by `./formext agents sync`; `tests/test_dock_module.py` now expects 15 files in the module's manifest and the tab list with `antigravity`, because both are what this change makes true.

Checked: `tsc --noEmit` with the repository's `tsconfig.json` on a copy of `frontend/` outside the tree, 0 errors. Not looked at in a browser, and no build was made: the button, the row in the menu and the tab were not seen in a window. The engine side was run (backend log).

## The shared terminal panel and its question dialog {#family-panel}

- refers-to: src/dock/ · src/dock-adapter.ts · src/styles/dock-tokens.css · src/panes/studio/zones.ts · ../setup/agents.py · ../tests/test_dock_module.py
- kind: decision
- logged: v0.6.0 · 2026-11-19

`src/dock/` is the Form family's shared terminal panel, module 2.1.0, copied whole from FormVis and never edited here: `./formext agents sync` (and `sync --check`, and `tests/test_dock_module.py`) fail, naming the file, when a file there differs from `MANIFEST.json`, is missing or is extra, when the manifest names another module version than `setup/agents.py` `DOCK_VERSION`, or when a file in the folder imports from outside it. When the module does not fit, `src/dock-adapter.ts` absorbs it. The Studio's Terminal tab hosts the panel and the reasons for every choice are in `src/panes/studio/HASHOUT_LOG.md#family-panel`.

The question for outside agents (#agent-consent below) is now the module's dialog: `src/shell/consent.ts`, the `.fx-consent` markup in `index.html` and its rules in `shell.css` are removed. What stays from that entry: `events.ts` still says the window hello on `/api/live`, the engine still counts only such a socket as a window, and Preferences keeps the Outside agents select and the broken-seal note. The dialog's own broken-seal line is the module's `consentChanged`, read through `storedChoice.get()` each time the dialog opens. The Preferences note now also says that Blocked stops the Studio's own tabs.

## Outside agents ask in the window {#agent-consent}

- refers-to: index.html · src/shell/consent.ts · src/shell/events.ts · src/shell/shell.ts · src/shell/settings.ts · src/styles/shell.css
- kind: decision
- logged: unreleased · the dialog itself is replaced by #family-panel

The engine asks the window before an outside agent or the command line changes anything while Settings, Agents, Outside agents is Ask (backend `HASHOUT_LOG.md#agent-consent`). `events.ts` sends `windowHello()` on the `/api/live` socket once the key has loaded; the engine counts only such a socket as a window. On `window.refused` (a source run whose engine restarted) it reclaims the key once and says hello again. `consent.ts` listens for `window.admitted`, `agents.ask` and `agents.answered`, reads `GET /api/agents/requests` through `api.ts` (with the key) and shows the first request; Deny, Allow once and Always allow post the answer, Escape is Deny, and focus starts on Allow once. The dialog and its scrim are static markup in `index.html`, built once and shown with the `open` class, so nothing behind it is created or moved; it reuses `.fx-dialog` and `.fx-scrim`, so the z-index comes from `--z-dialog` and `--z-dialog-scrim`. The shield is hand-made inline SVG with `currentColor`. form.ext has no i18n table; strings are English in place, as elsewhere in the shell.

A broken seal (the stored choice was edited outside form.ext) shows "The saved agent permission was changed outside form.ext, so it is back to Ask." in two places: a `hidden` paragraph inside the consent dialog, set before the dialog opens, and a settings note row with `when: 'agentAccessReset'`, set in `sync()` before the settings sheet is shown. Settings gains the Outside agents select (`agent_access`: Ask, Allowed, Blocked).

Checked in headless Chrome (1440 by 900, 4x CPU throttle, cache off) against Vite and a running engine: three loads, one bootstrap request in all, a write from the page succeeds after each; `/mcp` `new` answered with Allow once (ran), Deny (refused) and Always allow (ran; the choice became `allowed`); the dialog element was the same node every time and the box of `.fx-main` was the same before, during and after; no console errors. After a hand edit of `settings.json`, the sentence shows in the dialog and in Settings, and the select reads Ask.

## Family services in Preview {#fcite-call}

- refers-to: src/sim/services.ts · src/sim/host.ts · src/panes/preview/index.ts · ../contract/host/host-bridge.ts
- kind: decision
- logged: unreleased

`fcite.call` reaches the simulated host through the bridge's optional `service` handler. `sim/services.ts` answers `formcite` methods from five canned items and never changes them; `add` and `import` answer an empty result marked `simulated`. The older host is the same SimHost built without a `service` handler, chosen by the `formext.sim.olderHost` local storage key read once when the host is made, so the bridge answers -32601 exactly as an API 1 host without the method. The denied path needs nothing new: turning `fcite.addon` off under Declared permissions drops it from the record and the bridge answers -32001. The consent dialog lists each named service with its own sentence from `serviceConsent` in place of the generic `fcite.addon` words. Checked in headless Chrome at 1400 by 900 with the hello example: search answered "1 found: Deep Residual Learning for Image Recognition", the denied run -32001, the older host -32601.

## Preferences, About: licences and notices {#notices}

- refers-to: src/shell/settings.ts :: loadNotices, rowHtml · src/styles/settings.css · src/shell/shell.ts :: shell.about · src/shell/native-menu.ts · tests/unit/shell/notices.test.ts
- kind: interface
- logged: unreleased

Preferences has an About section with one group, Licences and notices: a note that form.ext is GPL-3.0-only while the contract kit, the SDK and the starters are Apache-2.0, and a closed `details` row, Third-party notices, whose `pre` is in its final box from the first paint. Opening it the first time asks `GET /api/notices` (plain text) once and fills the `pre` in place; a failure names `THIRD-PARTY-NOTICES.txt` beside the app and the next open asks again. Closed, it asks nothing. The About dialog and the native About item now say GPL-3.0-only, as `LICENSE` and `tauri.conf.json` do; before they said Apache-2.0.

## In-window menus keep under the bar and take a cap {#menu-cap}

- refers-to: src/shell/menubar.ts :: menuCap, mountMenubar > open · src/styles/settings.css :: .fx-menu
- kind: removed-code
- logged: v0.13.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX 1.2.0, group C. The in-window menus already opened at the button's bottom edge plus 2 px and never moved up, but `.fx-menu` had no height limit, so a menu longer than the room under the bar ran off the bottom of the window. `open()` now sets an inline `max-height` of `menuCap(top)`, the smaller of three quarters of the window and the room down to 4 px above its bottom, while the card is `visibility: hidden`, before it shows; the rest scrolls. The top stays the button's bottom plus 2 px. The menu closes on `resize` as it does on `blur`, so the cap never goes stale. The macOS system menu (`native-menu.ts`) is untouched.

Removed from `open()`:

```ts
    pop.style.left = `${r.left}px`;
    pop.style.top = `${r.bottom + 2}px`;
    pop.hidden = false;
```

## The more-below hint on the in-window menus {#menu-more}

- refers-to: src/shell/menubar.ts :: mountMenubar (card markup, showMore, list scroll) · src/styles/settings.css :: .fx-menu-list, .fx-menu-more
- kind: removed-code
- logged: v0.13.0 · 2026-11-30

A menu cut off by the cap shows a fade on its last rows and a 56 by 12 px pill with a down chevron 6 px above its bottom edge while rows remain below (guide rule 8). The card is built once with two children, `.fx-menu-list` (the rows, which scrolls) and `.fx-menu-more` (the pill, `aria-hidden`, no pointer events), so the mask goes on the list and the rows fade into the card's own background; a mask on the card would fade its border and shadow too. `open()` fills the list, not the card, and `max-height` stays on the card. `showMore(true)` runs while the card is still hidden, with `no-fade` on for one style read, so the hint is in place on the first painted frame and never fades in on opening; the list's `scroll` runs `showMore()`, so the hint leaves in 160 ms at the last row and comes back over 490 ms (the timing belongs to the state being entered). `--fx-menu-more` is a registered `@property` so the mask can animate. The pill uses the card's own tokens, `--bar` and `--edge-strong`, and `--ink-soft` for the chevron. Reduced motion shows and hides with no fade. Nothing outside `menubar.ts` reads the card's children or `scrollTop`. form.ext has no right-click or other point-anchored menu (searched `contextmenu`, `openAt(`, `place(`, `popover`, `role="menu"` under `src/`): the dock's `.ft-dock-menu` is a CSS-placed panel inside the shared module `src/dock/`, which is never edited here, and the palette is a dialog, so section 3b of the guide has nothing to change.

Removed from `open()`, the rows now go into the list:

```ts
    pop.innerHTML = def.items.map(entry).join('');
```

```ts
    pop.scrollTop = 0;
```

Removed from `.fx-menu`, the list scrolls instead of the card:

```css
  overflow-y: auto;
  overscroll-behavior: contain;
```
