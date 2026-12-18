# Core agent rules
Maximize useful implementation per AI token; owner validates virtual candidates on their PC; never trade safety, privacy, security or maintainability for savings.

## Authority
Work only on mesh-core; no main changes, force-push or history rewrite. Legacy code/requirements are reference only. Owner approval required for major scope, architecture, dependencies and releases; routine implementation is delegated.
STATE.md = current task/release; PROJECT.md = scope/acceptance; ARCHITECTURE.md = technical contracts/module owners.

## Context and implementation
- Read this file and STATE once per task (reuse current context). For new work, read applicable PROJECT acceptance and ARCHITECTURE contracts; routine fixes need only affected sections.
- Check branch, HEAD and local changes once at start. Never discard changes or switch over dirty work.
- Locate source owner by path/symbol; inspect tests only when relevant; read relevant ranges and direct dependencies. Expand only for unresolved questions or safety risks. Reuse context; avoid repeated reads, inventories, audits and successful commands.
- Once contract, acceptance and validation are understood, implement the approved objective. No speculative work, duplicate owners, premature abstraction, unrelated refactors or unapproved dependencies.
- Preserve working code/data; reuse Core functionality. Cohesive modules, explicit interfaces/failures, deterministic behavior and bounded resources where relevant. Split by responsibility, not line count.
- Batch independent reads/checks; use concise search results, diffs and failure excerpts instead of full logs. Never truncate evidence needed for correctness.
- Use functional milestones; batch related edits; defer runtime validation to owner PC testing. Prefer targeted edits. Continue autonomously until milestone completion, genuine blocker, required owner decision, unexpected HEAD movement or execution limit; do not stop for routine approvals or progress reports.
- Use economical reasoning for routine work; deeper review for difficult/safety-critical work. Avoid routine subagents; bound and separate their tasks when necessary.

## Safety and evidence
No public-road actuation or traffic-cabinet integration; controlled physical demos require explicit authorization. Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback on missing/stale data. Protect credentials and personal/saved data; never commit secrets or runtime records.
Classify evidence as measured, executed simulation, estimate, external literature, proposed or synthetic. Never invent results, capabilities or endorsements.

## Delivery
1. Confirm observable acceptance if not approved; inspect and implement. Prioritize production functionality; preserve existing tests. Write new tests only on explicit request or when essential to specify a critical safety contract.
2. Owner-approved default: no test execution, builds, browser runs, CI monitoring or test-infrastructure work during implementation sessions. Inspect changed code/diff for correctness and safety; fix identifiable source defects. Record deferred checks in STATE. Owner runs the app on their PC and reports failures or PASS; AI corrects reported defects directly. AI runs tests only on explicit owner request. Untested candidates remain unverified; no physical actuation or safety acceptance before appropriate validation. Never claim unexecuted checks passed.
3. Update STATE for material progress; other docs only for changed authoritative decisions or module owners. No duplicate plans/audits/release bundles. Keep docs and tool output concise. At a genuine blocker or session limit, record the next actionable step and unverified checks in STATE; no separate handoff document.
4. Recheck remote HEAD; stop on unexpected movement. Commit coherent changes, push without force, verify remote HEAD.
5. Report SHA, implemented functionality, unverified limitations and concise Windows PowerShell pull/run instructions when runnable. Use owner feedback for targeted corrections.
Version X_Y_Z: new candidate increments Z exactly once; fixes to same unaccepted candidate retain version; X/Y require approval. Only explicit owner PASS establishes baseline; CI is not acceptance.
