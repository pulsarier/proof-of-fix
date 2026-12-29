"""Check recorded public study observations and withheld replay evidence."""
import json
import hashlib
from collections import Counter
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / "scripts"))
from replay import classify, preflight


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def decision(contract, runs):
    base = runs["base"]
    if len(base) != 3:
        raise ValueError("Need three baseline attempts")
    check = preflight(contract, base)
    if check["status"] == "ready":
        if len(runs["head"]) != 3:
            raise ValueError("Need three candidate attempts")
        return classify(contract, runs)
    if "head" in runs:
        raise ValueError("Candidate ran despite blocked control")
    return "unstable" if check["reason"] == "base observations vary" else "inconclusive"


def score(root):
    labels = read(root / "verifier.json")
    manifest = read(root / "manifest.json")
    ids = {f"c{i:02}" for i in range(1, 21)}
    if set(labels) != ids or set(manifest) != ids:
        raise ValueError("Require twenty cases")
    summary = Counter()
    repeats = 0
    for key in sorted(ids):
        folder = root / key
        case = read(folder / "case.json")
        first = read(folder / "report.json")
        second = read(folder / "rerun.json")
        unchanged = read(folder / "noop.json")
        verdict = decision(case, first["runs"])
        for name in ("base/probe.py", "head/probe.py", "case.json", "baseline.json", "replay.py"):
            path = folder / name.split("/")[-1]
            if name == "replay.py":
                path = root.parents[1] / "scripts" / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != first["hashes"][name]:
                raise ValueError("Evidence changed " + key + " " + name)
        approved = dict(first["hashes"])
        approved.pop("baseline.json")
        if verdict != first["verdict"] or manifest[key] != approved:
            raise ValueError("Original report mismatch " + key)
        if second["verdict"] != decision(case, second["runs"]):
            raise ValueError("Blind replay mismatch " + key)
        if unchanged["verdict"] != classify(case, unchanged["runs"]):
            raise ValueError("Replay evidence mismatch " + key)
        if unchanged["verdict"] == "confirmed":
            raise ValueError("False confirmation on unchanged code " + key)
        repeats += verdict == second["verdict"] == labels[key] and first["runs"] == second["runs"]
        summary[verdict] += 1
    print(dict(summary), "exact replays", repeats, "unchanged confirmations", 0)
    return repeats


if __name__ == "__main__":
    raise SystemExit(int(score(here) < 18))
