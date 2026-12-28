import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from replay import replay, classify, observe
from prove import build

spec = dict(symptom="bad", expected="ok", control="same")


def rows(*values):
    return [dict(actual=x, control="same") for x in values]


class ProbeTests(unittest.TestCase):
    def test_other_symptom(self):
        self.assertEqual(classify(spec, dict(base=rows("different"), head=rows("ok"))), "inconclusive")

    def test_base_control(self):
        self.assertEqual(classify(spec, dict(base=[dict(actual="bad", control="wrong")],
                                             head=rows("ok"))), "inconclusive")

    def test_noise(self):
        self.assertEqual(classify(spec, dict(base=rows("bad"), head=rows("ok","bad"))), "unstable")

    def test_invalid_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "probe.py").write_text("print('PASS')")
            self.assertEqual(observe(folder, 1)["error"], "invalid output")

    def test_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            case = folder / "case.json"
            case.write_text('{"files":["../escape.py"]}')
            with self.assertRaises(ValueError):
                build(folder, "a", "b", case, case, folder / "out")

    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "case.json").write_text('{"issue":"test","expected":"x","symptom":"y","control":"z"}')
            for name in ("base","head"):
                (folder / name).mkdir()
                (folder / name / "probe.py").write_text(name)
            with self.assertRaises(ValueError):
                replay(folder)
