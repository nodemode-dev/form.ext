# Agents and MCP

form.ext's engine does every step a person does, so agents make extensions the same way: from a starter, through Check and Preview, to a signed package in the app.

## The command line

`./formext cli` covers the path: `docs` and `templates` (what each app offers), `new NAME --app formcut --starter panel`, `read`, `write` and `manifest`, `validate` (Check), `preview` (a snapshot of what a host would load), `package` (`--anyway` past code-lint errors), `import` (a folder or a `.formpkg`), `keys`, `sign`, `verify`, `entry`, `run-in-app` (add to or remove from the app's dev.json), `publish` (the submission folder, `--formportal` to send it on) and `submit` (the folder in form.ext-registry's layout, the registry's checks run from form.ext's own copy of the registry, and the `git` and `gh` commands for the pull request; `--checkout` names your own clone of the registry instead, `--ready` reports whether git and `gh` are installed and signed in, `--pull-request` forks, pushes and opens the pull request in one step). It also has `family` (every Form app, with its repository and whether its source is here), `source [app]` (`--action get`, `status`, `update`, `remove` or `list`) and `skills [app]` (`--install`, `--project`, `--checkout`). `./formext cli --help` lists every command. Answers are short text, or JSON with `--json`; failures exit non-zero with the reason in plain words. It uses a running engine with the same data folder, or runs in-process. The desktop app's frozen engine takes the same commands (`formext-engine cli ...`).

## The MCP server

`./formext mcp` serves MCP on stdio. `.mcp.json` registers it for Claude Code in this repository, `.codex/config.toml` for Codex and `.cursor/mcp.json` for Cursor. Its tools are the command line's commands under the same names (`run_in_app` with an underscore), and its resources `formext://docs/<topic>` serve the contract, the SDK source, the schema, the example and each app's API page. What an agent does appears in the open window at once through the engine's live events.

The tools added for the apps' real source and for the registry:

| Tool | What it does |
| --- | --- |
| `family` | Every Form app an extension can be made for (id, name, repository, kind, API page, starters, skills bundled here, source state), and whether formMCP, FormSkills and FormPortal are on this computer. |
| `source` | `{app, action?}`: brings the app's source onto this computer (read-only). `action` is `get` (default), `status` (no network), `update`, `remove` or `list`. |
| `source_files` | `{app, under?, glob?, limit?}`: the files of a pulled source, with sizes. |
| `source_read` | `{app, path, start?, lines?}`: one file by lines (400 by default, 2000 at most). |
| `source_search` | `{app, query, glob?, regex?, case?, limit?}`: matches with file and line. |
| `skills` | `{app, install?, project?, checkout?}`: the skills that teach one app (bundled here, in the pulled source, released through formskills-cli). `install` asks the person first. |
| `submit` | Also takes `ready` (report what the one-step pull request needs), `pull_request` (fork, push, open it; it posts publicly, so ask first) and `checkout`. |

`docs` for an app answers from the app's pulled source (`docs/EXTENSIONS.md`) when that is newer than the bundled page, and its `from` field says so.

## Connect

`./formext claude` starts Claude Code in the repository with formext (and formMCP when found) connected. `./formext agents install` registers the MCP servers and copies the skills for your account in Claude Code, Codex and Cursor, and the servers alone for Antigravity (`~/.gemini/config/mcp_config.json`) and OpenCode (`~/.config/opencode/opencode.json`); name clients to limit it, `--dry-run` shows the changes, and files are backed up first (`setup/agents.py`). `./formext agents status` reports what it found.

| Agent | For your account | In this repository | In the Studio's dock |
|---|---|---|---|
| Claude Code | `agents install` (servers and skills) | `.mcp.json` | Claude Code tab and Chat tab |
| Codex | `agents install` (servers and skills) | `.codex/config.toml` | Codex tab |
| Cursor | `agents install` (servers and skills) | `.cursor/mcp.json` | Cursor tab |
| Antigravity | `agents install` (servers only) | none | Antigravity tab |
| OpenCode | `agents install` (servers only) | none | OpenCode tab, connected to the formext tools |
| Grok Build | Not set up by `agents install` | `.mcp.json`, which Grok Build reads like Claude Code | Grok Build tab, with a private .mcp.json in its own folder |
| Ollama | Not an MCP client | none | Ollama tab runs the model chosen in Preferences, Providers |

A program that is missing has an Install button in the dock's More agents menu, and the palette has Install Claude Code, Install Codex, Install OpenCode, Install Grok Build, Install Cursor, Install Antigravity and Install Ollama: each runs the maker's install command in a new tab. On Android the dock's Termux agents tab starts Claude Code, Codex, OpenCode or Grok Build inside Termux; see [[Android]]. `./formext agents sync` regenerates the tool reference and mirrors `.claude/skills` to `.agents/skills`; `--check` exits 1 on drift.

formMCP (`formmcp mcp`) is the family hub that reaches every installed Form app's tools. It is a separate app; when it is missing its entry shows as unavailable and the formext server still works.

## The skills

- `.claude/skills/formext-harness`: using form.ext through MCP to make an extension for any Form app, from choosing the app's API calls to a signed package.
- `.claude/skills/formext-hosts`: for each of the twelve host apps, what an extension can do, which host skill explains the app and how to test live through Run in App and formMCP.
- Host skills copied from the apps under `formext-` names (`formext-formvis-driving`, `formext-formcut-mcp`, `formext-formwav-harness` and the others), with their source skills and commits in `.claude/skills/HOSTS.md`.
- `.claude/skills/formext-skillset`: changing form.ext's own code (the panes, the engine modules, the contract kit rules).

## Working from the app's real source

The app's API page says what an extension may do. The app's source says how it does it. The loop:

1. `family` to see the apps and whether formMCP, FormSkills and FormPortal are here.
2. `source {app}` for the host app (a project id works too). It pulls the source if it is not here, and answers with `docs` (read these first), `extension_host` (the files that implement the contract in that app) and `skills`. The Studio has usually pulled it already when the project was made or opened.
3. `source_read` the docs and the host files; `source_search` for a command name, a document field or an event; `source_files` to find a folder.
4. `skills {app}` for the skills that teach the app. Ask the person before `install: true`.
5. Write the extension through the contract's calls only. The source is reference: it is never built or run, and it is not copied into the extension. GPL apps (formMCP, FormSkills, FormPortal) are for reading; copying their code would put the extension under the GPL.
6. `source {app, action: "update"}` when the app has moved on.

Claude Code started from the Studio gets the pulled source as an extra directory, so the app's own skills load there too.

## In the app

The Studio's bottom panel has Terminal, Claude Code and Chat tabs. They run in the open project's folder with these servers and skills, over local-only routes (127.0.0.1) that only the form.ext window can use. In the Claude Code tab the formext and formMCP tools that only read run without asking; the others, delete, publish, submit, run_in_app and formMCP's call_app among them, ask first.

## Outside agents

An outside agent is any program that reaches form.ext from outside the app: Claude Code, Codex, Cursor, Antigravity or Grok through `./formext mcp`, any other MCP client through the engine, and `./formext cli` itself. Of the 33 MCP tools, the 19 that only read always run, except on Android, where they follow the setting too. The 14 that change something follow one setting, Settings, Developer, Outside agents:

| Setting | What happens when an outside agent changes something |
| --- | --- |
| Ask (the default) | The form.ext window asks, naming the tool and the project: Deny, Allow once, or Always allow (which switches the setting to Allowed). With no window open the call is refused; a question nobody answers is refused after two minutes. |
| Allowed | It runs without asking. |
| Blocked | It is refused. So is a change from the Studio's own Claude Code and Chat tabs: Blocked stops every agent. Reading still works. |

Only the form.ext window can change this setting. An agent, the command line or an edit of `settings.json` cannot: a hand edit puts it back to Ask, and the window says so once. The Studio's own Claude Code and Chat tabs are not outside agents and are never asked by this setting: each tab gets its own pass from the engine when the window opens it, and the pass stops working when the tab closes. Under Blocked their changes are refused like everyone else's. Claude Code's own permission prompt in the Claude Code tab (above) still applies.

## Extensions and agents in the apps

Every host with an MCP server or command line also offers `extensions_list` and `extension_command` (contract section 8), so an agent can run an extension's commands in the app, under the same consent rules as a person.

## The Assistant and FormSlot

The Assistant (View, Assistant, Mod+Shift+A) is not an MCP client: it sends a request in words to the provider chosen in Preferences, Providers (`backend/app/services/providers.py`, `backend/app/routers/assistant.py`) and runs form.ext's own commands, the same ones as the menus. It is off until turned on there.

FormSlot, the family's codebase memory for agents, ships inside Android builds as its own program reached over MCP (`backend/app/services/formslot.py`); View, FormSlot Status says whether it answers. On a computer the engine uses a `formslot` program on the PATH or the one `FORMEXT_FORMSLOT_BIN` names, and otherwise says FormSlot is not in this build.

## The contract

1. A new capability is a service in `backend/app/services/` with a route, a `./formext cli` command and an MCP tool of the same name, never a second implementation.
2. A tool that changes anything is one of the changing tools and follows the outside-agent setting; only reading tools run unasked.
3. After changing the tools, run `./formext agents sync` so the harness reference and `agents/manifest.json` follow (`--check` exits 1 on drift; CI does not run it today, so run it before a pull request).
4. Changes an agent makes are announced on `/api/live`, so the open window follows them.

Related: [[Manual-Agents-and-Assistant]] · [[Architecture]]
