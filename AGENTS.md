# Core agent rules
Maximize useful implementation per AI token. Competition presentation first; preserve safety, privacy and working functionality.

## Authority and context
- Work only on mesh-core; no main changes, force-push or history rewrite. Legacy code is reference only. Owner approves major scope, architecture, dependencies and releases; routine work is delegated.
- At session start check branch, HEAD and local changes; never discard changes or switch over dirty work. Read AGENTS and STATE once per development session; reuse while unchanged. Track their revisions and refresh changed documents when HEAD changes; stop on unexpected movement. PROJECT owns scope/acceptance; ARCHITECTURE owns contracts/module paths. Read applicable sections only.
- Locate owners via ARCHITECTURE's source index. Prefer revision-pinned line ranges for inspection; expand for dependencies, uncertainty or safety. Batch independent reads. Retain fetched/edited source where tools permit; isolated calls may require refetching full content for publication. Never assume persistent variables or reconstruct unseen source. Reuse verified own revisions; avoid duplicate model-visible full-file output.
- Use deterministic localized patches with exact expected occurrence counts and revision checks; abort on mismatch and inspect again. Preserve untouched content. Review changed ranges and relevant surrounding contracts before publication. Tool output: emit relevant excerpts, concise diffs, errors, counts and SHAs, not full responses or unchanged files. Never truncate evidence needed for correctness.
- Implement small approved changes directly without separate planning commits (T14); batch related app and doc changes into coherent publications (T15). Antigravity owns implementation and publication during the session; stop on unexpected HEAD movement, blocker, owner decision or execution limit (T19). Use economical reasoning; deepen for difficult/safety-critical work. Avoid routine subagents; bound and separate necessary tasks.
- Preserve code/data, reuse modules and shared presentation helpers; keep interfaces explicit, behavior deterministic, resources bounded and one refresh owner per view. Split by responsibility only when justified; avoid duplicate owners, speculation, unrelated refactors, new dependencies and premature abstraction.

## Safety and evidence
No public-road actuation or traffic-cabinet integration; controlled physical demos require explicit authorization and appropriate safety validation. Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback for missing/stale data. Protect credentials and personal/saved data; never commit secrets or runtime records.
Classify evidence as measured, executed simulation, estimate, external literature, proposed or synthetic. Distinguish implemented, inspected, pending and owner-validated work; source inspection alone does not establish completeness (T17). Never invent results, capabilities or endorsements.

## Delivery
1. Establish observable acceptance as needed; inspect, implement and review affected source/diff. Preserve tests; add only on explicit request or to specify a critical safety contract.
2. Owner validates virtual candidates on PC. No AI tests, builds, browser runs, CI monitoring or test-infrastructure work unless requested. Correct source defects; record deferred checks in STATE. Untested candidates remain unverified; CI is not acceptance.
3. STATE holds candidate/baseline, active status, next action, blockers and pending acceptance checks. Use requirement IDs and concise acceptance references instead of duplicating descriptions (T18). Keep completed detail in PROJECT/Git; update other docs only for changed decisions or owners. No duplicate plans, audits, release bundles or handoffs.
4. Before each publication recheck HEAD; stop on unexpected movement. Commit coherently, push without force and verify remote HEAD. Reuse verified own revisions for subsequent work.
5. Report only completed changes, commit SHA, blockers and pending validation (T20); omit repeated history, progress dashboards and routine confirmation prompts. Include PowerShell pull/run steps as needed. Never claim unexecuted checks passed. Correct owner-reported defects directly.

Version X_Y_Z: new candidate increments Z exactly once; fixes to unaccepted candidate retain version; X/Y require approval. Only explicit owner PASS establishes baseline.
