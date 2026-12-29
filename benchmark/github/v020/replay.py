"""Replay a reviewed Python observation probe in fresh folders."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def digest(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "report.json"}


def observe(folder, attempt):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "case"
        shutil.copytree(folder, target)
        try:
            result = subprocess.run([sys.executable, "-E", "-s", "-S", "-B", "probe.py", str(attempt)],
                                    cwd=target, capture_output=True, timeout=10)
        except subprocess.TimeoutExpired:
            return {"error": "timeout"}
        if result.returncode:
            return {"error": "process", "exit": result.returncode,
                    "stderr": result.stderr.decode("utf8", "replace")[-1000:]}
        try:
            data = json.loads(result.stdout)
            if not isinstance(data, dict) or set(data) != {"actual", "control"}:
                raise ValueError("Expected actual and control")
            if not all(isinstance(v, str) for v in data.values()):
                raise ValueError("Observations must be strings")
            return data
        except (ValueError, RecursionError):
            return {"error": "invalid output"}


def classify(spec, runs):
    if any("error" in row for series in runs.values() for row in series):
        return "inconclusive"
    if any(any(row != series[0] for row in series) for series in runs.values()):
        return "unstable"
    base, head = runs["base"][0], runs["head"][0]
    if base["control"] != spec["control"]:
        return "inconclusive"
    if head["control"] != spec["control"]:
        return "regression"
    if base["actual"] == spec["expected"] == head["actual"]:
        return "passes_both"
    if base["actual"] != spec["symptom"]:
        return "inconclusive"
    return "confirmed" if head["actual"] == spec["expected"] else "ineffective"


def preflight(spec, observations):
    """Reject a broken control before invoking a candidate revision."""
    if any("error" in row for row in observations):
        return {"status": "blocked", "reason": "base execution failed"}
    if any(row != observations[0] for row in observations):
        return {"status": "blocked", "reason": "base observations vary"}
    row = observations[0]
    if row["control"] != spec["control"]:
        return dict(status="blocked", reason="base control mismatch",
                    anticipated=spec["control"], observed=row["control"])
    if row["actual"] not in (spec["symptom"], spec["expected"]):
        return dict(status="blocked", reason="unrecognized base observation",
                    anticipated=spec["symptom"], observed=row["actual"])
    return {"status": "ready"}


def baseline(folder):
    spec = json.loads((folder / "case.json").read_text(encoding="utf-8-sig"))
    if not all(isinstance(spec[k], str) for k in ("issue", "expected", "symptom", "control")):
        raise ValueError("Expected string fields")
    if spec["expected"] == spec["symptom"] or not spec["issue"].strip():
        raise ValueError("Need a distinct symptom and an issue")
    runs = [observe(folder / "base", i) for i in range(1, 4)]
    return spec, runs, preflight(spec, runs)


def replay(folder):
    probes = [(folder / rev / "probe.py").read_bytes() for rev in ("base", "head")]
    if probes[0] != probes[1]:
        raise ValueError("Probe mismatch")
    spec, observations, check = baseline(folder)
    runs = {"base": observations}
    if check["status"] == "ready":
        runs["head"] = [observe(folder / "head", i) for i in range(1, 4)]
        verdict = classify(spec, runs)
    else:
        verdict = "unstable" if check["reason"] == "base observations vary" else "inconclusive"
    return dict(verdict=verdict, preflight=check, runs=runs, python=platform.python_version(),
                platform=sys.platform, revisions=spec["revisions"], hashes=digest(folder))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    original = json.loads((folder / "report.json").read_text())
    if digest(folder) != original["hashes"]:
        raise SystemExit("Package changed")
    result = replay(folder)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["verdict"] != original["verdict"]))
