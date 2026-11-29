import importlib.util
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import stand_ins

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.services import agent_start, agents

NPM_SHIM = '@ECHO off\r\nGOTO start\r\n:find_dp0\r\nSET dp0=%~dp0\r\nEXIT /b\r\n:start\r\nSETLOCAL\r\nCALL :find_dp0\r\n\r\nIF EXIST "%dp0%\\node.exe" (\r\n  SET "_prog=%dp0%\\node.exe"\r\n) ELSE (\r\n  SET "_prog=node"\r\n  SET PATHEXT=%PATHEXT:;.JS;=;%\r\n)\r\n\r\nendLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\\node_modules\\@scope\\tool\\cli.js" %*\r\n'
EXE_SHIM = '@ECHO off\r\n"%dp0%\\tool.exe"   %*\r\n'
ENV = {"COMSPEC": "cmd.exe", "PATH": ""}


class AgentStart(unittest.TestCase):
    def setUp(self):
        self.box = Path(tempfile.mkdtemp(prefix="agent-start-"))

    def shim(self, text, *targets):
        for rel in targets:
            path = self.box.joinpath(*rel.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
        launcher = self.box / "tool.cmd"
        launcher.write_text(text, encoding="utf-8")
        return str(launcher)

    def test_an_npm_launcher_runs_its_script_with_the_node_beside_it_and_no_interpreter(self):
        launcher = self.shim(NPM_SHIM, "node.exe", "node_modules/@scope/tool/cli.js")
        argv = agent_start.start_argv([launcher, "-p", "line one\nline two & more"], ENV, "win32")
        self.assertEqual(argv, [str(self.box / "node.exe"), str(self.box / "node_modules" / "@scope" / "tool" / "cli.js"), "-p", "line one\nline two & more"])

    def test_a_launcher_that_names_a_program_runs_that_program(self):
        launcher = self.shim(EXE_SHIM, "tool.exe")
        self.assertEqual(agent_start.start_argv([launcher, "--version"], ENV, "win32"), [str(self.box / "tool.exe"), "--version"])

    def test_an_unknown_command_script_gets_plain_words_through_the_interpreter(self):
        launcher = self.shim("@echo off\r\nrem nothing to follow\r\n")
        self.assertEqual(agent_start.start_argv([launcher, "--version", "a b c"], ENV, "win32"), ["cmd.exe", "/c", launcher, "--version", "a b c"])

    def test_an_unknown_command_script_refuses_words_the_interpreter_would_read(self):
        launcher = self.shim("@echo off\r\n")
        for word in ("two\nlines", "50%", "%PATH%", 'say "hi"', "a&b", "x|y", "(z)", "up^", "bang!", "tab\there\x07", "a b & c", "in (quotes)"):
            with self.subTest(word=word):
                with self.assertRaises(OSError):
                    agent_start.start_argv([launcher, word], ENV, "win32")

    def test_a_refused_word_names_the_script_and_points_to_stdin_or_a_file(self):
        launcher = self.shim("@echo off\r\n")
        with self.assertRaises(agent_start.RefusedWord) as caught:
            agent_start.start_argv([launcher, "-p", "a long prompt (with notes)"], ENV, "win32")
        self.assertIn("tool.cmd", str(caught.exception))
        self.assertIn("stdin or a file", str(caught.exception))

    def test_a_batch_file_in_capitals_is_held_to_the_same_plain_words(self):
        launcher = self.box / "TOOL.BAT"
        launcher.write_text("@echo off\r\n", encoding="utf-8")
        env = {"COMSPEC": "C:\\Windows\\System32\\cmd.exe", "PATH": ""}
        self.assertEqual(agent_start.start_argv([str(launcher), "run"], env, "win32"), ["C:\\Windows\\System32\\cmd.exe", "/c", str(launcher), "run"])
        with self.assertRaises(agent_start.RefusedWord):
            agent_start.start_argv([str(launcher), "a>b"], env, "win32")

    def test_an_npm_launcher_with_no_node_to_run_it_falls_back_to_plain_words_only(self):
        launcher = self.shim(NPM_SHIM, "node_modules/@scope/tool/cli.js")
        self.assertEqual(agent_start.start_argv([launcher, "--version"], ENV, "win32"), ["cmd.exe", "/c", launcher, "--version"])
        with self.assertRaises(agent_start.RefusedWord):
            agent_start.start_argv([launcher, "-p", "one & two"], ENV, "win32")

    def test_on_this_system_a_program_starts_and_gets_its_words_unchanged(self):
        if os.name == "nt":
            self.skipTest("the login shell path is for macOS and Linux")
        words = ["printf", "%s|", "two\nlines", "50%", "a&b"]
        out = subprocess.run(agent_start.start_argv(words), capture_output=True, text=True, timeout=30)
        self.assertEqual(out.stdout, "two\nlines|50%|a&b|")


class CodexConfig(unittest.TestCase):
    def load(self):
        spec = importlib.util.spec_from_file_location("formext_setup_agents_toml", ROOT / "setup" / "agents.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_a_windows_launcher_path_is_written_to_codex_as_valid_toml(self):
        setup = self.load()
        launcher = "C:\\Users\\Ann\\form.ext\\formext.bat"
        setup.servers = lambda: {"formext": [launcher, ["mcp"]]}
        home = Path(tempfile.mkdtemp(prefix="codex-home-"))
        os.environ["CODEX_HOME"] = str(home / ".codex")
        try:
            setup.install_codex(home, False, [])
            data = tomllib.loads((home / ".codex" / "config.toml").read_text(encoding="utf-8"))
            self.assertEqual(data["mcp_servers"]["formext"]["command"], launcher)
            self.assertEqual(data["mcp_servers"]["formext"]["args"], ["mcp"])
            said = []
            setup.install_codex(home, False, said)
            self.assertIn("already in", said[1])
        finally:
            os.environ.pop("CODEX_HOME", None)

    def test_the_windows_launcher_is_the_batch_twin(self):
        self.assertEqual(agents.launcher_name("win32"), "formext.bat")
        self.assertEqual(agents.launcher_name("darwin"), "formext")
        self.assertTrue((ROOT / agents.launcher_name("win32")).is_file())


if __name__ == "__main__":
    unittest.main()
