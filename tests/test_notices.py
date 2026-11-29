import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import stand_ins

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.routers import notices as notices_route  # noqa: E402

MIT_GRANT = "Permission is hereby granted, free of charge"
COPIED = ("setup/notices.py", "setup/notices_python.py", "setup/notices_crates.py", "setup/freeze_backend", "backend/requirements.txt",
          "frontend/package-lock.json", "src-tauri/Cargo.lock", "THIRD-PARTY-NOTICES.txt")


def pinned_requirements():
    pins = []
    for line in (ROOT / "backend" / "requirements.txt").read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*([A-Za-z0-9._-]+)(?:\[[^\]]*\])?==([^\s;#]+)", line)
        if match:
            pins.append((re.sub(r"[-_.]+", "-", match.group(1)).lower(), match.group(2)))
    return pins


def production_npm():
    packages = json.loads((ROOT / "frontend" / "package-lock.json").read_text(encoding="utf-8"))["packages"]
    return [(path.split("node_modules/")[-1], meta["version"]) for path, meta in packages.items()
            if path.startswith("node_modules/") and not meta.get("dev") and not meta.get("devOptional")]


def locked_crate(name):
    packages = tomllib.loads((ROOT / "src-tauri" / "Cargo.lock").read_text(encoding="utf-8"))["package"]
    return next(p["version"] for p in packages if p["name"] == name)


def run_check(root):
    return subprocess.run([sys.executable, "-I", str(root / "setup" / "notices.py"), "--check"], capture_output=True, text=True, timeout=120)


class ServedNotices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app, base_url="http://127.0.0.1:8640")
        cls.text = cls.client.get("/api/notices").text

    def test_the_engine_serves_the_notices_as_plain_text(self):
        res = self.client.get("/api/notices")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.headers["content-type"].startswith("text/plain"))
        self.assertTrue(res.text.startswith("form.ext third-party notices"))

    def test_every_pinned_python_package_has_a_section(self):
        for name, version in pinned_requirements():
            with self.subTest(name=name, version=version):
                self.assertIn(f"\npython: {name} {version}\n", self.text)

    def test_every_npm_package_in_the_window_has_a_section(self):
        for name, version in production_npm():
            with self.subTest(name=name):
                self.assertIn(f"\nnpm: {name} {version}\n", self.text)

    def test_the_desktop_shell_crates_and_the_runtime_are_listed(self):
        self.assertIn(f"\ncrate: tauri {locked_crate('tauri')}\n", self.text)
        self.assertIn(f"\ncrate: serde_json {locked_crate('serde_json')}\n", self.text)
        self.assertRegex(self.text, r"\nruntime: python 3\.12\.\d+\n")
        self.assertIn("\nruntime: pyinstaller-bootloader ", self.text)

    def test_an_mit_package_carries_the_full_licence_text_not_only_its_name(self):
        section = self.text.split("\nnpm: crelt ", 1)[1].split("\n" + "=" * 78, 1)[0]
        shared = re.search(r"shared text (T\d+)", section)
        body = self.text.split(f"[[ begin shared text {shared.group(1)} ]]", 1)[1] if shared else section
        self.assertIn(MIT_GRANT, body.split("[[ end", 1)[0])

    def test_a_build_without_the_file_says_so_instead_of_inventing_one(self):
        original = notices_route.paths.notices_file
        notices_route.paths.notices_file = lambda: Path(tempfile.mkdtemp()) / "none.txt"
        try:
            res = self.client.get("/api/notices")
        finally:
            notices_route.paths.notices_file = original
        self.assertEqual(res.status_code, 404)
        self.assertIn("not in this build", res.json()["detail"])


class NoticesCheck(unittest.TestCase):
    def copy_tree(self):
        root = Path(tempfile.mkdtemp(prefix="notices-"))
        for rel in COPIED:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, root / rel)
        return root

    def test_the_committed_notices_cover_what_ships(self):
        done = run_check(ROOT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("cover everything that ships", done.stdout)

    def test_a_new_window_package_without_a_notice_fails_the_check_by_name(self):
        root = self.copy_tree()
        lock = root / "frontend" / "package-lock.json"
        data = json.loads(lock.read_text(encoding="utf-8"))
        data["packages"]["node_modules/left-pad"] = {"version": "1.3.0", "license": "WTFPL"}
        lock.write_text(json.dumps(data), encoding="utf-8")
        done = run_check(root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("npm left-pad 1.3.0 ships but has no notice", done.stdout)

    def test_a_changed_python_pin_fails_the_check(self):
        root = self.copy_tree()
        req = root / "backend" / "requirements.txt"
        req.write_text(req.read_text(encoding="utf-8").replace("python-multipart==0.0.32", "python-multipart==0.0.99"), encoding="utf-8")
        done = run_check(root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("python python-multipart 0.0.99 is pinned but has no notice", done.stdout)

    def test_a_crate_that_no_longer_ships_fails_the_check(self):
        root = self.copy_tree()
        text = (root / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
        rule = "=" * 78
        extra = f"{rule}\ncrate: gone-crate 0.1.0\nLicence: MIT\nSource: https://crates.io/crates/gone-crate\n\n"
        (root / "THIRD-PARTY-NOTICES.txt").write_text(text.replace(f"{rule}\nShared licence texts", extra + f"{rule}\nShared licence texts"), encoding="utf-8")
        done = run_check(root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("crate gone-crate 0.1.0 has a notice but no longer ships", done.stdout)


if __name__ == "__main__":
    unittest.main()
