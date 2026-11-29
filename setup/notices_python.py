import email.parser
import hashlib
import importlib.metadata as md
import os
import re
import zipfile
from typing import Dict, Iterable, List, Optional, Set, Tuple

from packaging.markers import default_environment
from packaging.requirements import Requirement

LICENCE_NAME = re.compile(r"^(licen[cs]e|copying|notice|authors|copyright)", re.IGNORECASE)
LICENCE_DIR = re.compile(r"(^|/)licen[cs]es?/", re.IGNORECASE)
CODE_SUFFIXES = (".py", ".pyc", ".pyi", ".so", ".dylib", ".pyd", ".dll")
TARGETS = (
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "platform_machine": "arm64"},
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "platform_machine": "x86_64"},
    {"sys_platform": "linux", "platform_system": "Linux", "os_name": "posix", "platform_machine": "x86_64"},
    {"sys_platform": "win32", "platform_system": "Windows", "os_name": "nt", "platform_machine": "AMD64"},
)
Root = Tuple[str, frozenset, Optional[str]]


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _environments(extras: Iterable[str]) -> List[dict]:
    base = {**default_environment(), "python_version": "3.12", "python_full_version": "3.12.0",
            "implementation_name": "cpython", "platform_python_implementation": "CPython"}
    return [{**base, **target, "extra": extra} for target in TARGETS for extra in ("", *extras)]


def ships(requirement: Requirement, extras: Iterable[str] = ()) -> bool:
    if requirement.marker is None:
        return True
    return any(requirement.marker.evaluate(env) for env in _environments(extras))


def requirement_roots(path: str) -> List[Root]:
    roots = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            text = line.split("#", 1)[0].strip()
            if not text:
                continue
            req = Requirement(text)
            pins = [spec.version for spec in req.specifier if spec.operator == "=="]
            if ships(req):
                roots.append((norm(req.name), frozenset(req.extras), pins[0] if pins else None))
    return roots


class Wheel:
    def __init__(self, path: str) -> None:
        with zipfile.ZipFile(path) as archive:
            info = next(n for n in archive.namelist() if re.match(r"^[^/]+\.dist-info/METADATA$", n))
            folder = info.rsplit("/", 1)[0] + "/"
            self.metadata = email.parser.Parser().parsestr(archive.read(info).decode("utf-8", "replace"))
            self._files = [(name[len(folder):], archive.read(name).decode("utf-8", "replace"))
                           for name in sorted(archive.namelist()) if name.startswith(folder) and _licence_path(name[len(folder):])]
        self.version = self.metadata["Version"]
        self.requires = self.metadata.get_all("Requires-Dist") or []

    def licence_files(self) -> List[Tuple[str, str]]:
        return _unique(self._files)


def wheels_in(folder: Optional[str]) -> Dict[Tuple[str, str], Wheel]:
    found: Dict[Tuple[str, str], Wheel] = {}
    if not folder or not os.path.isdir(folder):
        return found
    for name in sorted(os.listdir(folder)):
        if name.endswith(".whl"):
            wheel = Wheel(os.path.join(folder, name))
            found.setdefault((norm(wheel.metadata["Name"]), wheel.version), wheel)
    return found


def _licence_path(text: str) -> bool:
    base = text.rsplit("/", 1)[-1]
    return not text.endswith(CODE_SUFFIXES) and bool(LICENCE_NAME.match(base) or LICENCE_DIR.search(text))


def _unique(files: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    picked, seen = [], set()
    for name, body in files:
        digest = hashlib.sha256(body.encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            picked.append((name, body))
    return picked


def licence_files(dist) -> List[Tuple[str, str]]:
    if isinstance(dist, Wheel):
        return dist.licence_files()
    files = []
    for path in sorted(dist.files or [], key=str):
        text = str(path).replace("\\", "/")
        if not _licence_path(text):
            continue
        try:
            files.append((text, dist.locate_file(path).read_text(encoding="utf-8", errors="replace")))
        except OSError:
            continue
    return _unique(files)


def lookup(name: str, version: Optional[str], wheels: Dict[Tuple[str, str], Wheel]):
    try:
        dist = md.distribution(name)
        if version is None or dist.version == version:
            return dist
    except md.PackageNotFoundError:
        pass
    matches = [w for (n, v), w in sorted(wheels.items()) if n == name and (version is None or v == version)]
    return matches[-1] if matches else None


def closure(roots: List[Root], wheels: Dict[Tuple[str, str], Wheel], missing: Optional[Set[str]] = None) -> Dict[Tuple[str, str], object]:
    found: Dict[Tuple[str, str], object] = {}
    done: Set[Tuple[str, frozenset, Optional[str]]] = set()
    queue: List[Root] = list(roots)
    while queue:
        item = queue.pop()
        if item in done:
            continue
        done.add(item)
        name, extras, version = item
        dist = lookup(name, version, wheels)
        if dist is None:
            if missing is not None:
                missing.add(f"{name} {version}" if version else name)
            continue
        found[(name, dist.version)] = dist
        for text in dist.requires or []:
            req = Requirement(text)
            if ships(req, extras):
                queue.append((norm(req.name), frozenset(req.extras), None))
    return found


def licence_of(dist) -> str:
    meta = dist.metadata
    for value in (meta.get("License-Expression"), meta.get("License")):
        if value and len(value) < 120 and "\n" not in value.strip():
            return value.strip()
    classifiers = [c.rsplit("::", 1)[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License ::")]
    return ", ".join(classifiers) or "see the licence text"


def source_of(dist) -> str:
    meta = dist.metadata
    urls = [u.split(",", 1)[-1].strip() for u in meta.get_all("Project-URL") or []]
    return meta.get("Home-page") or (urls[0] if urls else f"https://pypi.org/project/{meta['Name']}/")
