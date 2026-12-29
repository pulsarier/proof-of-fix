"""Audit the v0.3.0 study records offline. Never execute third-party probes here."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1] / "scripts"))
from replay import classify, preflight


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def observed(spec, runs):
    require(all(len(group)==3 for group in runs.values()), "Missing observations")
    check = preflight(spec, runs["base"])
    if check["status"] == "ready":
        require("head" in runs, "Candidate missing")
        return classify(spec, runs)
    require("head" not in runs, "Blocked baseline with candidate data")
    return "unstable" if check["reason"] == "base observations vary" else "inconclusive"


def score():
    ids = {f"r{i:02}" for i in range(1,21)}
    labels = load(root / "independent.json")
    manifest = load(root / "inventory.json")
    require(set(labels)==set(manifest)==ids, "Expected all twenty cases")
    reviews = {"r06", "r14"}
    checks = Counter()
    negatives = Counter()
    repeated = 0
    observations = 0
    rows = []
    for name in sorted(ids):
        evidence = load(root / (name + ".json"))
        record = load(root / (name + ".negative.json"))
        case = load(root / (name + ".case.json"))
        local = evidence["windows"]
        remote = evidence["linux"]
        require(hashlib.sha256((root / (name + ".case.json")).read_bytes()).hexdigest()
                == manifest[name]["case.json"], "Case changed")
        original = observed(case, local["runs"])
        hashes = manifest[name]
        require(original == local["original_verdict"], "Local result mismatch")
        require(hashes["base/probe.py"] == hashes["head/probe.py"] == evidence["probe"],
                "Changed probe")
        require(hashes["replay.py"] == hashlib.sha256((root.parents[1]/"scripts/replay.py").read_bytes()).hexdigest(),
                "Wrong runner")
        require(observed(case,record["runs"]) == record["verdict"], "Control classification mismatch")
        negatives[record["verdict"]] += 1
        for result in (local,remote):
            raw = observed(case,result["runs"])
            require(raw == result["original_verdict"], "Original result lost")
            wanted = raw
            if name in reviews:
                path = root / (name + ".review.json")
                review = load(path)
                require(hashlib.sha256(path.read_bytes()).hexdigest()==hashes["contract.json"], "Review changed")
                require(review["head"] == case["revisions"]["head"] and review["issue"]==case["issue"]
                        and review["probe_sha256"]==evidence["probe"], "Wrong contract")
                require(raw == "ineffective" and result["runs"]["head"][0]["actual"] == review["alternative"]
                        and result["contract_review"] == dict(matched=True,evidence=review), "Wrong alternative")
                wanted = "spec_changed"
            require(wanted == result["verdict"], "Unexpected change to a label")
        require(local["runs"] == remote["runs"] or local["verdict"] != remote["verdict"], "Observation mismatch")
        require(original == evidence["previous"] or
                (name in ("r08","r10") and original=="inconclusive"
                 and any(row.get("error")=="timeout" for seq in local["runs"].values() for row in seq)),
                "Unexpected change to raw verdict")
        require(remote["original_verdict"] == evidence["previous"], "Baseline study mismatch")
        require(not (local["verdict"]=="confirmed" and evidence["previous"]!="confirmed"), "New confirmation")
        checks[local["verdict"]] += 1
        repeated += labels[name] == remote["verdict"] == local["verdict"]
        observations += local["runs"] == remote["runs"]
        rows.append([name,evidence["url"],evidence["previous"],local["verdict"],remote["verdict"],
                     labels[name],record["verdict"]])
    print("First run",dict(checks))
    print("Unchanged",dict(negatives))
    print("Independent matches",repeated,"exact series",observations)
    require(repeated >= 18 and negatives["confirmed"] == 0, "Release threshold missed")
    return rows


if __name__ == "__main__":
    score()
