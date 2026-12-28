"""Compare reports with the separate, predeclared fixture key."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("bundles", type=Path)
parser.add_argument("independent", type=Path)
args = parser.parse_args()
key = json.loads(Path(__file__).with_name("expected.json").read_text())
expected = {f"pr-{i:02}": label for label, numbers in key.items() for i in numbers}
reruns = json.loads(args.independent.read_text(encoding="utf-8-sig"))
if len(expected) != 20 or set(reruns) != set(expected):
    parser.error("Require all 20 case IDs")
false_confirmations = 0
correct = 0
reproduced = 0
for name, target in sorted(expected.items()):
    report = json.loads((args.bundles / name / "report.json").read_text())
    actual = report["verdict"]
    correct += actual == target
    false_confirmations += actual == "confirmed" and target != "confirmed"
    reproduced += reruns[name] == actual
    print(name, target, actual, reruns[name])
print(dict(correct=correct, false_confirmations=false_confirmations, reproduced=reproduced))
raise SystemExit(int(false_confirmations > 0 or reproduced < 18))
