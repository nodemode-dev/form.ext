# Releasing

formcompiler builds and publishes form.ext (its formai-build workflow builds the desktop apps from the release commit; its experimental android extra builds the APK with `setup/build_android`). This repository never uploads a release itself.

1. Versions are `X.YY.Z` (one digit, 1 to 99, one digit), written `vX.YY.Z` with dots. Raise the version in every site in one commit. The last release commit, `chore(release): 0.15.1` (`git show --stat 664d8e5`), touched exactly: `CHANGELOG.md`, the two badges in `README.md`, `backend/app/__init__.py`, `frontend/package.json` and `frontend/package-lock.json`, `frontend/src/shell/version.ts`, `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` and `src-tauri/tauri.conf.json`. The "Current build version" line of `android/HASHOUT_LOG.md` is kept current by the version's own commits. `setup/family.spec.json` is the family's mirror, refreshed by the formadaptor bot, not by the release. The demo's health answer in `frontend/src/demo/engine/router.ts` and the built demo (`demo/assets/formext.js`) move only when the demo is rebuilt as `demo/README.md` says; they still say 0.14.0. `sdk/package.json` moves only when the SDK changes.
2. Refresh the app API copies in `docs/apps/` from each app's `docs/EXTENSIONS.md` with `cp`, and the contract kit in `contract/` and `sdk/src/` from the kit, when they changed.
3. `./formext build`, `./formext freeze` (its self-check must pass) and `./formext desktop build`.
4. Commits of nodemode-ai's own work, the release commit among them, have one author and committer, `nodemode-ai <mackin@nodemode.ai>`, and no trailers. A contributor's commits, a chat's or agent's made for one included, carry the contributor's own name and GitHub email and are never re-authored, re-signed, squashed or rebased. The release commit is `chore(release): X.YY.Z`, written without the v (`chore(release): 0.15.1`).
5. Every shipped dependency has its row in `NOTICE.md`; GPL stays out of the bundle. `setup/notices.py --check` runs in CI.
6. Add the version's section at the top of `CHANGELOG.md` (`## vX.YY.Z · YYYY-MM-DD`), with what was checked and what was not run.
7. The work lands on a branch (`fix/...`, `feat/...`), and the pull request into main is merged with a merge commit, never squashed; the owner pushes and merges with the family's fpush flow. CI must be green on the merge.
8. formcompiler builds the release from main. Tags in this repository read `vX.YY.Z` with dots; the newest one here is `v0.8.0`, so later versions are not tagged in this repository.

See `.docs/BRANCHING.md` and [[Development-Workflow]].
