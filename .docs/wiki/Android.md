# Android

form.ext for Android (since v0.15.0) is the desktop app's window and engine in a Kotlin shell, built the way FormPDF's is: Chaquopy runs the engine inside the app on `127.0.0.1`, and an Android WebView shows the window. It targets tablets, Samsung DeX and Chromebook-class devices first, and phones too. It needs Android 14 (API 34) or newer on `arm64-v8a`. It is **in testing**: the v0.15.0 release notes list an APK build and any run on a device as not done, and v0.15.1 only fixed the build. `android/README.md` is the fuller description; read `android/HASHOUT_LOG.md` before changing anything here.

## Layout

| Path | What lives there |
|---|---|
| `android/app/src/main/java/ai/nodemode/formext/MainActivity.kt` | The activity: WebView, form factor, shared `.formpkg` intake, the save and share bridge |
| `android/app/src/main/java/ai/nodemode/formext/Engine.kt` | Starts and watches the engine under Chaquopy |
| `android/app/src/main/java/ai/nodemode/formext/Files.kt` | `FormApps`: which Form apps are installed and whether their engines answer |
| `android/app/src/main/java/ai/nodemode/formext/EngineProvider.kt`, `Termux.kt` | The suite's shared engine provider and Termux bridge |
| `backend/formext_android.py`, `backend/requirements_android.txt` | The engine's Android entry and requirements |
| `backend/app/services/portal.py` | Run in App on Android: the device's host list, serving development extensions, Send and Open |
| `backend/app/services/formslot.py` | FormSlot, carried in the APK as its own program |
| `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py` | The build, the wheels no index publishes, the APK's notices |
| `frontend/src/shell/android.ts`, `frontend/src/dock-termux.ts` | The window's Android form factor and the Termux agents tab |

## How the APK is built

`setup/build_android [VERSION]` writes release-dist/form.ext-VERSION-android-arm64.apk. It needs Java 17, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13`, Rust with the `aarch64-linux-android` target and a FormSlot checkout (`FORMSLOT_SRC`, default `../formslot`, cloned when missing); it installs NDK 28.2 unless `NDK_HOME` names one. It builds the window, builds the wheels no index has, builds FormSlot with the NDK into `jniLibs`, stages `contract/`, `templates/` and `docs/` as the `formext_res` package, fetches Chaquopy's runtime (from Maven Central, or Google's mirror when Central refuses, checked against a pinned SHA-256 since v0.15.1), and runs Gradle. The APK is signed with the family's release key when the `FORMAI_ANDROID_*` variables are set, else with the debug key; engine discovery between Form apps works only when every APK carries the same release key. The build is heavy, so run it under the build machine's lock with `flock` where builds share a machine. For releases, formcompiler's experimental android extra builds the APK.

## What works and what does not

| On Android | Stays on the desktop |
|---|---|
| New, the Studio, Preview, Check, Library, Package and Sign, Publish's index entry | Writing the apps' dev.json in FormPortal's folder, and FormPortal's command line |
| Run pane: the Form apps installed on the device; Run serves a project, Send shares the built `.formpkg`, Open starts the app | Cursor, Antigravity and the formext MCP server for outside agents |
| A `.formpkg` shared to form.ext becomes a new project | The Studio's own agent tabs (agents run in Termux) |
| Providers and the Assistant; FormSlot | |

**Known gap:** Run and Send reach nothing on a device until the host apps read form.ext's served extensions (`/api/runapp/apps/[product]/served`) and accept a shared `.formpkg`. form.ext's side is ready; the hosts' side is not, as the v0.15.0 notes say.

## Saving

Every save goes through `ACTION_CREATE_DOCUMENT`: the window asks the shell's bridge (`Bridge.save` in `MainActivity.kt`), which opens Android's save sheet with the file's name and type, and the person picks the place. Sending a package to an app is a share (`ACTION_SEND` of type application/vnd.formai.formpkg), to that app directly when it is installed, else through Android's chooser.

## Termux

The dock's Termux agents tab asks Termux which of Claude Code, Codex, OpenCode and Grok Build it has and starts one in a Termux session, listing only those; without Termux, its permission or `allow-external-apps`, it shows the two setup steps.

## Gotchas

- The window needs an Android System WebView recent enough to run start-of-document scripts; the window key is injected there.
- FormSlot is GPL-3.0 and only ever started as its own program, never linked; its notice is in `NOTICE.md`.

## Related

[[Manual-Android]] · [[Architecture]] · [[Shipping]] · [[Releasing]]
