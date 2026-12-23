# Core agent rules
Maximize useful implementation per AI token. Competition presentation first; preserve safety, privacy and working functionality.

## Authority and context
- Work only on mesh-core; no main changes, force-push or history rewrite. Legacy code is reference only. Owner approves major scope, architecture, dependencies and releases; routine work is delegated.
- At session start check branch, HEAD and local changes; never discard changes or switch over dirty work. Read AGENTS and STATE once per development session; reuse while unchanged. Track their revisions and refresh changed documents when HEAD changes; stop on unexpected movement. PROJECT owns scope/acceptance; ARCHITECTURE owns contracts/module paths. Read applicable sections only.
- Fetch affected source once per revision, retaining it for inspection, edits and diff review. Batch independent reads; reuse edited content after own commits. Refetch only changed, missing or uncertain context. Inspect direct dependencies/tests as needed; expand for safety or uncertainty. Avoid repeated inventories and full-file output when targeted ranges suffice.
- Implement approved milestones directly, batching related small changes in one session with coherent individual commits. Continue without routine confirmation until completion, blocker, owner decision, unexpected HEAD movement or execution limit. Use economical reasoning; deepen for difficult/safety-critical work. Avoid routine subagents; bound and separate necessary tasks.
- Preserve code/data, reuse modules and shared presentation helpers; keep interfaces explicit, behavior deterministic, resources bounded and one refresh owner per view. Split by responsibility only when justified; avoid duplicate owners, speculation, unrelated refactors, new dependencies and premature abstraction.

## Safety and evidence
No public-road actuation or traffic-cabinet integration; controlled physical demos require explicit authorization and appropriate safety validation. Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback for missing/stale data. Protect credentials and personal/saved data; never commit secrets or runtime records.
Classify evidence as measured, executed simulation, estimate, external literature, proposed or synthetic. Never invent results, capabilities or endorsements.

## Delivery
1. Establish observable acceptance as needed; inspect, implement and review affected source/diff. Preserve tests; add only on explicit request or to specify a critical safety contract.
2. Owner validates virtual candidates on PC. No AI tests, builds, browser runs, CI monitoring or test-infrastructure work unless requested. Correct source defects; record deferred checks in STATE. Untested candidates remain unverified; CI is not acceptance.
3. STATE holds candidate/baseline, active status, next action, blockers and pending acceptance checks. Keep completed detail in PROJECT/Git; update other docs only for changed decisions or owners. No duplicate plans, audits, release bundles or handoffs.
4. Before each publication recheck HEAD; stop on unexpected movement. Commit coherently, push without force and verify remote HEAD. Reuse verified own revisions for subsequent work.
5. Report concise changes, SHA, blockers and unverified limitations at batch completion or stopping point; include PowerShell pull/run steps as needed. Never claim unexecuted checks passed. Correct owner-reported defects directly.

Version X_Y_Z: new candidate increments Z exactly once; fixes to unaccepted candidate retain version; X/Y require approval. Only explicit owner PASS establishes baseline.
