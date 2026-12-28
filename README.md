# proof-of-fix

Would this regression test have caught the bug? Run one reviewed observation probe against two Git commits. Give a reviewer a small package they can rerun without the original checkout.

Install with **npx skills add pulsarier/proof-of-fix --skill proof-of-fix** or extract the release folder into your agent's skills directory. Python 3.11+ and Git are required to build evidence. Replay needs Python and any dependencies your example requires.

Ask the agent to use proof-of-fix on an issue and a local PR branch, define the failing behavior before reviewing the solution, prepare a probe and explain which observations justify the verdict.

## Try the offline benchmark

Use a new output directory. The benchmark creates a disposable local Git repository with twenty synthetic base/head pairs, tags, diffs and evidence folders. It never opens remote pull requests.

    python benchmark/run.py trial
    python trial/bundles/pr-01/replay.py
    python -m unittest -v

To repeat the blind check, copy each bundle's base, head, case.json and replay.py into a separate working area. Keep report.json and the answer key outside it. Ask a fresh agent to import replay.py and call replay(folder) on each folder in a fresh Python process. Save a JSON object mapping pr-01 through pr-20 to verdict strings.

    python benchmark/score.py trial/bundles independent.json

The scorer checks the release thresholds of zero false confirmations and at least 18 reproduced verdicts. Also inspect the correct count because matching erroneous verdicts can be reproducible. The key resides in benchmark/expected.json. The example runner never loads it.

## Use a local project

Select two commits, a reviewed probe and a scenario file outside the checkout. See the [first sample contract](sample.json) and [probe](probe.py). The first sample uses the minimum age rule in the generated repository.

    python scripts/prove.py trial/repo pr-01-base pr-01-head sample.json probe.py review
    python review/replay.py

Replace the first three arguments with your local path and commit references. The output directory must be new with an existing parent. Select 1 to 100 regular Git files present at the same relative paths on both sides. Include every dependency needed by the probe. Use simple ASCII paths. Working tree edits, symlinks, submodules and environment setup are outside the snapshot.

The issue describes the contract. Supply symptom, expected and control as exact strings. The probe prints one JSON object containing actual and control strings. Independently verify the adjacent control. Convert an expected exception to a specific observed value only when the exception is the reported symptom. Unhandled process errors remain inconclusive.

The engine runs each side three times in new temporary folders, passing attempt numbers 1 through 3. It uses the current Python interpreter with -E -s -S -B. Site packages are disabled. Use the standard library or included reviewed modules. Each run has a ten-second timeout. The package includes source snapshots, identical probe copies, case.json, replay.py and report.json with hashes and observed results. Review the code before running any package. Temporary copies share the host's permissions, filesystem access and network. Use a separate sandbox for untrusted code. Output can include sensitive stderr and source files.

## Interpret the outcome

| Verdict | Observation |
| --- | --- |
| confirmed | The exact reported symptom occurs on base, head meets the expectation and both controls pass consistently. |
| ineffective | Base reproduces the symptom and head still misses the expected result. |
| passes_both | Both versions already pass this scenario. |
| inconclusive | Setup, output format, baseline symptom or base control prevents verification. |
| unstable | Repeated observations vary on either revision. |
| regression | The head changes a previously passing control. |

Errors take precedence over instability, followed by baseline control and head control checks. The builder exits 0 for confirmed, 1 for other verdicts and 2 for input errors. Replay checks file digests and compares the new verdict to the recorded one. It exits 0 on agreement even for a reproduced failure. Hashes detect accidental file changes. Review report integrity and source provenance separately.

The bundled runner targets small Python reproductions. It trusts the probe's measurements. Review test quality, broader regressions, dependencies and environment parity before merging. Three repeats cannot exclude rare intermittent failures.

MIT license
[View the release benchmark and independent replay evidence](benchmark/RESULTS.md)
