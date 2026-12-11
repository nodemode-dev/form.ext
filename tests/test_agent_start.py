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

from app.services import agent_lookup, agents

NPM_SHIM = '@ECHO off\r\nGOTO start\r\n:find_dp0\r\nSET dp0=%~dp0\r\nEXIT /b\r\n:start\r\nSETLOCAL\r\nCALL :find_dp0\r\n\r\nIF EXIST "%dp0%\\node.exe" (\r\n  SET "_prog=%dp0%\\node.exe"\r\n) ELSE (\r\n  SET "_prog=node"\r\n  SET PATHEXT=%PATHEXT:;.JS;=;%\r\n)\r\n\r\nendLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\\node_modules\\@scope\\tool\\cli.js" %*\r\n'
PNPM_SHIM = '@SETLOCAL\r\n@IF NOT DEFINED NODE_PATH (\r\n  @SET "NODE_PATH=%~dp0\\node_modules\\.pnpm\\node_modules"\r\n) ELSE (\r\n  @SET "NODE_PATH=%NODE_PATH%;%~dp0\\node_modules\\.pnpm\\node_modules"\r\n)\r\n@IF EXIST "%~dp0\\node.exe" (\r\n  "%~dp0\\node.exe"  "%~dp0\\node_modules\\tool\\cli.js" %*\r\n) ELSE (\r\n  @SET PATHEXT=%PATHEXT:;.JS;=;%\r\n  node  "%~dp0\\node_modules\\tool\\cli.js" %*\r\n)\r\n'
BUN_SHIM = '@ECHO off\r\nbun "%~dp0\\node_modules\\tool\\cli.js" %*\r\n'
EXE_SHIM = '@ECHO off\r\n"%dp0%\\tool.exe"   %*\r\n'
ENV = {"COMSPEC": "cmd.exe", "PATH": ""}


class WindowsLauncher(unittest.TestCase):
    def setUp(self):
        self.box = Path(tempfile.mkdtemp(prefix="agent-start-"))

    def shim(self, text, *targets, name="tool.cmd"):
        for rel in targets:
            path = self.box.joinpath(*rel.split("/"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
        launcher = self.box / name
        launcher.write_text(text, encoding="utf-8")
        return str(launcher)

    def test_an_npm_launcher_runs_its_script_with_the_node_beside_it_and_no_interpreter(self):
        launcher = self.shim(NPM_SHIM, "node.exe", "node_modules/@scope/tool/cli.js")
        argv = agent_lookup.start_argv([launcher, "-p", "line one\nline two & more"], ENV, "win32")
        self.assertEqual(argv, [str(self.box / "node.exe"), str(self.box / "node_modules" / "@scope" / "tool" / "cli.js"), "-p", "line one\nline two & more"])

    def test_a_pnpm_launcher_runs_its_script_and_does_not_carry_its_node_path(self):
        launcher = self.shim(PNPM_SHIM, "node.exe", "node_modules/tool/cli.js")
        argv = agent_lookup.start_argv([launcher, "-p", "50% (more)"], ENV, "win32")
        self.assertEqual(argv, [str(self.box / "node.exe"), str(self.box / "node_modules" / "tool" / "cli.js"), "-p", "50% (more)"])

    def test_a_bun_launcher_runs_its_script_with_the_bun_beside_it(self):
        launcher = self.shim(BUN_SHIM, "bun.exe", "node_modules/tool/cli.js")
        argv = agent_lookup.start_argv([launcher, "a|b"], ENV, "win32")
        self.assertEqual(argv, [str(self.box / "bun.exe"), str(self.box / "node_modules" / "tool" / "cli.js"), "a|b"])

    def test_a_launcher_that_names_a_program_runs_that_program(self):
        launcher = self.shim(EXE_SHIM, "tool.exe")
        self.assertEqual(agent_lookup.start_argv([launcher, "--version"], ENV, "win32"), [str(self.box / "tool.exe"), "--version"])

    def test_a_launcher_named_in_capitals_with_a_trailing_dot_is_still_followed(self):
        launcher = self.shim(EXE_SHIM, "tool.exe", name="TOOL.CMD.")
        self.assertEqual(agent_lookup.start_argv([launcher, "x&y"], ENV, "win32"), [str(self.box / "tool.exe"), "x&y"])

    def test_an_unknown_command_script_gets_plain_words_through_the_interpreter(self):
        launcher = self.shim("@echo off\r\nrem nothing to follow\r\n")
        self.assertEqual(agent_lookup.start_argv([launcher, "--version", "a b c"], ENV, "win32"), ["cmd.exe", "/c", launcher, "--version", "a b c"])

    def test_an_unknown_command_script_refuses_words_the_interpreter_would_read(self):
        launcher = self.shim("@echo off\r\n")
        for word in ("two\nlines", "50%", "%PATH%", 'say "hi"', "a&b", "x|y", "(z)", "up^", "bang!", "tab\there\x07", "a b & c", "in (quotes)"):
            with self.subTest(word=word):
                with self.assertRaises(agent_lookup.CommandLineRefused):
                    agent_lookup.start_argv([launcher, word], ENV, "win32")

    def test_a_refused_word_is_an_os_error_that_points_to_standard_input_or_a_file(self):
        launcher = self.shim("@echo off\r\n")
        with self.assertRaises(OSError) as caught:
            agent_lookup.start_argv([launcher, "-p", "a long prompt (with notes)"], ENV, "win32")
        self.assertIsInstance(caught.exception, agent_lookup.CommandLineRefused)
        self.assertIn("standard input or a file", str(caught.exception))

    def test_a_script_path_with_a_space_refuses_a_word_with_a_space_or_an_empty_word(self):
        folder = self.box / "My Tools"
        folder.mkdir()
        launcher = folder / "tool.bat"
        launcher.write_text("@echo off\r\n", encoding="utf-8")
        self.assertEqual(agent_lookup.start_argv([str(launcher), "run"], ENV, "win32"), ["cmd.exe", "/c", str(launcher), "run"])
        short = agent_lookup.short_name(str(launcher))
        for word in ("two words", ""):
            with self.subTest(word=word):
                if short == str(launcher):
                    with self.assertRaises(agent_lookup.CommandLineRefused):
                        agent_lookup.start_argv([str(launcher), word], ENV, "win32")
                else:
                    self.assertEqual(agent_lookup.start_argv([str(launcher), word], ENV, "win32"), ["cmd.exe", "/c", short, word])

    def test_a_script_path_holding_a_refused_character_is_refused(self):
        folder = self.box / "a&b"
        folder.mkdir()
        launcher = folder / "tool.cmd"
        launcher.write_text("@echo off\r\n", encoding="utf-8")
        with self.assertRaises(agent_lookup.CommandLineRefused):
            agent_lookup.start_argv([str(launcher), "run"], ENV, "win32")

    def test_a_batch_file_in_capitals_goes_through_the_interpreter_named_by_comspec(self):
        launcher = self.box / "TOOL.BAT"
        launcher.write_text("@echo off\r\n", encoding="utf-8")
        env = {"COMSPEC": "C:\\Windows\\System32\\cmd.exe", "PATH": ""}
        self.assertEqual(agent_lookup.start_argv([str(launcher), "run"], env, "win32"), ["C:\\Windows\\System32\\cmd.exe", "/c", str(launcher), "run"])
        with self.assertRaises(agent_lookup.CommandLineRefused):
            agent_lookup.start_argv([str(launcher), "a>b"], env, "win32")

    def test_an_npm_launcher_with_no_node_to_run_it_falls_back_to_plain_words_only(self):
        launcher = self.shim(NPM_SHIM, "node_modules/@scope/tool/cli.js")
        self.assertEqual(agent_lookup.start_argv([launcher, "--version"], ENV, "win32"), ["cmd.exe", "/c", launcher, "--version"])
        with self.assertRaises(agent_lookup.CommandLineRefused):
            agent_lookup.start_argv([launcher, "-p", "one & two"], ENV, "win32")

    def test_a_program_on_windows_starts_directly_with_its_words(self):
        self.assertEqual(agent_lookup.start_argv(["C:\\Tools\\claude.exe", "-p", "a & b"], ENV, "win32"), ["C:\\Tools\\claude.exe", "-p", "a & b"])

    def test_on_this_system_a_program_starts_and_gets_its_words_unchanged(self):
        if os.name == "nt":
            self.skipTest("the login shell path is for macOS and Linux")
        words = ["printf", "%s|", "two\nlines", "50%", "a&b"]
        out = subprocess.run(agent_lookup.start_argv(words), capture_output=True, text=True, timeout=30)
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
