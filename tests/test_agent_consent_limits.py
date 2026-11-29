import os
import sys
import threading
import time
import unittest
from pathlib import Path

import stand_ins

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app import cli
from app.services import consent


class Recorder:
    def __init__(self):
        self.events = []

    def emit(self, name, data=None):
        self.events.append((name, data))


def wait_for(test, timeout=5.0):
    end = time.time() + timeout
    while time.time() < end:
        if test():
            return True
        time.sleep(0.01)
    return False


class Flaky(cli.Engine):
    def __init__(self, answers):
        super().__init__(None, "local")
        self.answers = list(answers)
        self.tools = []
        self.sent = []

    def forwards(self):
        return self.answers.pop(0) if self.answers else False

    def tool(self, name, args):
        self.tools.append((name, args))
        return {"forwarded": name}

    def send(self, method, path, body=None, query=None, timeout=300):
        self.sent.append((method, path))
        return 500, {}, b'{"detail": "not reached in this test"}'


class ConsentLimits(unittest.TestCase):
    def setUp(self):
        self.saved = (consent.access, consent.bus, consent.WAIT)
        consent.bus = Recorder()
        consent.access = lambda: "ask"
        consent.window_opened()

    def tearDown(self):
        for item in consent.pending():
            consent.answer(item["id"], "deny")
        consent.access, consent.bus, consent.WAIT = self.saved
        consent.window_closed()

    def test_the_request_names_the_local_file_a_tool_will_write(self):
        box = {}
        target = (Path(os.environ["HOME"]) / "notes.txt").resolve()
        thread = threading.Thread(target=lambda: box.update(answer=self._run("package", {"id": "beat-board", "out": "~/notes.txt"})))
        thread.start()
        self.assertTrue(wait_for(lambda: consent.pending()))
        item = consent.pending()[0]
        self.assertIn(str(target), item["what"])
        self.assertTrue(item["what"].startswith("run Package (package) in the project beat-board"))
        consent.answer(item["id"], "deny")
        thread.join(5)
        self.assertEqual(box["answer"], consent.DENIED)

    def test_the_request_shows_invisible_characters_in_a_path_as_escapes(self):
        box = {}
        given = str(Path(os.environ["HOME"]) / "a‮gkpmrof.txt\nin the project other")
        thread = threading.Thread(target=lambda: box.update(answer=self._run("package", {"id": "beat-board", "out": given})))
        thread.start()
        self.assertTrue(wait_for(lambda: consent.pending()))
        what = consent.pending()[0]["what"]
        self.assertIn("a\\u202egkpmrof.txt\\u000ain the project other", what)
        self.assertNotIn("‮", what)
        self.assertNotIn("\n", what)
        consent.answer(consent.pending()[0]["id"], "deny")
        thread.join(5)
        self.assertEqual(box["answer"], consent.DENIED)

    def test_the_request_names_the_folder_a_path_resolves_to(self):
        box = {}
        home = Path(os.environ["HOME"])
        thread = threading.Thread(target=lambda: box.update(answer=self._run("write", {"id": "beat-board", "path": "k.txt", "source": str(home / "projects" / ".." / "secret.txt")})))
        thread.start()
        self.assertTrue(wait_for(lambda: consent.pending()))
        what = consent.pending()[0]["what"]
        self.assertIn("source " + str((home / "secret.txt").resolve()), what)
        self.assertNotIn("..", what)
        consent.answer(consent.pending()[0]["id"], "deny")
        thread.join(5)
        self.assertEqual(box["answer"], consent.DENIED)

    def test_a_call_is_refused_at_once_when_too_many_are_already_waiting(self):
        threads = [threading.Thread(target=consent.check, args=("new", "New extension", {})) for _ in range(consent.MAX_WAITING)]
        for t in threads:
            t.start()
        self.assertTrue(wait_for(lambda: len(consent.pending()) == consent.MAX_WAITING))
        started = time.time()
        self.assertEqual(consent.check("new", "New extension", {}), consent.BUSY)
        self.assertLess(time.time() - started, 1.0)
        for item in consent.pending():
            consent.answer(item["id"], "deny")
        for t in threads:
            t.join(5)
        self.assertEqual(consent.pending(), [])

    def test_a_write_decided_as_forwarded_is_never_run_in_this_process(self):
        eng = Flaky([True, False])
        answer = cli.run_op(eng, "write", {"id": "beat-board", "path": "notes.txt", "text": "hello"})
        self.assertEqual(answer, {"forwarded": "write"})
        self.assertEqual(eng.sent, [])
        self.assertEqual([name for name, _ in eng.tools], ["write"])

    def _run(self, name, args):
        try:
            cli.run_op(Flaky([False]), name, args)
        except cli.OpError as err:
            return err.message
        return None


if __name__ == "__main__":
    unittest.main()
