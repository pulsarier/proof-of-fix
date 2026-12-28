"""Construct twenty local PR equivalents with distinct Git commit pairs."""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "scripts"))
from prove import build

# Title, original expression, proposed expression, probe, observed, desired,
# control input, control expectation. The checker sees only the issue contract.
cases = [
    ("Include the minimum age", "x > 18", "x >= 18", 18, False, True, 21, True),
    ("Preserve zero quantities", "x or 1", "1 if x is None else x", 0, 1, 0, 5, 5),
    ("Trim trailing spaces", "x.lstrip()", "x.strip()", "a ", "a ", "a", " b", "b"),
    ("Normalize uppercase suffix", "x.endswith('.jpg')", "x.lower().endswith('.jpg')", "A.JPG", False, True, "a.jpg", True),
    ("Round minutes up to hours", "x // 60", "(x+59)//60", 61, 1, 2, 60, 1),
    ("Keep only unique names in insertion order", "sorted(set(x))", "list(dict.fromkeys(x))", ["z","a","z"], ["a","z"], ["z","a"], ["b"], ["b"]),
    ("Keep cents in totals", "sum(map(int,x))", "sum(x)", [1.5,2.5], 3, 4.0, [2], 2),
    ("Preserve a trailing slash", "x.rstrip('/')", "x.strip('/')", "docs/", "docs", "docs/", "abc", "abc"),
    ("Accept an empty title", "bool(x)", "len(x)>0", "", False, True, "a", True),
    ("Clamp negative stock to zero", "x", "abs(x)", -3, -3, 0, 4, 4),
    ("Repair leap year detection for 2000", "x%4==0 and x%100!=0", "x%4==0 and x%100!=0 or x%400==0", 2024, False, True, 2023, False),
    ("Handle uppercase PDF extension", "x.endswith('.pdf')", "x.lower().endswith('.pdf')", "x.pdf", False, True, "x.csv", False),
    ("Normalize a negative discount of minus one", "abs(x)", "abs(int(x))", -1, -1, 1, 2, 2),
    ("Upper bound includes 10", "x<10", "x<=10", 10, False, True, 2, True),
    ("Lower bound includes 1", "x>1", "x>=1", 1, False, True, 2, True),
    ("Preserve empty labels", "x or 'N/A'", "x if x is not None else 'N/A'", "", "N/A", "", "foo", "foo"),
    ("Normalize leading spaces", "x", "x.strip() if attempt%2 else x", " x", " x", "x", "a", "a"),
    ("Uppercase region", "x if attempt%2 else x.upper()", "x.upper()", "us", "us", "US", "UK", "UK"),
    ("Replace negative values with one while preserving zero", "max(x,-1)", "max(x,1)", -1, -1, 1, 0, 0),
    ("Allow the first seat and keep later seats", "x>1", "x==1", 1, False, True, 3, True),
]

probe = """import json
import sys
from app import evaluate

attempt = int(sys.argv[1])
print(json.dumps(dict(actual=repr(evaluate({!r}, attempt)), control=repr(evaluate({!r}, attempt)))))
"""


def run(folder):
    repo = folder / "repo"
    bundles = folder / "bundles"
    bundles.mkdir(parents=True)
    repo.mkdir()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()
    git("init", "-q", "-b", "main")
    git("config", "user.name", "pulsarier")
    git("config", "user.email", "335746173+pulsarier@users.noreply.github.com")
    git("config", "core.autocrlf", "false")
    git("config", "commit.gpgsign", "false")
    for i, (title, old, new, value, symptom, expected, neighbor, control) in enumerate(cases, 1):
        name = f"pr-{i:02}"
        scenario = folder / "issue.json"
        scenario.write_text(json.dumps(dict(issue=title, files=["app.py"], symptom=repr(symptom),
                                            expected=repr(expected), control=repr(control))))
        check = folder / "probe.py"
        check.write_text(probe.format(value, neighbor))
        for side, expr in (("base", old), ("head", new)):
            setup = "import missing_sample_package\n" if (i,side) in (
                (14,"base"), (15,"head"), (16,"base"), (16,"head")) else ""
            (repo / "app.py").write_text(setup + "def evaluate(x, attempt):\n    return " + expr + "\n")
            git("add", "app.py")
            git("commit", "-qm", name + " " + side)
            git("tag", name + "-" + side)
        (folder / (name + ".diff")).write_text(git("diff", "HEAD~1", "HEAD") + "\n")
        report = build(repo, "HEAD~1", "HEAD", scenario, check, bundles / name)
        print(name, report["verdict"], flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())


