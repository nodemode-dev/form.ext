# Branching Model

How branches, pull requests and releases work in form.ext. One owner and a co-owner, so the process is light: a protected main and short-lived work branches, with every change landing through a pull request.

## The branches

```
main ────●──────────●──────────●──────── the release branch; formcompiler builds releases from it
          \        /  \        /
           fix/...     feat/...           work branches, short-lived, deleted after merge
```

| Branch | Role | Rules |
|---|---|---|
| `main` | The release branch, releasable at any merge | Receives pull requests only. CI (`ci.yml`) must pass. |
| `feat/<area>-<slug>` | New capability, often named for its version (`feat/android-suite-0.15.0`) | Branch from main, pull request back to main. |
| `fix/<area>-<slug>` | A fix (`fix/android-build-0.15.1`) | Branch from main, pull request back to main. |
| `docs/<slug>` | README, manual, wiki only | Branch from main, pull request back to main. |
| `chore/<slug>` | Tooling, dependencies, CI | Branch from main, pull request back to main. |
| `bot/<name>` | Pull requests opened by the family's formadaptor bot | Reviewed and merged like any other. |

## Workflow

1. `git switch main && git pull`, then `git switch -c fix/<area>-<slug>`.
2. Commit in small steps. Subject format: `type(area): summary`, for example `fix(android): ...`. nodemode-ai's own work has one author and committer, `nodemode-ai <mackin@nodemode.ai>`; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased. No trailers. No emoji.
3. Push and open a pull request into main.
4. Merge with a **merge commit**. Do not squash or rebase, so the branch's commits stay as written.
5. Delete the branch.

## Releasing and tags

A version ends with `chore(release): X.YY.Z`, which raises every version site and adds the CHANGELOG section (see [[Releasing]] in the wiki). formcompiler builds the release. Versions are `X.YY.Z`, and a tag reads `v` then the version, always with dots (`v0.8.0`), on main only.

## Keeping branches healthy

- Merge main into your branch when it drifts; resolve conflicts on the branch.
- Branches live days, not weeks.
- History on main is never rewritten once pushed.
