import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("grok-status.py")


class GrokStatusTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def run_status(self, *args):
        subprocess.run(
            [sys.executable, SCRIPT, "--log", "run.log", "--out", "status.txt",
             "--messages", "messages.jsonl", "--session", "session", "--output", "output.md", *args],
            cwd=self.d, check=True, timeout=5,
        )

    def messages(self):
        return [json.loads(line) for line in (self.d / "messages.jsonl").read_text().splitlines()]

    def test_missing_log_does_not_crash(self):
        self.run_status("--once")
        self.assertEqual(len((self.d / "status.txt").read_text().splitlines()), 4)

    def test_finished_log(self):
        (self.d / "run.log").write_text(
            '{"type":"thought","data":"private"}\n'
            '{"type":"stream_event","data":"fragment"}\n'
            '{"type":"text","data":"hello"}\n'
            '{"type":"end","sessionId":"abc"}\n'
        )
        self.run_status("--once")
        self.assertTrue((self.d / "status.txt").read_text().startswith("Finished."))
        self.assertEqual((self.d / "session").read_text().strip(), "abc")
        self.assertEqual((self.d / "output.md").read_text(), "hello")
        self.assertEqual(self.messages(), [{"kind": "text", "text": "hello"}, {"kind": "end", "stop": None}])

    def test_result_preserves_existing_output(self):
        (self.d / "output.md").write_text("keep me")
        (self.d / "run.log").write_text('{"type":"result","result":"new text"}\n')
        self.run_status("--once")
        self.assertEqual((self.d / "output.md").read_text(), "keep me")
        self.assertEqual(self.messages()[0]["text"], "new text")

    def test_text_block_and_unfinished_record(self):
        (self.d / "pid").write_text(str(os.getpid()))
        (self.d / "run.log").write_text(
            '{"type":"text","content":{"type":"text","text":"hello"},"sessionId":"abc"}\n'
            '{"type":"usage"}\n'
            '{"type":"end"}'
        )
        self.run_status("--pid-file", "pid", "--once")
        self.assertTrue((self.d / "status.txt").read_text().startswith("Running."))
        self.assertFalse((self.d / "output.md").exists())
        self.assertEqual((self.d / "session").read_text().strip(), "abc")
        self.assertEqual(self.messages(), [{"kind": "text", "text": "hello"}])

    def test_error_keeps_preceding_text_in_order(self):
        (self.d / "run.log").write_text(
            '{"type":"text","data":"hello"}\n'
            '{"type":"error","message":"interrupted"}\n'
        )
        self.run_status("--once")
        self.assertEqual(self.messages(), [
            {"kind": "text", "text": "hello"},
            {"kind": "error", "message": "interrupted"},
        ])

    def test_pid_exit_flushes_text_without_end_or_final_newline(self):
        with subprocess.Popen([sys.executable, "-c", "pass"]) as writer:
            (self.d / "pid").write_text(str(writer.pid))
        (self.d / "output.md").touch()
        (self.d / "run.log").write_text(
            '{"type":"text","data":"hel"}\n'
            '{"type":"text","data":"lo"}'
        )
        self.run_status("--pid-file", "pid")
        self.assertTrue((self.d / "status.txt").read_text().startswith("Finished."))
        self.assertEqual((self.d / "output.md").read_text(), "hello")
        self.assertEqual(self.messages(), [{"kind": "text", "text": "hello"}])


if __name__ == "__main__":
    unittest.main()
