# Manual: Agents, the Terminal and the Assistant

form.ext can be driven by AI agents as well as by hand: Claude Code, Codex, OpenCode, Grok Build, Cursor and Antigravity use the same engine you do, and whatever an agent changes appears in the open window at once.

## The Terminal tab

**View, Terminal** (Mod+J) opens the Terminal tab of the Studio's bottom panel, in the open project's folder. It holds:

| Tab | What it is |
|---|---|
| A shell | A real terminal; **View, New Terminal** adds another |
| **Claude Code** (**View, Claude Code**) | `claude` with the formext and formMCP servers connected and the skills available. Tools that only read run without asking; every other tool asks first |
| **Chat with Claude** (**View, Chat with Claude**) | A conversation with Claude Code, with tool chips and permission cards |
| Codex, OpenCode, Grok Build, Cursor, Antigravity | Each opens in its own tab when the program is installed, connected to the formext tools |
| Ollama | Runs the model chosen for Ollama in Preferences, Providers |

A program that is not installed has an **Install** button in the panel's More agents menu, and the Command Palette has **Install Claude Code**, **Install Codex**, **Install OpenCode**, **Install Grok Build**, **Install Cursor**, **Install Antigravity** and **Install Ollama**. One click runs the maker's own install command in a new tab, with the command shown, and opens the program when it is done.

On Android agents run in Termux; see [[Manual-Android]].

## Agents outside form.ext

To use form.ext from an agent you start yourself, run `./formext agents install` once from the repository (or connect the MCP server shown in Preferences, Developer, **MCP server**). Then ask the agent, for example, "make a FormWav extension that does X".

Preferences, Developer, **Outside agents** decides what happens when such an agent changes something, and on Android also when it reads:

| Choice | What happens |
|---|---|
| **Ask** (default) | The window asks, naming the tool and the project: **Deny**, **Allow once**, or always allow (which switches the setting to Allowed). With no window open, or no answer in two minutes, the call is refused |
| **Allowed** | It runs without asking |
| **Blocked** | It is refused, and so are changes from the Studio's own Claude Code and Chat tabs. Reading still works |

Only the form.ext window can change this setting.

## Providers and the Assistant

The Assistant (**View, Assistant**, Mod+Shift+A) takes a request in words and runs form.ext's own commands, the same ones as the menus, through a language model. It is off until you set it up.

1. Open **Preferences** (Mod+,), **Providers**.
2. Pick a provider: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible address with **Add Custom**.
3. Paste its **Key** and choose **Save Key** (**Clear** removes it). Keys stay in the system keychain, or in form.ext's encrypted keys file where there is none, and go only to that provider. Ollama and LM Studio on your computer usually need no key.
4. **List Models**, then pick a **Model**.
5. Turn on the **Assistant** switch, and open it from the View menu. **Remove This Provider** deletes a provider you added.

## FormSlot

**View, FormSlot Status** says whether FormSlot, the family's codebase memory for agents, answers. It ships inside the Android app; on a computer it is used only when a `formslot` program is installed.

Related: [[User-Manual]] · [[Manual-Menus-and-Preferences]] · [[Agents-and-MCP]]
