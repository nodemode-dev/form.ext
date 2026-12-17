# Manual: Home and New

## Home

Home opens at start and from **File, Home** (Mod+Shift+H), the Home button in the title row, or Home in the sidebar.

| Part | What it does |
|---|---|
| **Make an extension** | **New Extension**, **Open Folder** (Mod+Shift+O) and **Import .formpkg** |
| **Start for an app** | One button per Form app; it opens New with that app chosen |
| **Recent** | The projects you opened lately, with **See all**. A row opens the project in the Studio; its remove button offers **Move to the trash** (a project form.ext made) or **Forget this folder** (a folder opened in place: the folder itself stays) |
| **Demos** | **Open Demo** opens sample projects in this window, apart from your projects; **Start Over** resets them and **Leave Demo** goes back |

**Open Folder** takes a folder that holds `manifest.json` at its root (a package) or inside a `package` folder (a form.ext project). It is opened in place: form.ext edits your files where they are and notices changes made by other editors.

**Import .formpkg** goes to the Library; see [[Manual-Library]].

**File, Open Project** (Mod+O) picks one of your projects; **File, Close Project** closes the open one.

## New

**File, New Extension** (Mod+N) opens New. It has three choices on one page.

1. **App**: FormVis, FormCut, FormWav, FormPDF, FormDeck, FormLit, Form.md, FormEncoder, FormVFX, FormMCP, FormTray or FormSkills. Arrow keys move between the cards.
2. **Starter**:
   - **Panel**: a panel that reads the open document, follows its events and changes it.
   - **Command**: a command that runs without a panel, changes the document in one step and finishes.
   - **Panel with commands**: a panel, a command that opens it, and a headless command that shares its code.
3. **Name**, and an optional **Description**. The id is made from the name (lower case, hyphens) and shown as you type.

The card beside the name says what the starter **Asks for** (in the words the app's consent dialog uses, or **Nothing that needs consent**), what it **Adds** to the app, and which of the app's calls it **Uses**.

Choose **Create Extension**. form.ext writes the project and opens its `app.js` in the Studio. Every starter does one real thing with its app and passes Check with no warning.

The palette also has **New Extension from the Hello Example**, which copies the contract kit's example.

## What a project holds

| Path in the project | What it is |
|---|---|
| README.md | What the starter does and what to do next, with a Permissions and a Screenshot section to fill in before submitting |
| package/manifest.json | The manifest |
| package/ui/index.html | The page the app loads (`entry.ui`) |
| package/ui/app.js | Your code |
| package/ui/formext.js | The SDK as plain JavaScript |
| package/ui/kit.js | Small helpers |
| package/ui/base.css | Styles on the app's own theme tokens |

Files outside `package` are yours and are never packed.

Related: [[User-Manual]] · [[Manual-Studio]]
