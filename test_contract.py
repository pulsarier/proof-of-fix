"""Contract review should preserve the independent observation."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from replay import replay, review_contract


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.spec = dict(issue="https://github.com/example/library/issues/1",
                         revisions=dict(base="a"*40,head="b"*40), expected="good",
                         symptom="bad", control="ok")
        self.note = self.root / "contract.json"
        self.quote = "A singleton raises ValueError. Set single=True to request the alternate mode."
        for side in ("base", "head"):
            folder = self.root / side
            folder.mkdir()
            (folder / "probe.py").write_text("# same input")
            (folder / "lib.py").write_text('"""' + self.quote + '"""')
        (self.root / "case.json").write_text(json.dumps(self.spec))
        self.record = dict(issue=self.spec["issue"], head="b"*40, alternative="ValueError",
                           policy="reject_input", rationale="Input intentionally rejected",
                           source="https://github.com/example/library/blob/" + "b"*40 + "/lib.py",
                           excerpt=self.quote, probe_sha256=hashlib.sha256(b"# same input").hexdigest())

    def run_case(self, value="ValueError", neighbor="ok"):
        def observe(folder, number):
            if folder.name == "base":
                return dict(actual="bad", control="ok")
            return dict(actual=value, control=neighbor)
        with patch("replay.observe", side_effect=observe):
            return replay(self.root)

    def write(self, **changes):
        self.note.write_text(json.dumps(dict(self.record, **changes)))

    def test_no_review(self):
        self.assertEqual(self.run_case()["verdict"], "ineffective")

    def test_rejection(self):
        self.write()
        result = self.run_case()
        self.assertEqual(result["verdict"], "spec_changed")
        self.assertEqual(result["original_verdict"], "ineffective")
        self.assertEqual(result["runs"]["head"][0]["actual"], "ValueError")
        self.assertIn("contract.json", result["hashes"])

    def test_default(self):
        self.write(policy="explicit_option", alternative="bad")
        self.assertEqual(self.run_case("bad")["verdict"], "spec_changed")

    def test_stale(self):
        for edit in (dict(issue="unrelated"),dict(head="c"*40),dict(probe_sha256="0"*64),
                     dict(excerpt="Other behavior never mentioned in this file."),
                     dict(source="https://github.com/other/library/blob/"+"b"*40+"/lib.py"),
                     dict(policy="guess"),dict(alternative="bad"),dict(alternative="good"),
                     dict(rationale=" "),dict(source=self.record["source"].replace("lib.py","../lib.py"))):
            with self.subTest(edit=edit):
                self.write(**edit)
                with self.assertRaises(ValueError):
                    self.run_case()

    def test_wrong_alternative(self):
        self.write()
        outcome = self.run_case("KeyError")
        self.assertEqual(outcome["verdict"], "ineffective")
        self.assertFalse(outcome["contract_review"]["matched"])

    def test_precedence(self):
        self.write()
        self.assertEqual(self.run_case("ValueError", "wrong")["verdict"], "regression")
        self.assertEqual(self.run_case("good")["verdict"], "confirmed")
        for label in ("inconclusive","unstable","passes_both"):
            self.assertEqual(review_contract(self.root,self.spec,{},label),(label,None))

    def test_malformed(self):
        self.note.write_text("{}")
        with self.assertRaises(ValueError):
            self.run_case()
