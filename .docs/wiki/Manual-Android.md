# Manual: form.ext on Android

form.ext for Android runs the same window and engine as the desktop app, made first for tablets, Samsung DeX and Chromebook-class devices, and usable on phones. It needs Android 14 or later on a 64-bit Arm device. **It is in testing**: it has not yet been run on a real device for a release, so tell the maintainers what does and does not work.

## Install

1. Download `form.ext-<version>-android-arm64.apk` from the form.ext release, when the release carries one.
2. Open it on the device and allow the install when Android asks.
3. Open form.ext.

## The layout follows the device

| Device | Layout |
|---|---|
| A wide window (at least 1024dp) with a mouse or touchpad | The desktop layout with the menu bar |
| A tablet (at least 600dp) | The same with touch-sized controls |
| A phone | One column, without the sidebar |

The menu row (form.ext, File, Edit, View, Project, Package, Publish, Help) shows on every device, with or without a keyboard, and scrolls sideways when the screen is narrow.

## What works

- New, the Studio, Preview, Check, the Library, Package and Sign, and Publish's index entry, as on a computer.
- A `.formpkg` shared to form.ext from another app becomes a new project.
- Providers and the Assistant (View, Assistant).
- FormSlot (View, FormSlot Status).

## Run in App on Android

Android keeps each app's files private, so form.ext cannot write another app's dev.json file. The Run sheet lists the Form apps installed on the device instead:

- **Run** lists the project for that app, and form.ext serves it to the app.
- **Send** (in place of Install with FormPortal) shares the built `.formpkg` with the app, or through Android's share sheet when the app is not installed.
- **Open** starts the app; **Manage** opens FormPortal.

**Known gap:** the Form apps do not yet read the extensions form.ext serves or accept a shared `.formpkg`, so Run and Send reach nothing on a device for now. Apps signed with a different key are marked in the Run sheet.

## Saving files

Every save opens Android's save sheet (`ACTION_CREATE_DOCUMENT`): you pick the folder and the name. This is how a downloaded package, an exported key or any other file from the window is saved.

## Agents in Termux

The Studio's own agent tabs and the desktop-only programs (Cursor, Antigravity) are not on Android. Agents run in Termux instead:

1. Install Termux.
2. Open the dock's Termux agents tab.
3. If it shows the two setup steps (Termux's permission and `allow-external-apps`), follow them.
4. Start Claude Code, Codex, OpenCode or Grok Build; the tab lists only the ones Termux has.

Related: [[User-Manual]] · [[Android]]
