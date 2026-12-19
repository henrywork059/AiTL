# Core agent rules
Maximize useful implementation per AI token. Competition presentation first; preserve safety, privacy, reliability and working functionality.

## Authority and context
- Only mesh-core; no main changes, force-push or history rewrite. Legacy code is reference only. Major scope, architecture, dependencies and releases require owner approval; routine work is delegated.
- Read AGENTS and STATE once per task. PROJECT owns scope/acceptance; ARCHITECTURE owns contracts/module paths. Read only applicable sections; reuse context across related edits. Check branch, HEAD and local changes at start; never discard changes or switch over dirty work.
- Inspect source owners, relevant ranges, direct dependencies and tests as needed. Expand for uncertainty or safety risks. Batch independent reads, avoid repeated inventories and audits, report concise diffs/failures without losing necessary evidence.
- Implement approved milestones directly. Preserve code/data and reuse existing modules; keep interfaces explicit, behavior deterministic and resources bounded. Split by responsibility. Avoid duplicate owners, speculative work, unrelated refactors, new dependencies and premature abstraction. Prefer shared presentation helpers, targeted updates and a single refresh owner per view.
- Use economical reasoning for routine work, deeper review for difficult/safety-critical changes. Avoid routine subagents; bound and separate their tasks when needed. Continue autonomously until milestone completion, genuine blocker, required owner decision, unexpected HEAD movement or execution limit.

## Safety and evidence
No public-road actuation or traffic-cabinet integration; controlled physical demos require explicit authorization and appropriate safety validation. Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback for missing/stale data. Protect credentials and personal/saved data; never commit secrets or runtime records.
Classify evidence as measured, executed simulation, estimate, external literature, proposed or synthetic. Never invent results, capabilities or endorsements.

## Delivery
1. Establish observable acceptance if needed, inspect relevant code and implement. Preserve existing tests; add tests only on explicit request or when essential to specify a critical safety contract.
2. Owner validates virtual candidates on PC. No AI test execution, builds, browser runs, CI monitoring or test-infrastructure work unless explicitly requested. Review affected source/diff and correct defects. Record deferred checks in STATE. Untested candidates remain unverified; CI is not acceptance. Never claim unexecuted checks passed.
3. STATE holds current candidate/baseline, status, next action, blockers and unverified checks. Use PROJECT/Git for completed details; update other docs only for changed decisions or owners. No duplicate plans, audits, release bundles or handoffs.
4. Recheck remote HEAD; stop on unexpected movement. Commit coherent changes, push without force and verify remote HEAD.
5. Report changes, SHA, blockers and unverified limitations; include concise PowerShell pull/run commands when needed. Correct owner-reported defects directly.

Version X_Y_Z: new candidate increments Z exactly once; fixes to an unaccepted candidate retain version; X/Y require approval. Only explicit owner PASS establishes baseline.
