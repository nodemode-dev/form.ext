# Manual: Menus, shortcuts and Preferences

Mod is Cmd on macOS and Ctrl elsewhere. Keys without a modifier never fire while you type in a field or in the editor.

## Menus

On macOS these are in the system menu bar; on Linux and Windows they are in form.ext's own titlebar (and in a browser, in the title row). Every item is also in the Command Palette.

| Menu | Items |
|---|---|
| **form.ext** | **About form.ext**, **Preferences...** (Mod+,) |
| **File** | **Home** (Mod+Shift+H); **New Extension** (Mod+N), **Open Project** (Mod+O), **Open Folder** (Mod+Shift+O), **Import .formpkg**; **Save File** (Mod+S), **Save All Files** (Mod+Alt+S), **Close File**, **Close Project** |
| **Edit** | **Undo** (Mod+Z), **Redo** (Mod+Shift+Z), **Cut** (Mod+X), **Copy** (Mod+C), **Paste** (Mod+V), **Select All** (Mod+A); **Edit Manifest** |
| **View** | **Command Palette** (Mod+K), **Toggle Light and Dark Theme** (Mod+Shift+L), **Reconnect to the Engine**; **Zoom In** (Mod+=), **Zoom Out** (Mod+-), **Actual Size** (Mod+0); **Terminal** (Mod+J), **New Terminal**, **Claude Code**, **Chat with Claude**; **Assistant** (Mod+Shift+A), **FormSlot Status** |
| **Project** | **Check Project** (F7), **Run in App (or Stop)** (F5), **Reload Extension in App**; **Preview: Reload the extension**, **Preview: Undo the last simulated step**; **Library: Registry**, **Library: Compare Builds**, **Library: Import .formpkg** |
| **Package** | **Build Package**, **Check Package Reproducibility**, **Sign Package**, **New Publisher Key** |
| **Publish** | **Prepare Submission for formai.studio**, **Submit to Registry** |
| **Help** | **Docs: form.ext Manual**, **Docs: Extension Contract**, **Docs: SDK reference**; **Docs: Search**; **Demo: Start Over with the Sample Projects**, **Leave the Demo** |

## Other shortcuts

| Keys | What it does |
|---|---|
| Mod+Shift+P | Command Palette (same as Mod+K) |
| Mod+1 | Go to Home |
| Mod+2 | Go to Docs |
| Mod+3 | Go to New |
| Mod+4 | Go to Run in App |
| Mod+5 | Go to Package |
| Mod+6 | Go to Studio |
| Mod+7 | Go to Preview |
| Mod+8 | Go to Publish |
| Mod+9 | Go to Check |
| Mod+F | Find and replace in the open file |
| Enter, Shift+Enter, Escape | In Docs search: next match, previous match, clear |

The Library has a Go to Library command in the palette but no number key.

## Preferences

Open with **Preferences...** (Mod+,) or the gear in the title row. A change is saved to `settings.json` in the data folder as you make it. Sections:

| Section | Settings |
|---|---|
| **General** | **New extensions**: **Author**, **Licence**, **App for New**. **Settings storage**: **Data folder** |
| **Interface** | **Theme** (26 themes, six light, including FORM-DARK and AMOLED Black for OLED screens) and the accent colour; **Interface size** (50 to 200 percent); **Desktop app**: **Add to the applications menu (AppImage)** (Linux AppImage); **Window**: Use the desktop's titlebar (Linux) |
| **Editor** | **Code editor**: **Font size**, **Tab size**, **Wrap long lines** |
| **Preview** | **Simulated app**: **Theme** and **Consent** defaults |
| **Publishing** | **Signing**: the default **Publisher key** |
| **Registry** | **Index address** and **Registry checkout** (your own clone of form.ext-registry) |
| **FormPortal** | **Run in App**: **FormPortal folder** and **FormPortal command line** |
| **Providers** | The language model provider and the Assistant; see [[Manual-Agents-and-Assistant]] |
| **Developer** | **Developer mode** (reads an unsigned registry index when no key is trusted); **Outside agents**: the **MCP server** command and **Ask**, **Allowed** or **Blocked** |
| **About** | The version and **Licences and notices** |

`docs/MANUAL.md` still says Preferences has eight sections; the app has the ten above.

Related: [[User-Manual]]
