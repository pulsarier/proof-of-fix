"""Reconstruct package inputs from local upstream GitHub zip snapshots without running them."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

here = Path(__file__).resolve().parent


def materialize(case, source, target, extra):
    folder = here / case
    report = json.loads((folder / "report.json").read_text())
    spec = json.loads((folder / "case.json").read_text())
    target.mkdir()
    for side, sha in spec["revisions"].items():
        if side not in ("base", "head") or not re.fullmatch("[a-f0-9]{40}", sha):
            raise ValueError("Invalid revision")
        with zipfile.ZipFile(source / (sha + ".zip")) as archive:
            prefix = archive.namelist()[0].split("/")[0]
            entries = set(archive.namelist())
            for rel, wanted in report["hashes"].items():
                if not rel.startswith(side + "/"):
                    continue
                name = rel.split("/", 1)[1]
                if not re.fullmatch(r"[a-zA-Z0-9_/]+[.](py|txt)", name):
                    raise ValueError(name)
                if name == "probe.py":
                    content = (folder / name).read_bytes()
                elif name.startswith("markupsafe/"):
                    content = (extra / name).read_bytes()
                elif name == "humanize/_version.py":
                    content = b'__version__="local"\r\n'
                else:
                    candidates = [prefix + "/" + p + name for p in ("", "src/", "lib/", "lib3/")]
                    content = next((archive.read(p) for p in candidates if p in entries and
                                    hashlib.sha256(archive.read(p)).hexdigest() == wanted), None)
                if content is None or hashlib.sha256(content).hexdigest() != wanted:
                    raise ValueError("Missing file or content mismatch " + rel)
                dest = target / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
    for filename in ("case.json", "replay.py"):
        original = (folder / filename if filename == "case.json"
                    else here.parents[1] / "scripts" / filename)
        content = original.read_bytes()
        if hashlib.sha256(content).hexdigest() != report["hashes"][filename]:
            raise ValueError("Runner or contract changed. Use the release ZIP.")
        (target / filename).write_bytes(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=[f"c{i:02}" for i in range(1, 21)])
    parser.add_argument("archives", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--deps", type=Path, default=Path("deps"))
    args = parser.parse_args()
    materialize(args.case, args.archives, args.destination, args.deps)
