# v0.3.0 release study

[Case table with linked PRs](CASES.md) | [NetworkX decision](r06.review.json) | [pytest decision](r14.review.json)

## Gates

The thresholds from v0.2.0 were zero observed false confirmations and at least 18 matching independent verdicts across twenty PRs. The first scored Windows run and the fresh Linux agent agreed on 18 of 20 verdicts. All repeated observations matched on those eighteen cases. The original 20 unchanged-code controls were repeated with the v0.3.0 evaluator. No control produced a confirmation. Human review of the issue, probe and observed changes found no false confirmation within the tested scenarios. This assessment is scoped to the frozen inputs, without independent adjudication of all possible behavior.

| Outcome | Windows | Hosted Linux |
| --- | ---: | ---: |
| confirmed | 13 | 15 |
| spec_changed | 2 | 2 |
| passes_both | 1 | 1 |
| inconclusive | 4 | 2 |

## What stayed fixed

The study reuses all twenty public PRs in the second public evaluation. The [original sample](../github/README.md) is a separate historical study. Compare the same twenty with the [v0.2.0 archive of the second study](https://github.com/pulsarier/proof-of-fix/releases/tag/v0.2.0). The seven repositories include CPython, NetworkX, SymPy, Rich, pytest, Requests and urllib3. All sources, dependency shims, probes, controls, case contracts and revisions from the hosted image stayed byte-identical. The runner changed and two review records were added. The inventory contains only blind inputs. Both systems used CPython 3.12.10 with three attempts per executed revision. A baseline failure blocks candidate execution.

The cases here are a regression study on a familiar sample. Two policy decisions were known before retesting. A human supplied the interpretations and the acceptance strings. The replay agent received the same policy evidence without answer labels. This measures whether a reviewed decision is applied reproducibly. Discovering the policy independently is a separate task.

## Review decisions

1. [NetworkX PR 9136](https://github.com/networkx/networkx/pull/9136) rejected inputs with fewer than two terminal nodes. With one terminal the original returned an empty list. The candidate raised ValueError and the two-terminal control was stable. The [separate check](r06.supplement.json) captured the rejection message. The issue requested a singleton graph. The issue expectation remains unmet.
2. [pytest PR 15433](https://github.com/pytest-dev/pytest/pull/15433) kept the default for prepending to an empty environment variable. The original call still returns a string with a trailing separator. The [separate check](r14.supplement.json) recorded a warning on the new default, the original value with keep and the requested value with skip. The old revision rejected both options. These extra checks explain the change and do not count toward the gate.

For both cases original_verdict stays ineffective. Neither gains a confirmation. Both reviewed alternatives were checked against the matching upstream source excerpts and concrete observations. No other PR received an alternative.

## Reproducibility and limitations

A fresh ephemeral Codex session called the fixed Linux replay tool once. Its call dispatched an independent GitHub-hosted Ubuntu machine. The reviewed inputs were mounted read-only in a container with networking disabled. The tool withheld original reports, classifications and scoring data. The agent returned independent.json from raw evidence. The receipt records the private workflow run and digests. The first machine used Windows. See each case JSON for both observation series.

Two local SymPy trials exceeded the unchanged ten-second process limit. In r08 a baseline timeout stopped execution. In r10 one candidate attempt timed out. The hosted machine reproduced all 20 original v0.2.0 observation series. Isolated diagnostic runs are recorded separately. r10 confirmed on retry and r08 timed out again. No retries replaced the first scored outcome. Reproducible abstentions for Rich and Requests count toward agreement. The CPython argument probe passed before the fix. These probes exercise public library behavior on selected files and do not cover full upstream test suites.

## Audit

From the repository root run the offline evidence checker with Python 3.11 or later.

    python benchmark/contracts/score.py
    python benchmark/github/check.py
    python -m unittest -v

The first command recomputes the release labels from raw evidence and controls. It checks the release thresholds for unchanged pairs and replay agreement. Manual review of false confirmations remains a separate requirement. The second command audits the prior public archive using its pinned v0.2.0 verifier. The public release excludes third-party source trees. See CASES.md and individual case contracts for upstream references. Hashes identify the exact snapshots. The workflow recipe in workflow.txt requires the private reviewed inputs.
