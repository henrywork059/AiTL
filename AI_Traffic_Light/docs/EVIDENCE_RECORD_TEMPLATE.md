# M.E.S.H. — evidence record and reproducibility template

Use this template for a discrete engineering change, simulation experiment, approved controlled test, or research report claim. It is a reusable recording aid, not an extra mandatory report per small patch. Store actual release evidence in the existing patch/testing/roadmap records; keep sensitive or bulky artifacts in authorized local storage. This page does not contain measured results.

## Record header

| Field | Value to fill in |
| --- | --- |
| Record identifier / date / timezone | |
| Objective, roadmap/WP/WL/LC identifiers if applicable | |
| Exact repository SHA, branch, VERSION / passed baseline | |
| Change, baseline and comparator | |
| Evidence class | Measured / actually executed simulation / estimate with assumptions / external literature / proposed / illustrative-synthetic |
| Source, provenance, scope and authorization | |
| Environment (OS, CPU/GPU/RAM, software/dependency versions; camera/model/config if relevant) | |
| Input manifest / artifact hash / local evidence location | |
| Exact command(s), configuration, seed(s) and repetitions | |
| Acceptance criteria set before results | |
| Exclusions, data quality, missing observations and privacy constraints | |

For a code patch, also record the pre/post SHA, affected owners/contracts, test commands and outcomes, rollback and unrun checks. For an estimate, state the equation, inputs, assumptions, units, uncertainty and sensitivity instead of calling it measured. For external evidence, record bibliographic source, publication date, exact claim and transfer limits.

## Experiment design

Use unchanged baseline fixed-time, adaptive and cooperative policies only where applicable and genuinely executed. Match arrival streams, scene/configuration, run length, warm-up, random seed and evaluation definitions across comparable arms. Record all arms, failed runs and reasons for exclusion; never discard unfavorable cases after viewing outcomes. Keep the reserved holdouts and research freeze intact.

| Metric | Definition / denominator | Unit and scope | Baseline | Comparator | Difference / uncertainty |
| --- | --- | --- | --- | --- | --- |
| Example placeholder: pedestrian wait | Define actual start/end and censored cases | seconds/person | not run | not run | unavailable |
| Example placeholder: throughput | Define completed exits and observation window | vehicles/hour | not run | not run | unavailable |

For each metric, report sample size, aggregation method, units, missing/censored observations and whether change is beneficial. Queue length in metres is not inferred from visible contact span. Unknown remains unavailable; do not replace missing with zero. Do not claim emissions or safety improvement solely from reduced simulated waiting time. For measured tracking, identify ground truth and matching procedure, camera coverage/calibration, association ambiguity and uncertainty.

## Validation result

| Check / test case | Expected | Observed | Status | Evidence reference |
| --- | --- | --- | --- | --- |
| | | | not run | |

Report exact CI run and tested SHA; separate PR, push, promotion, local software, manual browser, real hardware, specialized accuracy, resource and endurance qualification. A successful test is not owner PASS. A failed or blocked check must remain visible. State whether any safety invariant failed; improvement in other metrics cannot compensate.

## Claim and handoff

- Supported conclusion: narrow claim justified by the actual evidence.
- Unsupported conclusions: what must not be inferred (e.g. field efficacy from synthetic runs).
- Uncertainty, limitations, negative findings and residual risks.
- Remaining gates, next action and rollback.
- Owner acceptance status and explicit authorization reference if received.

See [DOCUMENTATION_MAP](DOCUMENTATION_MAP.md), [PATCH_PLAYBOOK](PATCH_PLAYBOOK.md), [LOCAL_TESTING](LOCAL_TESTING.md), [DETECTOR_HOLDOUT](DETECTOR_HOLDOUT.md) and [POLICY_VERIFICATION_MATRIX](POLICY_VERIFICATION_MATRIX.md). Do not commit private imagery, credentials, personal identities, unauthorized model weights or runtime datasets. Use hashes and redacted references when the underlying material cannot be shared.
