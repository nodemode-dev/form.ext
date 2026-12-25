from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import time
import zipfile
import zlib
from pathlib import Path

from app.services import paths, portal, registry, registry_check, settings, sources
from app.services.bus import bus
from app.services.keys import keys
from app.services.package import DEFAULT_URL, formpkg, packages
from app.services.validate import schema_errors, validate_folder
from app.services.workspace import HIDDEN, NotFound, WorkspaceError, workspace

PLAIN = {
    "document": "read and change the open document",
    "apps": "open, quit and control other Form apps",
    "files-read": "open files you choose",
    "files-write": "save files where you choose",
    "network": "reach the internet",
    "models": "use local models",
    "native-code": "run native code",
    "fcite.addon": "use the Form apps it names on this computer",
}
SITE = "https://formai.tools/extensions/"
EXT_PREFIX = "package.schema.json#/$defs/"


def _schema(name: str) -> dict:
    return json.loads((paths.contract_dir() / "schema" / name).read_text(encoding="utf-8"))


def _index_schema() -> dict:
    index = _schema("extensions.schema.json")
    package = _schema("package.schema.json")
    defs = index.setdefault("$defs", {})
    for key, value in (package.get("$defs") or {}).items():
        defs[f"pkg-{key}"] = value

    def local(node):
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith(EXT_PREFIX):
                node = {**node, "$ref": f"#/$defs/pkg-{ref[len(EXT_PREFIX):]}"}
            return {k: local(v) for k, v in node.items()}
        if isinstance(node, list):
            return [local(v) for v in node]
        return node

    return local(index)


def index_problems(index: dict) -> list[str]:
    schema = _index_schema()
    found = [message.replace("manifest", "index", 1) if message.startswith("manifest") else message for _path, message in schema_errors(schema, schema, index)]
    for i, entry in enumerate(index.get("packages") or []):
        if isinstance(entry, dict) and entry.get("native") is True and "signature" not in entry:
            found.append(f"packages[{i}].signature is required for a native package")
        sig = entry.get("signature") if isinstance(entry, dict) else None
        if isinstance(sig, dict) and not any(p.get("id") == sig.get("publisher") for p in index.get("publishers") or [] if isinstance(p, dict)):
            found.append(f"packages[{i}] is signed by {sig.get('publisher')}, which publishers does not list")
    return found


def submissions_dir() -> Path:
    return paths.sub("submissions")


def _folders(pid: str, manifest: dict) -> list[Path]:
    shared = submissions_dir() / f"{manifest['id']}-{manifest['version']}"
    return [shared, shared.with_name(f"{shared.name}-{pid}")]


def _folder(pid: str, manifest: dict) -> Path:
    shared, own = _folders(pid, manifest)
    return shared if _read_record(shared / "submission.json").get("project") in (None, pid) else own


def _is_of(pid: str, record: dict) -> bool:
    return record.get("project") == pid and float(record.get("prepared_at") or 0) >= workspace.created(pid)


def _pick_key(kid: str) -> dict | None:
    listed = keys.list()
    if kid:
        return next((k for k in listed if k["id"] == kid), None) or keys.get(kid)
    preferred = str(settings.value("publisher") or "")
    return next((k for k in listed if k["id"] == preferred), None) or (listed[-1] if listed else None)


def _readme(entry: dict, publishers: list[dict], package_name: str) -> str:
    perms = entry.get("permissions") or []
    lines = [
        f"# {entry['name']} {entry['version']}",
        "",
        entry.get("description") or "",
        "",
        "A Form extension submitted to formai.tools, made with form.ext.",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Id | `{entry['id']}` |",
        f"| App | {portal.app_name(entry['product'])} (`{entry['product']}`) |",
        f"| Kind | `{entry['kind']}` |",
        f"| Version | {entry['version']} |",
        f"| Author | {entry['author']} |",
        f"| Licence | {entry['licence']} |",
        f"| Extension API | {entry.get('api', 'not stated')} |",
        f"| Minimum app version | {entry.get('minimum_app', 'any')} |",
        f"| Package | `{package_name}` |",
        f"| Size | {entry['bytes']} bytes |",
        f"| SHA-256 | `{entry['sha256']}` |",
        f"| Address in the index | {entry['url']} |",
        "",
        "## What it may do",
        "",
    ]
    lines += [f"- `{p}`: {PLAIN.get(p, p)}" for p in perms] or ["- Nothing beyond its own panel: it asks for no permission."]
    lines += ["", "## Signature", ""]
    sig = entry.get("signature")
    if sig:
        pub = next((p for p in publishers if p.get("id") == sig.get("publisher")), {})
        lines += [
            f"Signed with Ed25519 by `{sig['publisher']}` ({pub.get('name', sig['publisher'])}). The signature is over the package file's exact bytes.",
            "",
            f"Public key (base64): `{pub.get('public_key', '')}`",
        ]
    else:
        lines += ["Not signed. FormPortal installs it as a script extension; a publisher key in form.ext's Package pane signs the next submission."]
    lines += [
        "",
        "## Files in this folder",
        "",
        f"- `{package_name}`: the deterministic package; the same source always gives the same SHA-256.",
        "- `entry.json`: the package's entry for the `packages` list of `extensions.json`.",
        "- `extensions.json`: a one-package index (with its publisher when signed) that passes `extensions.schema.json`, for trying the entry with FormPortal or a local copy of the site.",
        "- `README.md`: this file.",
        "- `submission.json`: form.ext's own record of the submission (project, build, when it was prepared); the site does not need it.",
        "",
        "## Submitting",
        "",
        f"Send the folder to formai.tools ({SITE}). The site serves the package at the address above and adds `entry.json` to its extension index; FormPortal then lists it for {portal.app_name(entry['product'])} and checks the SHA-256{' and the signature' if sig else ''} before it installs it.",
        "",
    ]
    return "\n".join(lines)


def _is_id(value) -> bool:
    return isinstance(value, str) and bool(formpkg.ID_RE.match(value))


def _is_version(value) -> bool:
    return isinstance(value, str) and bool(formpkg.VERSION_RE.match(value))


def _latest_submission(pid: str) -> dict | None:
    manifest = workspace.manifest(pid)
    if not _is_id(manifest.get("id")) or not _is_version(manifest.get("version")):
        return None
    records = {folder: _read_record(folder / "submission.json") for folder in _folders(pid, manifest)}
    folder = next((f for f, record in records.items() if _is_of(pid, record)), None)
    if folder is None:
        return None
    data = records[folder]
    data["folder"] = str(folder)
    data["files"] = sorted(p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith("."))
    data["stale"] = _source_changed(pid, data)
    return data


def _source_changed(pid: str, data: dict) -> bool:
    package = workspace.package_dir(pid)
    try:
        with zipfile.ZipFile(Path(data["folder"]) / str(data.get("package"))) as z:
            sent = {i.filename: (i.file_size, i.CRC) for i in z.infolist()}
        now = {p.relative_to(package).as_posix(): p for p in formpkg.files_of(package)[0]}
        if sent.keys() != now.keys() or any(p.stat().st_size != sent[rel][0] for rel, p in now.items()):
            return True
        return any(zlib.crc32(p.read_bytes()) != sent[rel][1] for rel, p in now.items())
    except (OSError, zipfile.BadZipFile):
        return True


def status(pid: str) -> dict:
    project = workspace.get(pid)
    manifest = project["manifest"]
    default = DEFAULT_URL.format(id=manifest.get("id", "id"), version=manifest.get("version", "0.0.0"))
    return {
        "project": pid,
        "manifest": {k: manifest.get(k) for k in ("id", "name", "product", "version", "kind", "author", "licence", "permissions", "description", "minimum_app", "api", "native", "homepage", "support")},
        "default_url": default,
        "keys": keys.list(),
        "publisher": settings.value("publisher") or "",
        "submission": _latest_submission(pid),
        "submissions_dir": str(submissions_dir()),
        "registry": {
            "submission": registry_submission(pid),
            "linked": project["linked"],
            "missing": _missing_texts(pid) if project["package_prefix"] else [],
            "folder": str(registry_root() / "extensions" / str(manifest.get("id", "id"))),
            "checkout": str(registry_checkout() or ""),
            "managed": registry_checkout_managed(),
            "repo": registry.REPO,
        },
    }


def prepare(pid: str, url: str = "", publisher: str = "", passphrase: str = "", sign: bool = True, anyway: bool = False) -> dict:
    build = packages.build(pid, anyway)
    sha = build["sha256"]
    signed_by = ""
    key = _pick_key(publisher) if sign else None
    if key:
        already = any(s.get("publisher") == key["id"] for s in build.get("signatures") or [])
        if not already:
            packages.sign(pid, sha, key["id"], passphrase)
        signed_by = key["id"]
    made = packages.entry(pid, sha, url, signed_by)
    entry = made["entry"]
    publishers = made["publishers"]
    if not signed_by:
        entry.pop("signature", None)
        publishers = []
    manifest = packages.get(pid, sha)["manifest"]
    index = {
        "format": "formai-extensions",
        "format_version": 1,
        "name": f"{entry['name']} (submission)",
        "description": f"One package submitted from form.ext for {portal.app_name(entry['product'])}.",
        "publishers": publishers,
        "packages": [entry],
    }
    problems = index_problems(index)
    if problems:
        raise WorkspaceError("the index entry would not pass extensions.schema.json: " + "; ".join(problems))
    source = packages.file(pid, sha)
    folder = _folder(pid, manifest)
    former = folder.exists() and not _is_of(pid, _read_record(folder / "submission.json"))
    staging = submissions_dir() / f".{folder.name}-{os.getpid()}"
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    try:
        shutil.copy2(source, staging / source.name)
        (staging / "entry.json").write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
        (staging / "extensions.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
        (staging / "README.md").write_text(_readme(entry, publishers, source.name), encoding="utf-8")
        record = {
            "format": "formext-submission",
            "format_version": 1,
            "project": pid,
            "id": entry["id"],
            "version": entry["version"],
            "product": entry["product"],
            "sha256": sha,
            "bytes": entry["bytes"],
            "package": source.name,
            "url": entry["url"],
            "url_default": made["url_default"],
            "signed_by": signed_by or None,
            "prepared_at": time.time(),
            "entry": entry,
            "publishers": publishers,
        }
        (staging / "submission.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        old = submissions_dir() / f".{folder.name}-old-{os.getpid()}"
        if folder.exists():
            os.replace(folder, old)
        os.replace(staging, folder)
        if former:
            _to_trash(old, f"submission-{folder.name}")
        shutil.rmtree(old, ignore_errors=True)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    bus.emit("publish.ready", {"id": pid, "sha256": sha, "folder": str(folder), "signed_by": signed_by or None})
    out = _latest_submission(pid) or {**record, "folder": str(folder)}
    out["warnings"] = build.get("warnings", [])
    out["fresh"] = build.get("fresh", False)
    return out


def _submission_or_fail(pid: str) -> dict:
    sub = _latest_submission(pid)
    if not sub:
        raise NotFound("prepare a submission first")
    return sub


def send(pid: str) -> dict:
    sub = _submission_or_fail(pid)
    return portal.send(str(Path(sub["folder"]) / sub["package"]))


def reveal(pid: str) -> dict:
    sub = _submission_or_fail(pid)
    portal.open_with_system(sub["folder"])
    return {"opened": sub["folder"]}


SKIP_ROOT = {"import.json"}
SCREENSHOT_NAMES = ("docs/screenshot.png", "docs/screenshot.jpg", "docs/screenshot.webp", "screenshot.png", "screenshot.jpg", "screenshot.webp")
TEXTS = {
    "README.md": {"readme.md"},
    "LICENSE": {"license", "license.md", "license.txt", "licence"},
    "CHANGELOG.md": {"changelog.md"},
}
SEND_DIRS = {"src", "docs", "tools", "vendor"}
SEND_FILES = {"licence.md", "licence.txt", "notice", "notice.md", "notice.txt", "credits.md", "claude.md", "hashout_log.md", "package.json", "package-lock.json", "npm-shrinkwrap.json"}.union(*TEXTS.values(), (n for n in SCREENSHOT_NAMES if "/" not in n))
SEND_BUILD = re.compile(r"(?:tsconfig(?:\.[\w-]+)*\.json|build\.(?:[cm]?[jt]s|sh|py)|(?:babel|esbuild|postcss|rolldown|rollup|svelte|tailwind|tsup|vite|webpack)\.config\.[cm]?[jt]s)\Z", re.I)
KEY_FILES = {".key", ".pem", ".p12", ".pfx", ".seed"}
REGISTRY_SKIPS = {"dist", "node_modules"}
MIT_TEXT = """MIT License

Copyright (c) {year} {holder}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def registry_root() -> Path:
    return submissions_dir() / "registry"


def _configured(chosen: str | None = None) -> str:
    configured = chosen if isinstance(chosen, str) and chosen.strip() else settings.value("registry.checkout")
    return configured.strip() if isinstance(configured, str) else ""


def registry_checkout(chosen: str | None = None) -> Path | None:
    configured = _configured(chosen)
    if not configured:
        return sources.host_dir("registry")
    return Path(configured).expanduser()


def registry_checkout_managed(chosen: str | None = None) -> bool:
    return not _configured(chosen)


def _ensure_registry(chosen: str | None = None) -> str | None:
    """Bring form.ext's own copy of the registry up to date before a submit, so its tools/check.py is the one CI runs; a note when it cannot."""
    if not registry_checkout_managed(chosen):
        return None
    try:
        sources.pull("registry", update=sources.present("registry"))
    except WorkspaceError as exc:
        return f"form.ext could not fetch the registry's checks ({exc.message})"
    return None


def _registry_readme(m: dict) -> str:
    perms = [p for p in m.get("permissions") or [] if isinstance(p, str)]
    app = portal.app_name(str(m.get("product") or ""))
    name = m.get("name") or m["id"]
    lines = [f"# {name}", "", m.get("description") or name, "", f"![{name} in {app}](docs/screenshot.png)", "", f"{name} is an extension for {app}, made with form.ext. It runs in {app}'s sandboxed extension panel under the Form Extension Contract (API 1), and FormPortal installs it from the Form Extension Registry once the owners merge it.", "", "## Permissions", ""]
    lines += [f"- `{p}`: {PLAIN.get(p, p)}. Why: say here what the extension does with it." for p in perms] or ["- None: it asks for no permission."]
    lines += ["", "## Using it", "", f"Open {app}, then the Extensions panel, and choose {name}.", ""]
    return "\n".join(lines)


def _registry_licence(m: dict) -> str:
    year = time.strftime("%Y")
    holder = m.get("author") or "the author"
    licence = str(m.get("licence") or "")
    apache = paths.templates_dir() / "LICENSE"
    if licence == "Apache-2.0" and apache.is_file():
        return apache.read_text(encoding="utf-8")
    if licence == "MIT":
        return MIT_TEXT.format(year=year, holder=holder)
    return f"SPDX-License-Identifier: {licence or 'NOASSERTION'}\n\nCopyright {year} {holder}\n\nReplace this file with the full text of the {licence or 'chosen'} licence before the pull request.\n"


def _registry_changelog(m: dict) -> str:
    return f"# Changelog\n\n## {m['version']}\n\n- {m.get('description') or 'First version.'}\n"


def _dotted(rel: str) -> str:
    parts = rel.split("/")
    at = next((i for i, part in enumerate(parts) if part.startswith(".")), None)
    if at is None:
        return ""
    return "/".join(parts[:at + 1]) + ("/" if at < len(parts) - 1 else "")


def _skipped_folder(rel: str) -> str:
    parts = rel.split("/")
    at = next((i for i, part in enumerate(parts[:-1]) if part in REGISTRY_SKIPS), None)
    return "" if at is None else "/".join(parts[:at + 1]) + "/"


def _is_key_file(rel: str) -> bool:
    return Path(rel).suffix.lower() in KEY_FILES


def _goes_along(rel: str, include: list[str]) -> bool:
    top, _, rest = rel.partition("/")
    if top in include:
        return True
    return top.lower() in SEND_DIRS if rest else top.lower() in SEND_FILES or bool(SEND_BUILD.match(top))


def _can_add(name: str) -> bool:
    return "/" not in name and not name.startswith(".") and name not in REGISTRY_SKIPS and not _is_key_file(name)


def _registry_tree(pid: str, include: list[str]) -> tuple[dict[str, Path], list[str]]:
    root = workspace.dir(pid)
    prefix = workspace.package_prefix(pid)
    files: dict[str, Path] = {}
    left: set[str] = set()
    for row in workspace.list_files(pid):
        rel = row["path"]
        in_package = not prefix or rel.startswith(prefix + "/")
        top, _, rest = rel.partition("/")
        if rel in SKIP_ROOT and not in_package:
            continue
        if not in_package and not _goes_along(rel, include):
            left.add(top + ("/" if rest else ""))
        elif _dotted(rel):
            left.add(_dotted(rel))
        elif in_package:
            files["package/" + (rel[len(prefix) + 1:] if prefix else rel)] = root / rel
        elif _skipped_folder(rel):
            left.add(_skipped_folder(rel))
        elif _is_key_file(rel):
            left.add(rel)
        else:
            files[rel] = root / rel
    return files, sorted(left)


def _missing_texts(pid: str) -> list[str]:
    here = {name.lower() for name in os.listdir(workspace.dir(pid))} if workspace.package_prefix(pid) else set()
    return [name for name, known in TEXTS.items() if not here & known]


def _file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_record(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _changed_by_hand(folder: Path, written: dict) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
        rel = path.relative_to(folder).as_posix()
        if path.is_symlink() or not path.is_file() or HIDDEN.intersection(rel.split("/")):
            continue
        if written.get(rel) != _file_sha(path):
            found[rel] = path
    return found


def _to_trash(folder: Path, name: str) -> Path:
    dest = paths.trash_dir() / f"{name}-{int(time.time())}"
    n = 2
    while dest.exists():
        dest = paths.trash_dir() / f"{name}-{int(time.time())}-{n}"
        n += 1
    shutil.move(str(folder), str(dest))
    return dest


def _left_out_folders(pid: str, files: dict[str, Path]) -> list[dict]:
    package = workspace.package_dir(pid)
    packed = {"package/" + p.relative_to(package).as_posix() for p in formpkg.files_of(package)[0]}
    found: dict[str, str] = {}
    for rel in sorted(packed | set(files)):
        if _skipped_folder(rel):
            found.setdefault(_skipped_folder(rel).rstrip("/"), rel)
    return [{"level": "error", "where": where, "message": f"the registry leaves out every folder named {where.rsplit('/', 1)[-1]}, so {rel} would be missing from it: rename the folder, and the paths that lead to it"} for where, rel in found.items()]


def _commands(manifest: dict, folder: Path, update: bool) -> list[dict]:
    eid, version, name = manifest["id"], manifest["version"], manifest.get("name") or manifest["id"]
    branch = f"{'update' if update else 'add'}-{eid}-{version}"
    title = f"{'Update' if update else 'Add'} {name} {version}"
    body = f"{title}: {str(manifest.get('description') or name).rstrip('.')}. For {portal.app_name(str(manifest.get('product') or ''))}. Made and checked with form.ext."
    return [
        {"say": "Fork the registry and clone your fork (once).", "run": f"gh repo fork {registry.REPO} --clone --remote"},
        {"say": "Go into the clone and start a branch from the registry's main.", "run": "cd form.ext-registry && git fetch upstream && git switch -c " + shlex.quote(branch) + " upstream/main"},
        {"say": "Copy the extension folder in.", "run": f"rm -rf extensions/{eid} && mkdir -p extensions && cp -R {shlex.quote(str(folder))} extensions/{eid}"},
        {"say": "Run the registry's checks, as CI will.", "run": f"python3 tools/check.py extensions/{eid}"},
        {"say": "Commit it.", "run": f"git add extensions/{eid} && git commit -m {shlex.quote(('feat(' + eid + '): ' + ('version ' + version if update else 'add ' + name + ' ' + version)))}"},
        {"say": "Push the branch to your fork.", "run": f"git push -u origin {shlex.quote(branch)}"},
        {"say": "Open the pull request; @nodemode-ai and @gbarnai review it.", "run": f"gh pr create --repo {registry.REPO} --base main --title {shlex.quote(title)} --body {shlex.quote(body)}"},
    ]


def _own_checks(folder: Path, manifest: dict) -> dict:
    problems: list[dict] = []
    package_dir = folder / "package"
    check = validate_folder(package_dir)
    for p in check["problems"]:
        if p["severity"] == "error":
            problems.append({"level": "error", "where": f"package/{p['file']}" + (f":{p['line']}" if p.get("line") else ""), "message": p["message"]})
    if manifest.get("api") != "1":
        problems.append({"level": "error", "where": "package/manifest.json", "message": 'api must be "1"'})
    if manifest.get("native") is not False:
        problems.append({"level": "error", "where": "package/manifest.json", "message": "native must be false"})
    for name in ("README.md", "CHANGELOG.md"):
        if not (folder / name).is_file():
            problems.append({"level": "error", "where": name, "message": f"{name} is missing"})
    if not any((folder / n).is_file() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE")):
        problems.append({"level": "error", "where": "LICENSE", "message": "LICENSE is missing"})
    if not any((folder / n).is_file() for n in SCREENSHOT_NAMES):
        problems.append({"level": "error", "where": "docs/screenshot.png", "message": "a screenshot is missing: add docs/screenshot.png (the extension in its app)"})
    errors = [p for p in problems if p["level"] == "error"]
    lines = [f"form.ext Check on extensions/{manifest['id']}: {'passed' if not errors else f'{len(errors)} problem' + ('s' if len(errors) != 1 else '')}"]
    lines += [f"  {p['level']}: {p['where']}: {p['message']}" for p in problems]
    return {"by": "formext", "tool": "form.ext Check", "ok": not errors, "problems": problems, "report": "\n".join(lines), "note": "The registry's tools/check.py was not run: set registry.checkout to a local clone of nodemode-dev/form.ext-registry to run the same checks CI runs. form.ext ran its own Check, the kit's package rules and the metadata files instead."}


def _registry_checks(root: Path, folder: Path, manifest: dict, chosen: str | None = None) -> dict:
    checkout = registry_checkout(chosen)
    script = checkout / "tools" / "check.py" if checkout else None
    if not script or not script.is_file():
        out = _own_checks(folder, manifest)
        if checkout:
            out["note"] = f"No tools/check.py in {checkout}, so form.ext ran its own Check instead of the registry's."
        return out
    return _run_registry_check(checkout, script, root, folder, manifest)


def _run_registry_check(checkout: Path, script: Path, root: Path, folder: Path, manifest: dict) -> dict:
    url = registry.index_url()
    result, noise = registry_check.run(script, checkout, folder, "" if url == registry.DEFAULT_URL else url)
    name, errors = result.get("name") or folder.name, result.get("errors") or []
    lines = [f"Form Extension Registry checks ({script})"] + [f"note: {n}" for n in result.get("probe_notes") or []]
    lines += ["", f"{name}: {'FAILED' if errors else 'passed'}"]
    lines += [f"  ok    {p}" for p in result.get("passed") or []] + [f"  error {e}" for e in errors] + [f"  note  {n}" for n in result.get("notes") or []]
    if noise:
        lines += ["", noise]
    problems = [{"level": "error", "where": name, "message": e} for e in errors]
    return {"by": "registry", "tool": str(script), "ok": not errors, "problems": problems, "report": "\n".join(lines), "note": f"The registry's own tools/check.py from {checkout} ran on the folder in a process of its own (a clean environment, a scratch home, a time limit), as CI runs it on a pull request."}


def _chosen(pid: str, include: list[str] | None, before: dict) -> list[str]:
    names = set(os.listdir(workspace.dir(pid))) if workspace.package_prefix(pid) else set()
    if include is None:
        return [n for n in before.get("include") or [] if n in names and _can_add(n)]
    asked = sorted({name.strip().rstrip("/") for name in include} - {""})
    wrong = [name for name in asked if name not in names or not _can_add(name)]
    if wrong:
        raise WorkspaceError(f"{', '.join(wrong)} cannot go into a submission: name files or folders beside the package folder that form.ext left out; names that start with a dot, key files, dist and node_modules never go")
    return asked


def _may_stay(rel: str, include: list[str]) -> bool:
    return not rel.startswith("package/") and not _dotted(rel) and not _skipped_folder(rel) and not _is_key_file(rel) and _goes_along(rel, include)


def _write_into_project(pid: str, texts: dict[str, bytes]) -> dict[str, Path]:
    for name, data in texts.items():
        try:
            workspace.write(pid, name, data)
        except OSError as exc:
            raise WorkspaceError(f"form.ext could not write {name} into the project ({exc.strerror or exc})") from exc
    return {name: workspace.path(pid, name) for name in texts}


def submit(pid: str, checkout: str | None = None, include: list[str] | None = None, add_files: bool | None = None) -> dict:
    manifest = workspace.manifest(pid)
    eid = manifest.get("id")
    version = manifest.get("version")
    if not isinstance(eid, str) or not isinstance(version, str):
        raise WorkspaceError("the manifest needs an id and a version before it goes to the registry")
    if not _is_id(eid):
        raise WorkspaceError("the manifest's id must be 2 to 64 lower-case letters, digits and hyphens, starting with a letter or digit; correct it in manifest.json, then submit again")
    if not _is_version(version):
        raise WorkspaceError("the manifest's version must be three numbers, such as 1.2.3; correct it in manifest.json, then submit again")
    project = workspace.get(pid)
    root = registry_root()
    folder = root / "extensions" / eid
    record_file, written_file = root / f"{eid}.submission.json", root / f"{eid}.written.json"
    before, last = _read_record(record_file), _read_record(written_file)
    written = last.get("files") or {}
    ours = _is_of(pid, last or before)
    edits = _changed_by_hand(folder, written)
    mine = edits if ours else {}
    chosen = _chosen(pid, include, before if ours else {})
    files, left = _registry_tree(pid, chosen)
    missing = _missing_texts(pid)
    in_project = bool(project["package_prefix"]) and (add_files is True or not (missing and project["linked"]))
    writers = {"README.md": _registry_readme, "LICENSE": _registry_licence, "CHANGELOG.md": _registry_changelog}
    texts = {name: mine[name].read_bytes() if name in mine else writers[name](manifest).encode("utf-8") for name in missing}
    made = [name for name in missing if in_project or name not in mine]
    if in_project:
        files.update(_write_into_project(pid, texts))
        texts = {}
    copied = set() if written else set(before.get("files") or []) - set(before.get("made") or [])
    kept = {rel: path for rel, path in mine.items() if rel not in files and rel not in missing and rel not in copied and _may_stay(rel, chosen)}
    staging = root / "extensions" / f".{eid}-{os.getpid()}"
    old = root / "extensions" / f".{eid}-old-{os.getpid()}"
    shutil.rmtree(staging, ignore_errors=True)
    if old.exists():
        _to_trash(old, f"submission-{eid}")
    staging.mkdir(parents=True)
    try:
        for rel, source in sorted({**files, **kept}.items()):
            target = staging / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copyfile if os.name == "nt" else shutil.copy)(source, target)
        for name, data in texts.items():
            (staging / name).write_bytes(data)
        now = {p.relative_to(staging).as_posix(): _file_sha(p) for p in staging.rglob("*") if p.is_file()}
        replaced = any(now.get(rel) != _file_sha(path) for rel, path in edits.items())
        if folder.exists():
            os.replace(folder, old)
        os.replace(staging, folder)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        if old.exists() and not folder.exists():
            os.replace(old, folder)
        raise
    in_trash = str(_to_trash(old, f"submission-{eid}")) if replaced else None
    shutil.rmtree(old, ignore_errors=True)
    by_hand = set(kept) | (set(texts) & set(mine))
    written_file.write_text(json.dumps({"project": pid, "prepared_at": time.time(), "files": {rel: sha for rel, sha in now.items() if rel not in by_hand}}, indent=2) + "\n", encoding="utf-8")
    screenshot = next((n for n in SCREENSHOT_NAMES if (folder / n).is_file()), None)
    fetch_note = _ensure_registry(checkout)
    checks = _registry_checks(root, folder, manifest, checkout)
    if fetch_note and checks["by"] == "formext":
        checks["note"] = f"{fetch_note}, so form.ext ran its own Check, the kit's package rules and the metadata files instead of the registry's tools/check.py."
    skipped = _left_out_folders(pid, files)
    if skipped:
        checks = {**checks, "ok": False, "problems": [*checks["problems"], *skipped], "report": "\n".join([checks["report"], "", "Folders the registry leaves out:", *(f"  error: {p['where']}: {p['message']}" for p in skipped)])}
    try:
        listed = {e["id"]: e for e in registry.registry.shelf()["extensions"]}
    except WorkspaceError:
        listed = {}
    update = eid in listed
    record = {
        "format": "formext-registry-submission",
        "format_version": 1,
        "project": pid,
        "id": eid,
        "version": version,
        "folder": str(folder),
        "root": str(root),
        "files": sorted(now),
        "left_out": left,
        "can_add": [name for name in left if _can_add(name.rstrip("/"))],
        "include": chosen,
        "made": made,
        "in_project": in_project,
        "edit_in": project["dir"] if in_project else str(folder),
        "in_trash": in_trash,
        "screenshot": screenshot,
        "screenshot_slot": "docs/screenshot.png",
        "checks": checks,
        "update": update,
        "published_version": listed.get(eid, {}).get("version"),
        "commands": _commands(manifest, folder, update),
        "prepared_at": time.time(),
    }
    record_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    bus.emit("publish.registry", {"id": pid, "folder": str(folder), "ok": checks["ok"], "by": checks["by"]})
    return record


def registry_submission(pid: str) -> dict | None:
    try:
        eid = workspace.manifest(pid).get("id")
    except WorkspaceError:
        return None
    if not _is_id(eid):
        return None
    data = _read_record(registry_root() / f"{eid}.submission.json")
    return data if _is_of(pid, data) else None


def reveal_registry(pid: str) -> dict:
    sub = registry_submission(pid)
    if not sub:
        raise NotFound("submit to the registry first")
    folder = sub.get("edit_in") or sub["folder"]
    portal.open_with_system(folder)
    return {"opened": folder}
