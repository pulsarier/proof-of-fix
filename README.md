# proof-of-fix

Would this regression test have caught the bug? Run one reviewed observation probe against two Git commits. Give a reviewer a small package they can rerun without the original checkout.

Install with **npx skills add pulsarier/proof-of-fix --skill proof-of-fix** or extract the release folder into your agent's skills directory. Python 3.11+ and Git are required to build evidence. Replay needs Python and any dependencies your example requires.

Ask the agent to use proof-of-fix on an issue and a local PR branch, define the failing behavior before reviewing the solution, prepare a probe and explain which observations justify the verdict.

**v0.2.0** introduced baseline diagnostics and a tool that a fresh reviewer can invoke directly. In the [twenty real PR evaluation](benchmark/github/README.md), a fresh agent reproduced all twenty verdicts across twelve repositories. Sixteen probes confirmed the specific observed repair.

## Probe timeout in v0.3.1

Each probe process now gets 60 seconds on every platform, up from 10. A timeout still blocks confirmation. Allow up to six probe runs per case plus setup and cleanup. Existing bundles retain their original runner. [Windows and Linux results](benchmark/timeouts/README.md)

## Specification review in v0.3.0

[Twenty public PR results](benchmark/contracts/CASES.md) and [release gates](benchmark/contracts/README.md)

When the behavior requested in the issue differs from a subsequent maintainer decision, keep the original contract and probe frozen. A spec_changed verdict explains why the proposed code missed that exact expectation. It remains a non-confirmation with builder exit 1. original_verdict retains the observation-only classification. Without review, prior verdict rules apply.

### Review the decision

1. Write the issue probe, control and exact expected strings before opening the diff. Save their hashes. Run the ordinary comparison first. Preserve the initial evidence.
2. If the result is ineffective, inspect the project's accepted API documentation, merged decision or upstream tests. Require evidence for the exact input and adjacent behavior. An exception alone cannot establish intent.
3. Prepare a reviewed JSON file based on [NetworkX](benchmark/contracts/r06.review.json) or [pytest](benchmark/contracts/r14.review.json). Keep that file outside the checkout. Review the alternative against the stated product decision independently of the observed output.
4. Rebuild a new package using the same probe, contract, base and head plus the optional review.

    python scripts/prove.py repo BASE HEAD case.json probe.py reviewed-bundle --review decision.json

Use a canonical GitHub issue URL in issue. Set head to the full reviewed SHA and probe_sha256 to the SHA-256 of the frozen probe bytes. Source must be a GitHub blob link under the same repository at that exact head. Include the cited Python file on both sides. Use source for that link, excerpt for at least twenty verbatim characters of the decision, rationale for the scope and alternative for the exact observation string including any repr quotes.

Choose reject_input for an intentional rejection, explicit_option for a new mode or revised_output for another documented result. Only explicit_option can explain an unchanged symptom. Test the new option separately. The original probe and acceptance target stay unchanged.

The runner checks the issue, revision, probe digest, source location, quoted substring and observed alternative. It checks the selected local head file, stripping src/ for flat snapshots when appropriate. It trusts the human interpretation and cannot authenticate a maintainer, prove the quote is normative or distinguish two exceptions of the same type. Reject unrelated excerpts manually. A mismatch in the observed alternative keeps the initial verdict. Invalid decision records on an eligible mismatch stop the review. Other verdicts retain precedence, including a failing control. Treat a changed specification as a decision for the reviewer. Report both outcomes and link the evidence.

For blind replay include contract.json when present and withhold report.json. The reviewer sees the stated alternative. The evidence-based interpretation depends on a reviewed policy after the original probe design. The issue-only probe designer does not receive this document.

## Check the control first

Prepare a new folder named draft with case.json and a base subfolder containing the reviewed original code and probe.py. Copy sample.json into case.json or use your own issue contract. The draft can omit revisions. A head folder is unnecessary.

    python scripts/preflight.py draft

Run this before opening a patch. Check three identical base observations and compare the control against an independently derived value. For repr output a string like nan has quotes in its representation. Use repr on known literal values to construct the contract. A mismatch shows the anticipated and observed strings. Confirm types and behavior against the issue. Never copy observed data into the contract just to get a passing result. Keep the initial attempt and record any redesign separately.

Preflight returns 0 when comparisons can proceed, 1 when blocked and 2 for an invalid request. A passing base can proceed to identify a test passing on both sides. The main runner repeats the preflight automatically. Broken or varying baselines stop candidate execution and appear in the report. Any manually written probe can still measure the wrong behavior.

## Withhold original verdicts during review

Copy base, head, case.json, replay.py and contract.json when present for each reviewed bundle under a new folder called blind, one directory per case. Keep the original reports, hashes with outcome labels and score key outside the reviewer's access. Use an isolated disposable machine. Remove secrets and withhold network access from probes. A fresh reviewer does not need a Git checkout.

    python scripts/verify.py inventory blind manifest.json
    python scripts/verify.py run blind manifest.json

Generate the inventory after code review, keep it outside blind and protect it from edits. One folder per case is required. Nested report.json files and symbolic links are rejected. The runner compares file hashes before and after execution. It starts up to three packages concurrently. Independent review should compare actual observations and controls as well as labels.

For a fresh agent with an MCP client, start a local stdio server with the following command using absolute paths. Use a trusted copy of the release scripts outside the packages.

    python scripts/verify.py serve blind manifest.json

The agent can call **replay_reviewed_packages** with an empty object. Approve that specific action after reviewing the inputs. The tool executes the fixed inventory on the machine that hosts it. It takes no paths, commands or URLs from the caller. It caches one run per server process. Start a new process for every independent review. The tool returns actual and control values. Share only synthetic observations. The server requires a trusted workspace and does not provide isolation or authorization itself.

Ask a fresh agent to invoke the tool and return a JSON object mapping IDs to verdicts. Keep your original results private until the agent returns. Check all keys, process failures and missing cases before scoring. Reproducing an inconclusive result counts for replay agreement. Report confirmation yield separately.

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
| spec_changed | A reviewed upstream decision explains the observed alternative. The original request remains unconfirmed. |
| ineffective | Base reproduces the symptom and head still misses the expected result. |
| passes_both | Both versions already pass this scenario. |
| inconclusive | Setup, output format, baseline symptom or base control prevents verification. |
| unstable | Repeated observations vary on either revision. |
| regression | The head changes a previously passing control. |

Errors take precedence over instability, followed by baseline control and head control checks. The builder exits 0 for confirmed, 1 for other verdicts and 2 for input errors. Replay checks file digests and compares the new verdict to the recorded one. It exits 0 on agreement even for a reproduced failure. Hashes detect accidental file changes. Review report integrity and source provenance separately.

The bundled runner targets small Python reproductions. It trusts the probe's measurements. Review test quality, broader regressions, dependencies and environment parity before merging. Three repeats cannot exclude rare intermittent failures.

MIT license
[View the release benchmark and independent replay evidence](benchmark/RESULTS.md)
