"""Create a replay bundle from selected files in two local Git commits."""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from replay import replay


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], timeout=20)


def build(repo, base, head, scenario, probe, output, review=None):
    spec = json.loads(scenario.read_text(encoding="utf-8-sig"))
    files = spec.pop("files")
    if not isinstance(files, list) or not files or len(files) > 100:
        raise ValueError("List 1 to 100 files")
    for name in files:
        if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_./-]+", name)
                or any(part in ("", ".", "..", ".git") for part in name.lower().split("/"))
                or name.lower() == "probe.py"):
            raise ValueError("Invalid relative file path")
    refs = {label: git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
            for label, ref in (("base", base), ("head", head))}
    if refs["base"] == refs["head"]:
        raise ValueError("Choose different commits")
    if output.exists():
        raise ValueError("Output must be a new folder")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp) / "bundle"
        folder.mkdir()
        spec["revisions"] = refs
        (folder / "case.json").write_text(json.dumps(spec, indent=2), encoding="utf8")
        code = probe.read_bytes()
        for label, sha in refs.items():
            dest = folder / label
            dest.mkdir()
            (dest / "probe.py").write_bytes(code)
            for name in files:
                if not git(repo, "ls-tree", sha, "--", name).startswith((b"100644 ", b"100755 ")):
                    raise ValueError("Missing or unsupported file " + name)
                path = dest / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(git(repo, "cat-file", "blob", sha + ":" + name))
        shutil.copyfile(Path(__file__).with_name("replay.py"), folder / "replay.py")
        if review is not None:
            shutil.copyfile(review, folder / "contract.json")
        report = replay(folder)
        (folder / "report.json").write_text(json.dumps(report, indent=2), encoding="utf8")
        folder.rename(output)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("repo", "base", "head", "scenario", "probe", "output"):
        parser.add_argument(key, type=str if key in ("base", "head") else Path)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()
    try:
        report = build(**vars(args))
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    raise SystemExit(int(report["verdict"] != "confirmed"))
