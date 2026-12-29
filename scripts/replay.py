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
                                    cwd=target, capture_output=True, timeout=60)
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


def review_contract(folder, spec, runs, original):
    """Interpret a frozen result using an optional, independently reviewed decision."""
    note = folder / "contract.json"
    if original != "ineffective":
        return original, None
    if not note.exists():
        return original, None
    decision = json.loads(note.read_text(encoding="utf-8-sig"))
    fields = {"issue", "head", "probe_sha256", "alternative", "policy", "source",
              "excerpt", "rationale"}
    if not isinstance(decision, dict) or set(decision) != fields or not all(
            isinstance(v, str) and v.strip() for v in decision.values()):
        raise ValueError("Incomplete contract review")
    sha = spec["revisions"]["head"]
    if (decision["issue"] != spec["issue"] or decision["head"] != sha
            or decision["probe_sha256"] != hashlib.sha256((folder / "base/probe.py").read_bytes()).hexdigest()):
        raise ValueError("Review does not match issue, revision or probe")
    repo = spec["issue"].split("/issues/")[0]
    if not repo.startswith("https://github.com/") or repo.count("/") != 4:
        raise ValueError("Expected a GitHub issue URL")
    prefix = repo + "/blob/" + sha + "/"
    if not decision["source"].startswith(prefix):
        raise ValueError("Evidence must cite the reviewed revision")
    rel = decision["source"][len(prefix):].split("#")[0]
    if rel.startswith("src/") and not (folder / "head/src").exists():
        rel = rel[4:]
    if not rel.endswith(".py") or not all(part.isidentifier() for part in rel[:-3].split("/")):
        raise ValueError("Use a relative Python module path")
    file = (folder / "head" / rel).resolve(strict=True)
    if not file.is_relative_to((folder / "head").resolve()) or file.name == "probe.py":
        raise ValueError("Evidence must reference upstream source")
    if len(decision["excerpt"].strip()) < 20 or decision["excerpt"] not in file.read_text(encoding="utf8"):
        raise ValueError("Verify the quoted contract against the head snapshot")
    policy = decision["policy"]
    if policy not in ("reject_input", "explicit_option", "revised_output"):
        raise ValueError("Unknown policy")
    alternative = decision["alternative"]
    if alternative == spec["expected"] or (alternative == spec["symptom"] and policy != "explicit_option"):
        raise ValueError("A retained default requires an explicit alternative")
    if runs["head"][0]["actual"] != alternative:
        return original, dict(matched=False, evidence=decision)
    return "spec_changed", dict(matched=True, evidence=decision)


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
    raw = verdict
    verdict, review = review_contract(folder, spec, runs, raw)
    return dict(verdict=verdict, original_verdict=raw, contract_review=review, preflight=check, runs=runs, python=platform.python_version(),
                platform=sys.platform, revisions=spec["revisions"], hashes=digest(folder))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    original = json.loads((folder / "report.json").read_text())
    if digest(folder) != original["hashes"]:
        raise SystemExit("Package changed")
    result = replay(folder)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["verdict"] != original["verdict"]))
