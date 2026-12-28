# Release evidence for v0.1.0

The release gate was zero false confirmations and at least 18 independently reproduced verdicts out of 20. The final Windows run used Python 3.12 and Git. All 20 matched the predeclared labels. Both replay methods matched all 20.

| Local PR IDs | Expected and observed | Fresh agent matches |
| --- | --- | ---: |
| 01 to 07 | confirmed | 7/7 |
| 08 to 10 | ineffective | 3/3 |
| 11 to 13 | passes_both | 3/3 |
| 14 to 16 | inconclusive | 3/3 |
| 17 and 18 | unstable | 2/2 |
| 19 and 20 | regression | 2/2 |

These are synthetic Python pull request equivalents generated locally with real base and head commits. The examples use tiny functions, supplied observation contracts and one adjacent check each. Cases 17 and 18 simulate intermittent behavior deterministically via the attempt number. Cases 14 to 16 simulate an unavailable dependency. The benchmark exercises the runner and reproducibility of the packages. It leaves independent probe design on unfamiliar production projects unmeasured.

The first development run rejected case 07. The fixture expected the string 4 and the repaired cents calculation produced 4.0. I corrected the fixture's expected representation to 4.0 before rerunning all cases. The verdict code and class labels stayed the same.

The first verifier session could not launch commands. A fresh Codex CLI session subsequently ran each package's replay function in a separate process from copies containing only the two snapshots, scenario and replay code. It received the protocol and no original verdicts. See [agent outputs](agent.json). A separate agent wrote an [independent runner](independent_runner.py) using the protocol and sample schema. The host executed it against those same copies for 120 process runs. See [independent verdicts](independent.json). Both checks used the same host and Python installation.

To reproduce the second method generate the trial per README.md. Use only reviewed synthetic packages. From trial/bundles run python ../../benchmark/independent_runner.py and save its JSON outside the bundles. Extract each object's verdict field into a map keyed by PR ID. Run score.py on that map. To reproduce the first method independently withhold the saved results from the verifier.

The benchmark reports scenario-specific behavior. It cannot establish a general false-positive rate for real repositories.
