# HASHOUT_LOG · ship · form.ext

Living log of the ship module: the Run in App pane (`frontend/src/panes/run/`), the Publish pane (`frontend/src/panes/publish/`), `backend/app/services/portal.py`, `backend/app/services/publish.py`, `backend/app/routers/runapp.py` and `backend/app/routers/publish.py`. Source files stay comment-free; what they would have said lives here.

Current build version: v0.10.0
Last updated: 2026-11-08 · v0.2.0 a sheet of the Studio

---

## v0.16.2 · what a submission holds and whose it is {#submission-care}
- refers-to: backend/app/services/publish.py · backend/app/services/registry_pr.py · backend/app/services/portal.py · frontend/src/panes/publish/index.ts · frontend/src/demo/engine/publish.ts
- kind: decision
- logged: v0.16.2 · 2026-12-25 EST

- A manifest's id and version become folder and file names under `submissions/`, so `submit`, `registry_submission` and `_latest_submission` take them only when they match the kit's `ID_RE` and `VERSION_RE`. `submit` refuses before it makes any path; the other two answer that there is no submission.
- What goes to the registry is an allowed list, since a pushed commit stays readable for good: the package folder, `SEND_DIRS`, `SEND_FILES` (the names the registry's own thirteen extensions use, so an update of one still goes complete, its `.gitignore` apart) and `SEND_BUILD`. `left_out` in the record names the rest by its top-level name, `can_add` those a person may add with `include` (kept in the record for the next submit). Names that start with a dot, key files, `dist` and `node_modules` can never be added. The pull request dialog shows both lists and posts `seen`, the files it showed; a file that is new since then answers 409 and nothing is pushed.
- The registry ignores every folder named `dist` or `node_modules`, in git and in its checks. Inside the package `submit` reports such a folder as a problem of its own, also for files the kit packs but the project's file list hides; beside the package (`src/dist/`) it is build output, which the registry's own rebuild leaves out too, so it is only named in `left_out`. `_push` stages with no global ignore file, compares what git staged with the folder and pushes nothing when a file is missing.
- Missing README.md, LICENSE and CHANGELOG.md are written into the project, because the submission folder is made new at every submit. For a folder opened in place the window asks first (`add_files`); without a yes, and for a project whose manifest is at its root (there the files would land in the package), they stay in the submission folder. `edit_in` is where the person works, and what Open Folder opens.
- `<id>.written.json` beside the record holds the SHA-256 of every file form.ext itself wrote. A file that differs, or is not in it, is the person's: it is carried over when the project has none of that name, and otherwise the old folder is moved to the trash folder (`in_trash`). A record from before 0.16.2 has no such list, so there everything that differs counts as the person's.
- A submission belongs to the project that made it: its record names that project and is not older than the project (`_is_of`), so a new project with a deleted one's id starts with none. Two projects with the same manifest id and version keep two prepared folders, the second with the project id at the end of its name.
- `stale` compares the names, sizes and CRC-32 values inside the prepared `.formpkg` with the project's files now. It no longer looks at the newest build: an edit makes no build, and an edit that was undone changes nothing.
- Builds are kept by project id. Moving a project to the trash moves its builds beside it (`[folder]-builds`), and `_unique_id` passes over an id that still has builds. A folder that was only forgotten keeps its builds; `unlinked` in `projects.json` remembers its id and date, so opening the same folder in place again finds its builds and submissions.
- A row of `dev.json` is found by its folder as well as by its id (`_points_at`, the project folder or its `package/`), since the id and the app are the parts of a manifest that change. Run drops the folder's other rows in every app, Stop and deleting a project drop them all (`dev_forget`); a file that does not follow the contract is left alone and named in `still_listed`. `old_rows` in the project's status tells the pane that an old row is still there. Each row has a button for `DELETE /api/runapp/apps/[product]/dev/[id]`, after a question, because it may be another program's.
- The kit's `check` tested permissions and services with `in` on a set, which raises for an object or a list, and one such manifest stopped the whole answer, here and in every app that resolves the same `dev.json`. It now refuses anything that is not text, and panels or commands that are not lists. `host_view` turns any other error of the kit into a refused row. The apps' own copies of the kit need the same three lines.

---

## v0.15.0 · the apps folder, and the Form apps on an Android device {#apps-folder}
- refers-to: backend/app/services/portal.py :: root, apps_folder, installs, on_android, _device_installs, served, served_file, send, open_app · backend/app/routers/runapp.py · frontend/src/panes/run/index.ts :: installText, renderApps, openHost, describeSent
- kind: interface (sprint contract C1, formVFX #57; C5, C9)
- logged: v0.15.0 · 2026-12-15 EST

- The root's default and each app's apps folder come from `services/formportal_paths.py`, the family's one resolution (`preferences.json` `app_folders[product]`, then `apps_folder`, then `[root]/apps`). Each app row carries `apps_folder`; each install `in_apps_folder`. The installed cell's tooltip names the apps folder, and an install FormPortal did not put there reads "(outside the apps folder)". Where an install is still comes from `installed.json`.
- On Android the rows come from the device (`android-apps.json`, written by the shell), Open starts the app through the bridge, Install with FormPortal becomes Send through Android's share sheet (to that app directly when it is installed), Manage opens FormPortal, and the engine serves the dev.json entries at `/api/runapp/apps/[product]/served` behind the window key.

## FormPortal's folder {#root}
- refers-to: backend/app/services/portal.py :: root, installs, launch_target
- kind: interface
- logged: v0.1.0 · 2026-11-07

- The root follows contract section 3: `FORMPORTAL_ROOT` when set, then form.ext's own setting `formportal_root` (for a person whose FormPortal keeps a moved folder), then the kit's `formext_host.portal_root()` (the platform default, including the macOS `dev.formai.portal` fallback). `GET /api/runapp/root` answers `{path, source, exists}`; `source` is `FORMPORTAL_ROOT`, `settings` or `default`. Every child process form.ext starts (the app, FormPortal, its command line) gets `FORMPORTAL_ROOT` set to that folder, so they all read the same place form.ext writes.
- Installed apps come from `installed.json` at the root, exactly as FormPortal's core `state.rs` writes it: `{installs: [{product, channel, current: {version, path, sha256, installed_at, files?}, previous?}]}`. Channels are `stable`, `beta`, `nightly`; rows are shown stable first.
- What opens an app is a Python port of the core's `find_target` and `deep_find` (`portal.rs`): a lone folder is entered, then the `.app` (macOS), the `.exe` named like the product (Windows), or the AppImage or first executable (Linux), else a search five levels deep preferring a file named like the product. Opening is `open <target>` on macOS and the target itself, in its own folder and session, elsewhere. The answer of `POST /api/runapp/apps/{product}/open` says what was opened.
- Extension state per app: `extensions/P/enabled.json` (FormPortal's) and `extensions/installed.json` (its full record, for names and on or off) are read only. form.ext writes only `extensions/P/dev.json`.

---

## dev.json {#dev}
- refers-to: backend/app/services/portal.py :: read_dev, write_dev, dev_add, dev_remove, reload
- kind: interface
- logged: v0.1.0 · 2026-11-07

- Written exactly per `contract/schema/dev.schema.json`: `{format: "formext-dev-extensions", format_version: 1, product, extensions: [{id, path, added}]}`, two-space JSON, keys in that order, nothing else. `added` is UTC ISO 8601 to the second with `Z`. `path` is the resolved absolute package folder of the project (`workspace.package_dir`, so a linked package-layout folder works too), which holds `manifest.json`.
- Every write is a temp file then one rename, so a host polling the modification time never reads half a file. A write keeps every other row (rows from other tools or other copies of form.ext) and replaces only the row with the same id. An existing dev.json that does not follow the schema is never overwritten by Run: the answer names the problems and the file, so nothing a person wrote by hand is lost. `PUT /api/runapp/apps/{product}/dev` replaces the whole file after the same type-strict check (format_version must be the integer 1) and refuses duplicate ids.
- Reload in App rewrites the same content, which only moves the modification time; hosts re-resolve on that (contract section 3).
- Each row is also checked the way a host will check it, with the kit's `formext_host.check` (source `development`), using the installed app's version when FormPortal installed it and otherwise 999.0.0, so `minimum_app` only refuses when there is a real version to compare. The pane shows that state (Ready to load, Loading live, Refused with the kit's reason).

---

## Sending a package to FormPortal {#send}
- refers-to: backend/app/services/portal.py :: cli_info, send
- kind: decision
- logged: v0.1.0 · 2026-11-07

1. FormPortal's command line when present: the `formportal_cli` setting or `FORMPORTAL_CLI` (a path to `formportal-cli`, or to a `formportal` runner, which then gets `cli` first), then `formportal-cli` on PATH, then `formportal` on PATH (the repository's runner takes `cli`), then a `formportal-cli` inside FormPortal's own install folder. It runs `extension-install --path FILE` with a 90 s limit and returns FormPortal's JSON (`installed`, `note`). A refusal that names a signature or policy is shown as FormPortal's refusal and nothing else is tried.
2. Otherwise FormPortal itself, when FormPortal installed it: its launch target with the package path as the argument (FormPortal's `package_arg` picks the first argument ending in `.formpkg` and asks before it installs). On macOS the package goes as a document (`open -a FormPortal.app FILE`, since v0.16.2): `open` passes `--args` only to an app it starts, so an open FormPortal just came forward and form.ext said it had opened the package. FormPortal takes the document in both cases (`RunEvent::Opened`). Read, not run on a Mac.
3. Otherwise the system's handler for `.formpkg` (`open`, `xdg-open`, `os.startfile`).
The answer's `method` is `cli`, `app` or `system`. The installed Tauri app answers only `mcp` as its first argument, not `cli`, which is why the CLI is searched by its own name first.

---

## Publish {#publish}
- refers-to: backend/app/services/publish.py :: prepare, index_problems, _readme
- kind: interface
- logged: v0.1.0 · 2026-11-07

- `POST /api/publish/{id} {url?, publisher?, passphrase?, sign?}` builds with the Package service (`packages.build`, which refuses on Check errors with 422), signs that exact build with the chosen key when it is not signed by it yet (`packages.sign`; a protected key without its passphrase answers 401, which the pane turns into a passphrase dialog), and takes the entry from `packages.entry` (the kit's `formpkg.entry` plus the signature block and the publisher). No key, or `sign: false`, gives an unsigned entry. The key is the one asked for, else the `publisher` setting, else the newest key.
- Before anything is written the one-package index `{format, format_version, name, description, publishers, packages: [entry]}` is checked against `contract/schema/extensions.schema.json` with Check's `schema_errors`, after the schema's references into `package.schema.json` are rewritten to local `$defs` (Check's validator follows only `#/` references). The rules the subset validator does not express are added by hand: a native entry needs a signature, and a signature's publisher must be listed. A failing check refuses with the messages.
- The submission folder is `submissions/<id>-<version>/` in form.ext's data folder, made in a staging folder and moved into place in one rename: the `.formpkg`, `entry.json` (the entry alone), `extensions.json` (the one-package index, with the publisher's public key when signed), `README.md` (fields, plain-word permissions, SHA-256, signature, what each file is, how the site uses it) and `submission.json` (form.ext's record). `GET /api/publish/{id}` returns it with `stale: true` when the project's latest build has another SHA-256.
- The default address is the Package service's `https://formai.tools/extensions/packages/{id}-{version}.formpkg` (formai.studio before v0.16.2; the family moved its site to formai.tools on 1 December 2026, FormPortal's core log `#formai-tools`, and keeps the old name as a mirror, so a submission prepared before still points at a working address). Any address must start with `https://`. The schemas' `$id`s keep the old name: they are identifiers, not links.
- `POST /api/publish/{id}/send` sends the submission's package to FormPortal as above; `/reveal` opens the folder with the system.

---

## Submit to Registry {#registry}
- refers-to: backend/app/services/publish.py :: submit, _registry_tree, _registry_checks, _run_registry_check, _own_checks, _commands · frontend/src/panes/publish/index.ts :: renderRegistry, submitRegistry
- kind: interface
- logged: v0.1.1 · 2026-11-07

- `POST /api/publish/{id}/registry` writes `submissions/registry/extensions/<id>/` (staged, then one rename) in form.ext-registry's layout: every package file under `package/` (whatever the project's `package_prefix`), the project's other files that belong in a submission at the same path (since v0.16.2 an allowed list, see `#submission-care`), and `README.md`, `LICENSE`, `CHANGELOG.md` written from the manifest when the project has none (listed in `made`). The generated README has what the registry's check 6 needs: a description, the screenshot `![...](docs/screenshot.png)` and a `## Permissions` section naming each permission with a "Why:" for the author to finish; the generated LICENSE is an SPDX line and a note to put the full text in. The record (`<id>.submission.json` beside `extensions/`) is `{project, id, version, folder, files, made, screenshot, screenshot_slot, checks, update, published_version, commands, prepared_at}`; `GET /api/publish/{id}` returns it as `registry.submission` with `registry.folder`, `registry.checkout` and `registry.repo`.
- The checks: when the setting `registry.checkout` names a folder with `tools/check.py`, that file is loaded in a separate process (`services/registry_check.py`, see `backend/HASHOUT_LOG.md#loopback`; the worker registers it in `sys.modules` so its dataclasses work and puts its own `tools/` and the clone's `contract/tools` on `sys.path`) and its own functions run: `published_index` (form.ext's registry address when it is not the default, else the script's own default with its `gh` fallback), `registry.load_blocklist`, then `check_extension(folder, {skip_npm: False}, published, None, True, blocked)`. The folder is outside the clone's `extensions/`, which the script's `main` refuses, so `main` is not called; `changed` is true because a submission is a change, and no base commit is compared. The report is printed in `main`'s words. Without a checkout, `_own_checks` runs Check on `package/` (errors only), api and native, README, LICENSE, CHANGELOG and the screenshot, and the note says the registry's script did not run. Nothing of the registry is vendored.
- `update` and `published_version` come from the Library's registry shelf when it can be read. `commands` are `[{say, run}]`: `gh repo fork --clone --remote`, a branch `add-<id>-<version>` (or `update-`) from `upstream/main`, copy the folder in, `python3 tools/check.py extensions/<id>`, commit (`feat(<id>): ...`), push, `gh pr create --repo nodemode-dev/form.ext-registry`. Arguments are shell-quoted. By default form.ext runs none of them; on request, `POST /api/publish/{id}/registry/pull-request` runs the fork, branch, push and pull request itself (see the Publish pane's log, v0.4.0).
- `POST /api/publish/{id}/registry/reveal` opens the folder. The CLI and MCP `submit {id, checkout?}` saves `checkout` as the setting first (it must hold `tools/check.py`).
- Found while testing: a project with no `src/` (a starter, or a package imported from the registry) fails the registry's permission check, because the script then reads the shipped files and the bundled SDK (`ui/formext.js`) names every SDK method. A project that keeps its source in `src/` passes.
- The pane: a "Submit to Registry" section under entry.json with the Registry checkout field (saved to `registry.checkout` on submit), the button, a status notice (which checks ran, passed or not), the folder, files and screenshot facts, Open Folder, Copy Commands, and two fixed-height code blocks for the report and the commands. Everything is in the first render; a submit changes only text.

---

## The panes {#panes}
- refers-to: frontend/src/panes/run/index.ts · frontend/src/panes/publish/index.ts
- kind: decision
- logged: v0.1.0 · 2026-11-07

- Run in App (ship, order 10): the project card (app, state chip, folder, dev.json, what it contributes, Reload in App, Install with FormPortal, Manage in FormPortal, Open App), FormPortal's folder and command line, and a fixed table of the thirteen products (installed versions, development rows with the host's verdict, FormPortal's extensions, Open). F5 runs or stops. While the pane is shown and the window visible it reads `GET /api/runapp` and the project's status every 4 s and repaints only when the answer changed, so a dev.json edited by another tool or a FormPortal install shows without a click.
- Publish (ship, order 30): the address (remembered per project), the key (remembered per project; protected keys ask for the passphrase in the shell's dialog), the submission card and `entry.json` as text.
- Zero shift: every element exists in the first render. The project card and the no-project state share one grid cell and swap with `visibility` (and `inert`), so the sections below never move; the apps table is `table-layout: fixed` with set column widths; the status notices reserve two lines; chips whose text changes sit at the start of a row; the run button has a fixed width with its text at the start; the button whose label names the app is last in its group. Measured 0 inside both panes across load, project open, run, stop and prepare.

---

## Events {#events}
- refers-to: backend/app/services/portal.py · backend/app/services/publish.py
- kind: interface
- logged: v0.1.0 · 2026-11-07

`runapp.changed {product, kind}` after any dev.json write, `runapp.running {id, product, state}`, `runapp.opened {product, channel, pid}`, `runapp.sent {package, method}`, `publish.ready {id, sha256, folder, signed_by}`. The Publish pane also listens to the Package module's `package.built`, `package.signed` and `keys.changed`.
