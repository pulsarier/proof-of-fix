# v0.2.0 public Python PR study

[Case table with GitHub links](CASES.md) and [CSV with revisions](results.csv)

Twenty additional merged PRs from twelve Python repositories. The executable behavior of the reviewed snapshot pairs supports 16 narrow confirmations, two probes that already pass, one changed neighboring behavior and one failed control. The original verdicts and all repeated observations agreed with a fresh tool-driven agent on 20/20. Zero unchanged pairs were confirmed. The gate was zero observed false confirmations and at least 18 of 20 fresh matches. Counts include every chosen case.

## How the probes were designed

We chose linked public issues with small offline reproductions from merged GitHub PR metadata and capped each project at three cases. The selection favors small pure Python libraries. We checked for exact PR overlap with the preceding public study. All 20 were new. No substitutions followed execution.

A separate Codex CLI session with tools disabled by instruction received issue titles and issue text excerpts of up to 1450 characters. The evaluator removed some proposed-fix sections. Some issue descriptions contain reproductions or implementation suggestions. The designer had no PR descriptions, patches, submitted tests or checkout. The probe definitions, exact output strings and adjacent controls were frozen before source retrieval. SHA-256 of the raw design JSON is 2cf707a104d4a8540c0c01460ae1eaee937f7a83d3b0ab8c49b19d1526e14163. The raw design file is designs.json. The probe in each case includes a common JSON wrapper recording repr or the exception class. Frozen probes include the failed attempts.

We checked both GitHub commit IDs and merge status via the PR API. A benchmark adapter downloaded GitHub archives for those hashes and selected package Python and text files. The unchanged observation engine ran the same probe in fresh directories three times per revision on Windows with Python 3.12.10. Cases c06 and c07 used pure Python MarkupSafe 2.1.5. For c13 a local version placeholder filled in generated metadata. We used the recorded PR head and base. No upstream test suite was used to design probes or scored as a separate oracle.

## Findings worth reviewing

- c06 caught a control regression. The small float 0.00001 changed from an unmatchable URL to a matchable one. An extra diagnostic reproduced a different result for 1.0. The base built /1.0 and the candidate built /1. which failed matching. This concerns the recorded PR head. Later releases may differ.
- c05 tested the type's own metavar while the PR changed the surrounding argument formatting. c13 checked an exact unit boundary already handled by the base. Both passed before the patch.
- c11 attempted to patch an unavailable module attribute. Both the control and observation raised AttributeError. The base check blocked candidate execution. This is a probe-design failure.
- c14 checks equal repeated header values only. c16 checks retention of one character. c20 checks a limited set of exported names. A confirmed observation has a narrower scope than the full PR.

The evaluator reviewed issue contracts, base symptoms, stable controls and upstream changes for the confirmed cases. No observed false confirmations. This was a manual assessment without an independently adjudicated truth set. The twenty separate negative trials used the base files for both sides through the classifier. Seventeen were ineffective, two passed both and one was inconclusive. A negative trial is an extra check outside the twenty PRs. Agreement on inconclusive cases counts toward reproducibility. The observed sample confirmation yield is 80 percent.

## Fresh verification

An initial session could not obtain interactive tool approval. It returned no results. A new Codex CLI session with automatic approval review invoked the local replay_reviewed_packages tool once. Each of its twenty packages contained only case.json, replay.py, base and head. Original reports, baseline observations and verdict keys were withheld. The agent requested execution directly through the tool and returned the verdict map in verifier.json. The tool used the same classification logic and a shared Python environment. This measures operational reproducibility. It provides no independent specification of what correct behavior means.

## Verify the evidence

From the project root run the following offline check.

    python benchmark/github/check.py

This recomputes verdicts from saved observations, checks agreement and the unchanged controls. For each case the initial report's file inventory also includes baseline.json. The blind inventory excludes this file. Review manifest.json and individual report hashes. Contract and probe files are included. Third-party source code must be obtained from upstream.

To reconstruct one reviewed bundle, download the two source ZIPs at https://codeload.github.com/OWNER/REPO/zip/SHA from the PR and commit columns in results.csv into archives/SHA.zip. Keep the original GitHub ZIP layout. For Werkzeug provide the unpacked MarkupSafe 2.1.5 package under deps/markupsafe. Use the release ZIP to avoid line-ending changes. Run in an empty working area using absolute paths to these scripts as needed.

    python benchmark/github/rebuild.py c06 archives blind/c06 --deps deps
    python scripts/verify.py inventory blind inventory.json
    python scripts/verify.py run blind inventory.json

Create blind first. Use a new inventory filename and check the source against the published manifest before running. The rebuild script writes only the files selected by their recorded digests. Review source and probes in an isolated environment before execution. A different Python version or platform may affect results.


For the v0.2.0 study the checker and rebuild command use the original archived [runner](v020/replay.py) so file digests match the frozen results. The current scripts are used in the [v0.3.0 rerun](../contracts/README.md).
