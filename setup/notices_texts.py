import os
import re
from typing import List, Optional, Tuple

TEXTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "licence_texts")
SOURCE = "SOURCE.txt"
FILE_URL = re.compile(r"^\s+(\S[^:]*): (https?://\S+)$")
RECONSTRUCTED = re.compile(r"^reconstructed from SPDX ([^\s,]+)")


def folder(kind: str, name: str, version: str) -> str:
    return os.path.join(TEXTS, kind, f"{name}-{version}")


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def note_for(source_text: str, packaging: str) -> str:
    lines = source_text.splitlines()
    origins = [f"{m.group(1)} from {m.group(2)}" for m in map(FILE_URL.match, lines) if m]
    first = lines[0] if lines else ""
    rebuilt = RECONSTRUCTED.match(first)
    if rebuilt:
        return (f"{packaging} carries no licence file and none exists upstream; the text below is reconstructed "
                f"from the SPDX {rebuilt.group(1)} text ({'; '.join(origins)}), with the copyright holders named in its metadata.")
    return f"{packaging} carries no licence file; the texts below are its upstream licence files: {'; '.join(origins)}."


def vendored(kind: str, name: str, version: str, packaging: str) -> Optional[Tuple[List[Tuple[str, str]], str]]:
    where = folder(kind, name, version)
    source = os.path.join(where, SOURCE)
    if not os.path.isfile(source):
        return None
    names = sorted(n for n in os.listdir(where) if n != SOURCE and os.path.isfile(os.path.join(where, n)))
    if not names:
        return None
    return [(n, _read(os.path.join(where, n))) for n in names], note_for(_read(source), packaging)


def kept_packages() -> List[Tuple[str, str]]:
    if not os.path.isdir(TEXTS):
        return []
    return sorted((kind, entry) for kind in os.listdir(TEXTS) if os.path.isdir(os.path.join(TEXTS, kind))
                  for entry in os.listdir(os.path.join(TEXTS, kind)) if os.path.isdir(os.path.join(TEXTS, kind, entry)))
