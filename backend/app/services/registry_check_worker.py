"""The child side of a registry check: loads a registry clone's tools/check.py and runs it on one folder.

It runs in its own process, started by registry_check.run, and imports nothing from the engine. It writes one JSON
answer to the file it is given; whatever the script prints goes to this process's own output, which the engine keeps.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

MODULE = "formext_registry_check"
USAGE = "usage: registry-check SCRIPT CHECKOUT FOLDER INDEX_URL ANSWER"


def _check(script: Path, checkout: Path, folder: Path, url: str) -> dict:
    sys.path[:0] = [str(checkout / "tools"), str(checkout / "contract" / "tools")]
    spec = importlib.util.spec_from_file_location(MODULE, script)
    if spec is None or spec.loader is None:
        return {"error": f"{script} cannot be imported"}
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    probe = module.Result("published index")
    published = module.published_index(url or None, probe)
    blocked, _ = module.registry.load_blocklist()
    result = module.check_extension(folder, SimpleNamespace(skip_npm=False), published, None, True, blocked)
    return {
        "name": str(result.name),
        "passed": [str(p) for p in result.passed],
        "errors": [str(e) for e in result.errors],
        "notes": [str(n) for n in result.notes],
        "probe_notes": [str(n) for n in probe.notes],
    }


def _answer(script: Path, checkout: Path, folder: Path, url: str) -> dict:
    try:
        return _check(script, checkout, folder, url)
    except SystemExit as e:
        return {"error": f"it exited with {e.code!r}"}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 5:
        print(USAGE, file=sys.stderr)
        return 2
    if getattr(sys, "frozen", False):
        for name in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
            os.environ.pop(name, None)
    script, checkout, folder, url, answer = args
    out = _answer(Path(script), Path(checkout), Path(folder), url)
    sys.stdout.flush()
    sys.stderr.flush()
    Path(answer).write_text(json.dumps(out), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
