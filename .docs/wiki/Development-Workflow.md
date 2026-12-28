# Development Workflow

How changes are made in form.ext. The branch model and tag format are in `.docs/BRANCHING.md`; the release steps are on [[Releasing]].

## Conventions

- **HASHOUT logs, not comments.** Code carries near-zero comments and no commented-out code. Context goes in the living logs: `frontend/HASHOUT_LOG.md`, `backend/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md`, `android/HASHOUT_LOG.md`, `demo/HASHOUT_LOG.md` and one per pane folder (for example `frontend/src/panes/studio/HASHOUT_LOG.md`). Read the log before editing that part. Planning documents (DEV_PLAN, BUILD_NOTES, TEST_PLAN, the root HASHOUT_LOG) ship in the planning sidecar, not in this tree.
- **Surgical edits.** Hand-made edits only; no codemods, no scripted text replacement.
- **Zero flash.** Every container exists in its final layout before the first paint, and script fills it in place. Every `z-index` comes from a layer token in `frontend/src/styles/tokens.css`. Icons are inline `currentColor` SVG; no icon libraries.
- **Versions** are `X.YY.Z`, written `vX.YY.Z` with dots.
- **Commits** of nodemode-ai's own work have one author and committer, `nodemode-ai <mackin@nodemode.ai>`. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased. No attribution trailers (`CLAUDE.md`, Commits). Subjects follow `type(area): summary`.
- **Text rules.** No emoji; no em dash in Markdown.
- **Licences.** Every dependency that ships gets a row in `NOTICE.md`; GPL stays out of the distributed bundle.
- **The contract kit** in `contract/` is vendored: change it in the kit first, then copy it here.
- **Tests** live in `tests/` folders and follow the five rules in `docs/TESTING.md`; a change in behaviour updates its tests in the same pull request.

## Running the checks locally

```bash
./formext test            # interface (vitest) and engine (pytest)
./formext test unit       # interface only
./formext test engine     # engine only
./formext agents sync --check
python3 -I setup/hosts.py --family setup/family.spec.json --check
```

## What CI runs

`.github/workflows/ci.yml` runs on pushes to main and on every pull request:

| Job | What it runs |
|---|---|
| frontend | `npm ci`, then `npm run build` (type check and build) in `frontend/` |
| engine | `python formext_engine.py --selfcheck` in `backend/` (every router imports, the contract kit and the frontend are present), and `setup/hosts.py --check` against `setup/family.spec.json` |
| test | `./formext test unit`, `./formext test engine`, and `setup/notices.py --check` |

`.github/workflows/wiki.yml` publishes `.docs/wiki` to the GitHub wiki on pushes to main that touch it.

CI does not run `./formext agents sync --check`; run it yourself after changing tools or skills.

## Pull requests

Branch from main (`feat/...`, `fix/...`, `docs/...`), keep one subject per branch, open a pull request into main, and merge it with a merge commit. The owner pushes and merges. Packaging and releases are left to formcompiler.

## Related

[[Getting-Started]] · [[Releasing]] · [[Troubleshooting]]
