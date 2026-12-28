# Manual: Preview and Check

## Preview

Preview runs your extension in a simulated copy of its app, with the contract's own host bridge, so the frame, the sandbox, the messages, the permission checks and the time-outs are the real ones. Open it with **Preview** in the Studio's tool strip; it opens beside the code (**Split**).

| Part | What it does |
|---|---|
| **Simulate in** | The app the simulated host plays; the manifest's product is the default |
| The stage | The extension's panels (dock and dialog) and its commands in the simulated **Extensions** menu. Headless commands run in a hidden frame and close when they call `ext.done` |
| **Document** | A realistic document for the app (a FormCut timeline, a FormPDF document, a Form.md page and so on). `document.read` answers from it; `document.apply` and `app.run` change it, one step at a time. **Undo** and **Reset** put it back |
| Inject | **Send ext.activate again**, **Send ext.event** (pick one of **This app's events** or type a custom name and JSON data), **Send ext.theme** with the **Light** switch, **Close panels (ext.deactivate)** |
| **Consent** | The consent dialog appears the first time, as in the app: **Allow** or **Not Now**. **Allow now** and **Forget consent** change it at any time |
| **Declared permissions** | Turn one off to run the extension as if the manifest did not ask for it, and see how your code handles the refusal (error -32001) |
| **Storage** | What the extension saved with `storage.set` |
| **Host messages** (log) | Every message both ways with its time, method, params and result or error. **Filter messages**, **Errors** only, **Clear the log**, **Copy the log as JSON** |
| **Reload on save** | On by default: the extension reloads whenever a project file is saved. **Reload** reloads it now |
| **API** | Opens the simulated app's extension API page in Docs |

Files and network in Preview: `files.open` offers sample files for the app or a file **From this computer**; `files.save` shows the save dialog and downloads the file; `net.fetch` goes out through the engine to public `https://` addresses only.

The **Project** menu has **Preview: Reload the extension** and **Preview: Undo the last simulated step**.

FormCite services (`fcite.call`, permission `fcite.addon`) answer from a small simulated library; Preview cannot reach a real FormCite. No released Form app takes an extension with `fcite.addon` yet, and Check and Run in App say so.

## Check

Check validates the saved package against the contract and lints its code. It runs when a project opens, on **Project, Check Project** (F7), and shortly after every save while **Check on save** is on.

1. Press F7.
2. Read the list in **Problems** (grouped by file, errors first) or the Check page.
3. Click a problem, or **Open line**, to open the editor at its line.
4. Fix it and save. Check runs again.

Filters: **All**, **Errors**, **Warnings**, **Info**. **Rules** lists every rule with its **Severity** and **What it means**.

What Check looks for:

- **The manifest**: JSON syntax, the package rules (file types, sizes, paths, no symlinks), the schema, and what an API 1 host refuses.
- **Files the code loads**: every relative script, style, image, import and `url()` must point at a file in the package.
- **What the sandbox blocks**: inline scripts and `on...` attributes, resources from the internet, frames, direct network calls (`fetch`, `XMLHttpRequest`, `WebSocket`; use `net.fetch`), `eval`, browser storage (use `storage.get` and `storage.set`; inside a `try` with a `catch` it is only a warning), and, as warnings, `alert`, `confirm`, `prompt`, `window.open` and form submits.
- **Permissions**: a call that needs a permission the manifest does not ask for is an error; a permission Check finds no call for is a warning. Check cannot follow every way to write a call, so look at the code before you take a permission out.
- **Ids**: two panels or two commands with the same id are a warning.
- **Headless commands**: they must handle `ext.activate` and call `ext.done`.
- **Sizes**: a file over 5 MB is a warning, a package over 20 MB an error.

Related: [[User-Manual]] · [[Manual-Studio]] · [[Manual-Run-Package-Publish]]
