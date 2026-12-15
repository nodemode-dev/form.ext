---
name: android
description: "Change form.ext's Android build: the Kotlin shell in android/, setup/build_android, the Chaquopy engine entry backend/formext_android.py, the host list from the Form apps on the device, the served development extensions, FormSlot inside the APK, the Termux bridge, the engine provider and the window's form factors. Use for an APK that does not build or start, a host app missing from the Run pane on Android, Termux agents, or a layout on tablets and phones."
---

# Android

form.ext for Android is FormPDF's shell (contract C5, group A) with form.ext's engine. Read `android/README.md` and `android/HASHOUT_LOG.md` first.

## Map

| Piece | Where | Notes |
| --- | --- | --- |
| Shell | `android/app/src/main/java/ai/nodemode/formext/` | `MainActivity` (WebView, the `FormextAndroid` bridge, form factor), `Engine` (starts Python, publishes the address), `Files` (`Files`, `FormApps`), `FormextApp` |
| Shared files | `Termux.kt`, `EngineProvider.kt` | Copied unchanged from the family's shared copies except the package line; never edit them here |
| Engine entry | `backend/formext_android.py` | `start(home, nativeLibraryDir)` sets `FORMEXT_PLATFORM=android`, `FORMEXT_RESOURCES`, `FORMPORTAL_ROOT` in the app's folder, returns `address\nkey` |
| Resources | `formext_res` (staged by `setup/build_android`) | `contract/`, `templates/`, `docs/`, the built window, the notices; extracted by Chaquopy |
| Host list | `services/portal.py` `_device_installs` | Reads `Formext/android-apps.json`, which `FormApps.record` writes on every start |
| Served extensions | `/api/runapp/apps/[product]/served` | Window key required; other apps get the key only through the signature-protected `EngineProvider` |
| FormSlot | `jniLibs/arm64-v8a/libformslot.so`, `services/formslot.py` | GPL-3.0, its own program over MCP on stdio; never link it |
| Window | `frontend/src/shell/android.ts`, `frontend/src/dock-termux.ts` | `fx-form-desktop`, `fx-form-tablet`, `fx-form-phone`, `fx-form-keyboard` on the root before the first paint |

## Rules

- `minSdk 34`, `targetSdk 35`, ABI `arm64-v8a`, AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Python 3.13.
- Every program the app runs ships in `jniLibs` as `lib[name].so` with `useLegacyPackaging` and `extractNativeLibs`; nothing downloaded at run time is executed.
- The dock on Android lists only the Termux agents Termux reports (Claude Code, Codex, OpenCode, Grok Build); Cursor and Antigravity never appear.
- Keep the desktop look: Android layouts change control sizes and columns with existing tokens, nothing else.

## Build and check

```bash
export ANDROID_SDK_ROOT=/opt/android NDK_HOME=/opt/android/ndk/28.2.13676358
setup/build_android 0.15.0     # release-dist/form.ext-0.15.0-android-arm64.apk
```

Without a device: `FORMEXT_PLATFORM=android FORMEXT_ANDROID_APPS=[file]` makes a desktop engine answer as on Android, and `/api/runapp` shows the listed apps.
