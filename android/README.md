# form.ext for Android

form.ext on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window and the same engine as the desktop app: make, check, preview, package and sign extensions, and hand them to the Form apps installed on the device.

## How it works

| Part | What it is |
| --- | --- |
| Window | form.ext's own window (`frontend/dist`), served by the engine on 127.0.0.1 and shown in an Android WebView. |
| Engine | form.ext's Python engine (`backend/app`), run inside the app by Chaquopy through `backend/formext_android.py`, with its data in the app's own folder (`Formext/`). |
| Contract kit | `contract/`, `templates/` and `docs/` staged as the `formext_res` package, extracted on first start. |
| FormSlot | `nodemode-dev/formslot` built for `aarch64-linux-android` and carried as `lib/arm64-v8a/libformslot.so`, its own program, started by the engine and reached over MCP on stdio (View, FormSlot Status). GPL-3.0, never linked into form.ext; see `NOTICE.md`. |
| Host apps | `FormApps` asks Android which Form apps are installed (by their package names) and whether each one's engine answers through its `EngineProvider` (contract C9); the Run pane lists them. |
| Engine discovery | `EngineProvider` publishes form.ext's own engine address, window key and MCP path to Form apps signed with the same key. A host app reads the development extensions form.ext serves at `/api/runapp/apps/[product]/served`, with their files beside it. |
| Termux | `Termux.kt` (the family's shared bridge) asks Termux which of Claude Code, Codex, OpenCode and Grok Build it has, and starts one in a Termux session. The dock's Termux agents tab lists only those; without Termux, its permission or `allow-external-apps`, it shows the two steps. |

## Run in App on Android

Android keeps each app's files private, so form.ext cannot write another app's `dev.json` as it does through FormPortal's folder on a computer. Instead:

- Run lists the project in form.ext's own `dev.json` for that host, and the engine serves it to the host app (signature-protected, contract C9).
- Install with FormPortal becomes Send: the built `.formpkg` goes to the host app through Android's share intent (to that app directly when it is installed, otherwise Android's chooser).
- Open starts the host app; Manage opens FormPortal.

## Layouts

The window gets `window.__FORM_PLATFORM__ = {os: "android", form, keyboard}` before it loads. `desktop` (at least 1024 dp wide with a mouse or touchpad) shows the desktop layout with the menu bar; `tablet` (at least 600 dp) the same with touch-sized controls; `phone` a single column without the sidebar. The menu bar row shows on every form factor, with or without a keyboard, and scrolls sideways when the window is too narrow for it.

## What stays on the desktop

| Feature | Why |
| --- | --- |
| Writing FormPortal's `dev.json` and its command line | FormPortal on Android keeps its folder private; extensions are served and sent instead |
| The desktop agent programs (Cursor, Antigravity) and the formext MCP server for outside agents | They are desktop programs; on Android the agents run in Termux |
| The Studio's own agent tabs | Agents run in Termux; the Assistant (View, Assistant) works with the providers on every device |

## Build

```bash
setup/build_android 0.15.0
```

It needs Java 17, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13`, Rust with the `aarch64-linux-android` target and a FormSlot checkout (`FORMSLOT_SRC`, default `../formslot`, cloned when missing); it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/form.ext-<version>-android-arm64.apk`, signed with the release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise. Engine discovery between apps works only when every APK carries the same release key.

## Requirements

- Android 14 or newer (API 34), 64-bit Arm (`arm64-v8a`).
- Android System WebView recent enough to run start-of-document scripts.
