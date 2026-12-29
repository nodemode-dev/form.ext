# android HASHOUT_LOG

Living log for form.ext's Android shell. Read it before editing `android/`, `setup/build_android`, `backend/formext_android.py` or the Android parts of `services/portal.py`.

Current build version: v0.16.3
Last updated: 2026-12-29 · v0.16.3 the engine answers its own window only (#own-window)

## v0.16.3 · the engine answers its own window only {#own-window}
- refers-to: backend/formext_android.py :: `OwnWindowOnly` · MainActivity.kt :: `open` · backend/app/cli.py :: `run_op` · backend/app/services/consent.py :: `NO_WINDOW`
- kind: change (Android only)
- logged: v0.16.3 · 2026-12-29 EST

- Every app on a device can reach 127.0.0.1. Whatever is under `/api/`, sockets too, needs the window key. The check wraps the whole app in the start file, so a route added later has it, and the desktop engine is untouched.
- Pictures, frames, downloads and sockets cannot carry a header. The shell sets the key as a cookie (HttpOnly, SameSite=Strict) before it loads the page, and the check takes it for GET, HEAD and sockets only. A change still needs the header.
- `/api/preview/<project>/files/` stays open: the preview frame is sealed, has no origin, and gets no cookie.
- An outside agent at `/mcp` is asked for on Android when it reads too, not only when it changes something. The setting in Settings, Developer, Outside agents covers both.
- Run: the engine started through `formext_android.start` on Linux, asked with and without the key, and the built window in Chrome with the cookie. No APK was built and no device was tried.

## v0.15.0 · FormPDF's shell with form.ext's engine {#shell}
- refers-to: android/ (new) · setup/build_android, setup/android_wheels.py, setup/notices_android.py (new) · backend/formext_android.py, backend/requirements_android.txt (new) · backend/app/services/paths.py :: `resource_dir`
- kind: feature (contract C5, group A)
- logged: v0.15.0 · 2026-12-15 EST

The layout, versions and Kotlin are FormPDF's with form.ext's names: Chaquopy runs `formext_android.start(home, nativeLibraryDir)`, which sets `FORMEXT_HOME`, `FORMEXT_PLATFORM=android`, `FORMEXT_RESOURCES` and `FORMPORTAL_ROOT` inside the app's own folder and serves the engine on a free loopback port; the window key comes back on the same line as the address and is injected at document start for the engine's origin only. `contract/`, `templates/`, `docs/` and the built window are staged as the package `formext_res` so Chaquopy extracts them (`extractPackages`), and `paths.resource_dir` reads `FORMEXT_RESOURCES` so the engine finds them there. `cryptography` comes from Chaquopy's index at 42.0.8 (the newest it publishes for Python 3.13 on Android); the engine uses only Ed25519 and serialisation, which 42 has. `pydantic-core` is built by `setup/android_wheels.py`, as FormPDF does.

## v0.15.0 · the host list is the Form apps on the device {#hosts}
- refers-to: android/.../Files.kt :: `FormApps` · backend/app/services/portal.py :: `on_android`, `_device_installs`, `served`, `served_file`, `send`, `open_app` · backend/app/routers/runapp.py :: `served`, `served_file`
- kind: feature (contract C1 on Android, C9)
- logged: v0.15.0 · 2026-12-15 EST

On Android there is no FormPortal folder to read: `FormApps.record` writes `Formext/android-apps.json` (product, package, version, whether the app's engine answers through its `EngineProvider`) on every start, and `portal.installs()` reads it when `FORMEXT_PLATFORM` is `android`. The package names are each app's `catalog.identifier` in formcompiler. A host cannot read form.ext's `dev.json`, so the engine serves it: `/api/runapp/apps/[product]/served` lists the development extensions with their files, and `/served/[id]/[path]` returns a file; both need the window key, which other Form apps get only through form.ext's signature-protected `EngineProvider`. Send uses Android's share intent instead of FormPortal's command line.

## v0.15.0 · FormSlot inside the APK {#formslot}
- refers-to: setup/build_android (step 3) · backend/app/services/formslot.py, backend/app/routers/formslot.py (new) · NOTICE.md
- kind: feature (contract C8)
- logged: v0.15.0 · 2026-12-15 EST

FormSlot is built from its own checkout with the NDK's clang for API 34 and copied to `jniLibs/arm64-v8a/libformslot.so`; `useLegacyPackaging` and `extractNativeLibs` put it on disk where it may be executed, the only place Android lets an app start a program from. The engine starts it with `mcp` on first use and keeps one process. Its GPL-3.0 notice line is in `NOTICE.md` and at the top of the APK's own notices.

## v0.15.1 · the Chaquopy runtime has a second source and a pinned hash {#runtime-source}
- refers-to: setup/android_wheels.py :: `TARGET_URLS`, `TARGET_SHA256`, `target`, `runtime`
- kind: fix (the first formai-build run)
- logged: v0.15.1 · 2026-12-16 EST

The family's Android builds all fetch the same Chaquopy runtime zip at once, and Maven Central answered some of them with 429 Too Many Requests and once with 404, so their wheel step stopped. `target()` now tries Maven Central three times, then Google's mirror of Maven Central, which serves the identical file, and refuses any download whose SHA-256 is not the one pinned for Chaquopy 3.13.16-0.

## v0.15.1 · packaging in the build venv {#build-venv}
- refers-to: setup/build_android (step 2) · setup/notices_android.py, setup/notices_python.py
- kind: fix (the first formai-build run)
- logged: v0.15.1 · 2026-12-16 EST

The notices step runs `setup/notices_android.py` with the staged venv's Python, and it imports `setup/notices_python.py`, which needs `packaging`; the venv had only maturin, so a clean runner stopped with "No module named 'packaging'". Step 2 now installs `packaging==26.4` beside `maturin==1.16.0`.
