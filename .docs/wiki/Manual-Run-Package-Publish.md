# Manual: Run in App, Package and Publish

These three open as sheets over the Studio, from the tool strip or the menus. Packages and submissions are made from the saved files: with unsaved changes in the project, form.ext first asks whether to save them or to use the files as they were last saved.

## Run in App

Run in App loads your extension, live, in the real app, with no packaging. On a computer it writes the project's package folder into the app's dev.json file in FormPortal's folder; the app reads it at start, within 2 seconds of a change while its window has focus, or at once with its own Reload Extensions. The extension shows in the app's Extensions menu and panel as **Development**.

1. Open the project and choose **Run in App** (or **Project, Run in App (or Stop)**, F5).
2. The sheet lists **Form apps on this computer** with their **State** (**Installed** or not), version and where they **Loads from**, and says whether the app will load this project (Ready, Needs Permission, or Refused with the reason, such as a minimum app version newer than the installed app).
3. Choose **Open App** to start the app. Your extension is in its Extensions menu.
4. Save in form.ext; the app picks it up on its next reload. **Reload in App** (**Project, Reload Extension in App**) makes it read dev.json again.
5. F5 again stops it (removes the project from dev.json). Deleting the project removes it too, and the small button beside an entry under **In development** takes out any other.

**Install with FormPortal** builds the package and sends it to FormPortal; **Manage in FormPortal** opens FormPortal. **Refresh** reads FormPortal's folder again. Preferences, FormPortal sets FormPortal's folder and command line.

On Android the sheet works differently; see [[Manual-Android]].

## Package and Sign

| Action | What it does |
|---|---|
| **Build Package** (**Package, Build Package**) | Runs Check first. A contract error stops the build; code errors stop it unless you choose **Package Anyway**. The result is `<id>-<version>.formpkg` with its **Size**, **SHA-256** and **Files in the package**. The same files always give the same bytes |
| **Check Reproducibility** (**Package, Check Package Reproducibility**) | Builds twice by two routes and compares them byte for byte, listing any file that differs |
| **New Key** (**Package, New Publisher Key**) | Makes an Ed25519 publisher key with a **Publisher id** (lower case and hyphens) and an optional **Passphrase** of at least eight characters. **Copy Publisher** copies the public publisher record |
| **Sign** (**Package, Sign Package**) | Signs the exact bytes of a build with a **Publisher key**; the signature is checked at once |
| **Index entry** | The row for formai.tools's extensions index, with **Package address** (optional) and **Copy Entry** |

Builds are listed under **All builds**; **Download**, copy the SHA-256, or **Delete this build** from a row. The private key never leaves form.ext's data folder.

## Publish

| Action | What it does |
|---|---|
| **Prepare Submission** (**Publish, Prepare Submission for formai.tools**) | Builds if needed (code errors stop it unless you choose **Prepare Anyway**), signs with the key in **Sign with** (or **Do not sign**), checks the index entry against the contract's schema, and writes a submission folder: the `.formpkg`, the entry, a one-package index with your publisher, a README for the reviewer. **Open Folder** shows it |
| **Send to FormPortal** | Installs the package through FormPortal's command line when found, otherwise opens it with FormPortal or the system's handler for `.formpkg` |
| **Submit to Registry** (**Publish, Submit to Registry**) | Writes the project in form.ext-registry's layout and runs the registry's own checks on it, from form.ext's copy of the registry (or your **Registry checkout**). Only the extension's own files go; **Left out** names the rest, and **Choose Files** adds from it |
| **Open pull request** | Enabled once the checks pass. It forks the registry into your GitHub account, pushes a branch and opens the pull request, after showing you the files that become public and asking. Needs `git` and GitHub's `gh` tool signed in once (`gh auth login --web`). **Copy Commands** gives the same steps to run by hand instead |

Before submitting, fill in the README's Permissions section (one reason per permission, replacing "Why: say here what the extension does with it.") and save a screenshot as `docs/screenshot.png` inside the project. Nothing is published until the registry's owners merge the pull request.

Related: [[User-Manual]] · [[Shipping]] · [[Manual-Library]]
