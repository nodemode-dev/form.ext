# Troubleshooting

Real failure modes, from `docs/MANUAL.md` (When something goes wrong), the CHANGELOG and the HASHOUT logs, each with its fix. `./formext doctor` checks the toolchain, the installs and the ports first.

| Symptom | Cause | Fix |
|---|---|---|
| The status bar says the engine is not reachable | The engine is not running, or its port changed | Start it with `./formext` (or `backend/boot_backend`); View, Reconnect to the Engine tries again |
| The app does not show the extension after Run in App | The app has not reread its dev.json, or it refuses the package | Run in App says whether the project is listed and why the app would refuse it. Focus the app's window (it checks every 2 s) or use its Reload Extensions. Leave `minimum_app` out for an unreleased app build |
| A call fails with -32001 | The manifest does not ask for that permission, or the person chose Not Now | Add the permission; Check lists undeclared calls |
| Nothing happens in the frame | The CSP blocks inline scripts | Move scripts into a file; Check reports them |
| Package refused | Contract or code errors | Fix Check's errors, or choose Package Anyway for code errors |
| Not reproducible | A file changed while it was packed (a watcher or a build step writing into the package folder) | Stop the writer and build again; Reproduce lists the files that differ |
| The Registry shelf is empty with "This build trusts no registry key yet" | `backend/app/registry_keys.txt` holds no key and `FORMEXT_REGISTRY_PUBKEY` is unset | Use a build with the registry key, or the developer setting `registry.developer` (cards are then not Verified) |
| "The registry is private or not published yet" | GitHub answered 404, 401 or 403 | Set `GITHUB_TOKEN` or `FORMEXT_GITHUB_TOKEN` while the registry is private |
| Open pull request stays disabled | The checks fail, a placeholder line is left in README.md or LICENSE, or `git` or `gh` is missing or signed out | `./formext cli submit [id] --ready` says what is missing; `gh auth login --web` once |
| The registry's checks stop after five minutes | The registry's tools/check.py ran past the limit | Raise `FORMEXT_REGISTRY_CHECK_TIMEOUT` (seconds) |
| Linux AppImage stopped at start on Wayland (before v0.14.0) | The AppImage's own libwayland was older than the system's Mesa needs | Update; `FORMEXT_BUNDLED_WAYLAND=1` keeps the bundled libraries |
| Claude Code or Chat refused on Windows (before v0.14.0) | Instructions, a path with a space or the first prompt held characters cmd reads | Update; instructions now go in a private file |
| The Terminal tab did not open on Windows (before v0.14.0) | `COMSPEC` was quoted, empty or wrong | Update; it falls back to `cmd.exe`, then PowerShell |
| The Windows installer stopped with an error (before v0.14.0) | A running engine held its files | Update; the installer now stops the engine first |
| The Android build stopped fetching Chaquopy's runtime (v0.15.0) | Maven Central turned the download away | Fixed in v0.15.1: Google's mirror is tried, checked against a pinned SHA-256 |
| The Android build's notices step stopped with "No module named 'packaging'" (v0.15.0) | The build venv lacked `packaging` | Fixed in v0.15.1 |
| Run or Send on Android reaches no app | The host apps do not yet read form.ext's served extensions or accept a shared package; or the apps are signed with different keys | A known gap on the hosts' side; the Run pane says when an app is signed differently |
| The formmcp server shows as failed in an agent | formMCP is a separate app and is not installed | Install it with FormPortal and run `./formext agents install` again; everything else works without it |

## Related

[[Getting-Started]] · [[Development-Workflow]] · [[Android]]
