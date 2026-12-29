"""Check archived observations without running upstream projects."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "contracts"))
from score import load, observed, require, score


def check():
    previous = score()
    study = load(root / "results.json")
    require(study["machine"] == "Linux" and study["dispatch"]["conclusion"] == "success", "Linux job")
    runner = root.parents[1] / "scripts/replay.py"
    require(hashlib.sha256(runner.read_bytes()).hexdigest() == study["runner"], "Runner changed")
    require(set(study["results"]) == {row[0] for row in previous}, "Case set changed")
    counts = Counter()
    for name, _, _, _, expected, *_ in previous:
        pair = study["results"][name]
        require(pair["windows"]["platform"] == "win32", name)
        require(pair["windows"]["runs"] == pair["linux"]["runs"], name)
        case = load(root.parent / "contracts" / (name + ".case.json"))
        for side in ("windows", "linux"):
            result = pair[side]
            require(result["verdict"] == expected, name)
            require(observed(case, result["runs"]) == result["original_verdict"], name)
            for group in result["runs"].values():
                require(all(item.get("error") != "timeout" for item in group), name)
        counts[expected] += 1
    print("Windows and Linux matched", sum(counts.values()), dict(counts))


if __name__ == "__main__":
    check()
