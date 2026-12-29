import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from replay import preflight, replay
from verify import inventory, verify

contract = dict(issue="fixture", symptom="bad", expected="good", control="normal",
                revisions={"base": "old", "head": "new"})


def fixture(root):
    folder = root / "sample"
    folder.mkdir()
    (folder / "case.json").write_text(json.dumps(contract))
    for side, value in (("base", "bad"), ("head", "good")):
        (folder / side).mkdir()
        (folder / side / "probe.py").write_text(
            "import json\nfrom app import value\nprint(json.dumps(dict(actual=value,control='normal')))")
        (folder / side / "app.py").write_text("value=" + repr(value))
    return folder


class ReleaseTests(unittest.TestCase):
    def test_quoted_control_blocks_head(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = fixture(Path(tmp))
            with patch("replay.observe", return_value=dict(actual="bad", control="'normal'")) as observe:
                report = replay(folder)
            self.assertEqual(report["verdict"], "inconclusive")
            self.assertEqual(report["preflight"]["observed"], "'normal'")
            self.assertEqual(report["preflight"]["anticipated"], "normal")
            self.assertNotIn("head", report["runs"])
            self.assertEqual(observe.call_count, 3)
            self.assertTrue(all(c.args[0].name == "base" for c in observe.call_args_list))

    def test_blocking_conditions(self):
        row = dict(actual="bad", control="normal")
        for series in ([row, row, dict(row, control="other")], [dict(error="timeout")]*3,
                       [dict(row, actual="different")]*3):
            self.assertEqual(preflight(contract, series)["status"], "blocked")

    def test_withheld(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = fixture(root)
            (folder / "report.json").write_text("{}")
            with self.assertRaises(ValueError):
                inventory(root)

    def test_inventory_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = fixture(root)
            files = inventory(root)
            (folder / "head/app.py").write_text("value='wrong'")
            with self.assertRaises(ValueError):
                verify(root, files)

    def test_replay_without_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            self.assertEqual(verify(root, inventory(root))["sample"]["verdict"], "confirmed")

    def test_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = fixture(root)
            (folder / "head/app.py").write_text("value='bad'")
            self.assertEqual(verify(root, inventory(root))["sample"]["verdict"], "ineffective")
from pathlib import Path
import json
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from verify import serve

class OfflineTests(unittest.TestCase):
    def test_base_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = fixture(Path(tmp))
            (folder / "head").rename(folder / "withheld")
            result = subprocess.run([sys.executable, Path(__file__).parent / "scripts/preflight.py",
                                     folder], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(json.loads(result.stdout)["base"]), 3)

    def test_agent_tool(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            tool = dict(name="replay_reviewed_packages", arguments={})
            messages = [dict(id=1, method="initialize", params={"protocolVersion":"2025-06-18"}),
                        dict(id=2, method="tools/list"), dict(id=3, method="tools/call", params=tool),
                        dict(id=4, method="tools/call", params=dict(tool,arguments={"path":"other"}))]
            from io import StringIO
            output = StringIO()
            with patch("sys.stdin", StringIO("".join(json.dumps(m)+"\n" for m in messages))), patch("sys.stdout",output):
                serve(root, inventory(root))
            replies = [json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual(len(replies[1]["result"]["tools"]),1)
            self.assertEqual(json.loads(replies[2]["result"]["content"][0]["text"])["sample"]["verdict"], "confirmed")
            self.assertIn("error",replies[3])
