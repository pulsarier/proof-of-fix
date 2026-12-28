import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def replay(source, attempt):
    observation = {"attempt": attempt}
    try:
        with tempfile.TemporaryDirectory() as temporary:
            working = Path(temporary) / "version"
            shutil.copytree(source, working)
            result = subprocess.run(
                [sys.executable, "-E", "-s", "-S", "-B", "probe.py", str(attempt)],
                cwd=working,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=30,
                check=False,
            )
            observation["returncode"] = result.returncode
            observation["stdout"] = result.stdout.decode("utf-8", errors="replace")
            observation["stderr"] = result.stderr.decode("utf-8", errors="replace")

            if result.returncode != 0:
                observation["error"] = "process_error"
                return observation

            try:
                output = json.loads(result.stdout.decode("utf-8"))
            except (ValueError, UnicodeError, RecursionError) as exc:
                observation["error"] = "invalid_json"
                observation["detail"] = str(exc)
                return observation

            if not isinstance(output, dict) or not all(
                isinstance(output.get(key), str) for key in ("actual", "control")
            ):
                observation["error"] = "invalid_output"
                return observation

            observation["actual"] = output["actual"]
            observation["control"] = output["control"]

    except subprocess.TimeoutExpired as exc:
        observation["error"] = "timeout"
        observation["stdout"] = (exc.stdout or b"").decode("utf-8", errors="replace")
        observation["stderr"] = (exc.stderr or b"").decode("utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError, shutil.Error) as exc:
        observation["error"] = "execution_error"
        observation["detail"] = str(exc)

    return observation


def classify(case, observations):
    if case is None:
        return "inconclusive"

    versions = ("base", "head")
    if any(
        "error" in run
        for version in versions
        for run in observations[version]
    ):
        return "inconclusive"

    for version in versions:
        outcomes = {
            (run["actual"], run["control"])
            for run in observations[version]
        }
        if len(outcomes) != 1:
            return "unstable"

    base = observations["base"][0]
    head = observations["head"][0]

    if base["control"] != case["control"]:
        return "inconclusive"
    if head["control"] != case["control"]:
        return "regression"
    if base["actual"] == head["actual"] == case["expected"]:
        return "passes_both"
    if base["actual"] != case["symptom"]:
        return "inconclusive"
    if head["actual"] == case["expected"]:
        return "confirmed"
    return "ineffective"


def verify(directory):
    observations = {}
    case = None

    try:
        data = json.loads((directory / "case.json").read_text(encoding="utf-8"))
        fields = ("issue", "symptom", "expected", "control")
        if not isinstance(data, dict) or not all(
            isinstance(data.get(field), str) for field in fields
        ):
            raise ValueError("Invalid case schema")
        case = {field: data[field] for field in fields}
        observations["case"] = case
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        observations["case_error"] = str(exc)

    for version in ("base", "head"):
        observations[version] = [
            replay(directory / version, attempt)
            for attempt in (1, 2, 3)
        ]

    return {
        "verdict": classify(case, observations),
        "observations": observations,
    }


def main():
    results = {}
    for number in range(1, 21):
        name = f"pr-{number:02d}"
        results[name] = verify(Path(name))
    json.dump(results, sys.stdout, ensure_ascii=True, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()