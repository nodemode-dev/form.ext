# Manual: The Studio

The Studio is the editor for one project. It opens when you make or open a project.

## The tool strip

**Check**, **Preview**, **Run in App**, **Package** and **Publish**. Check fills the Problems list and the Check tab at the right; Preview opens beside the code (**Split**); Run in App, Package and Publish open as sheets over the Studio.

## Files (left)

- **Files** lists every file of the project. Files outside the package are in italics (they are not packed); a file whose type a `.formpkg` refuses carries a warning mark.
- **Search files** filters the list. **New File** (or **File, New File in Project** in the palette) asks for the **Path in the project**.
- A row's buttons **Rename** and **Delete** it. **Refresh** reads the folder again.
- The **Library** tab beside Files is the Library; see [[Manual-Library]].

## The code editor (middle)

- CodeMirror 6 with JavaScript, TypeScript, JSON, CSS, HTML and Markdown; search and replace (Mod+F), completion, folding and JSON linting.
- Each open file is a tab with its own undo history and cursor; tabs come back after a reload.
- Images open as a picture; other binary files show their size.
- **Save File** (Mod+S) saves the open file; **Save All Files** (Mod+Alt+S) saves all; **Close File** closes it and asks **Save the changes, then close** or **Discard the changes** when it has changes. Closing the window or quitting with unsaved work, in this project or another, asks **Save all files, then close** or **Discard the changes**; Cancel stays.
- When a file changes on disk (another editor, an agent): a file with no unsaved changes updates in place; one with changes shows a bar with **Load Disk Version** or **Keep Mine**. **Save File** asks before it overwrites the version on disk; **Save All Files** leaves such a file unsaved and opens it.

## The inspector (right)

**Manifest** is a form for `manifest.json`. **Edit, Edit Manifest** (or the button **Open manifest.json in the editor**) opens the JSON. The form and the JSON are one: a change in the form is an edit in the JSON (Mod+Z in the JSON undoes it), and a change typed in the JSON shows in the form. While the JSON does not parse, the form waits and shows the parser's message.

The form has three tabs, with **JSON** beside them to open the file:

| Tab | Fields |
|---|---|
| **Details** | **Package** (name, id, product, kind, version, author, licence), **Compatibility** (minimum app version), **Description**, **Entry** (entry page, **Homepage**, **Support**, both `https://` addresses), **Extension API** (must be 1; **Set to 1** fixes it) and **Native code** (API 1 hosts refuse native extensions; keep it off) |
| **Permissions** | Each permission with the words the app's consent dialog shows |
| **Panels and Commands** | **Add Panel** (id, title, **Dock** or **Dialog**) and **Add Command** (id, title, the panel it opens or **Headless**) |

Renaming a panel's id renames it in the commands that open it; removing a panel turns those commands headless.

**Check** in the inspector shows the last check and **What Check reads**; see [[Manual-Preview-and-Check]].

## The bottom panel

**Show or hide the panel** folds it. Its tabs:

| Tab | What it shows |
|---|---|
| **Problems** | Check's findings; click one to open its line |
| **Host calls** | Every message between the extension and the simulated host during Preview |
| **Output** | Messages from builds, runs and publishing; **Clear the output** empties it |
| **Terminal** | A real shell in the project's folder, plus Claude Code, Chat and other agents; see [[Manual-Agents-and-Assistant]] |

**View, Terminal** (Mod+J) opens and closes the Terminal tab.

## The project card

The project card shows the host app's source on its Source line (not here, fetching, the commit, or failed) with one button: **Get**, **Update** or **Retry**. form.ext pulls the app's source into its data folder when you make or open a project, read-only, so you and your agent can read how the app really works.

Related: [[User-Manual]] · [[Manual-Preview-and-Check]]
