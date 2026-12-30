# Core agent rules
Maximize useful implementation per AI token. Competition presentation first; preserve safety, privacy and working functionality.

## Authority and context
- Work only on `mesh-core`; no `main` changes, force-push or history rewrite. Legacy code is reference only. Owner approves major scope, architecture, dependencies and releases; routine work is delegated. Accept concise ID-based prompts (T25).
- At session start check branch, HEAD and local changes; never discard changes or switch over dirty work. Read `AGENTS.md` and `STATE.md` once per session; reuse while unchanged, refresh only changed deltas when HEAD moves, and stop on unexpected movement (T22, T26, T33). `PROJECT.md` owns scope/acceptance; `ARCHITECTURE.md` owns contracts/module paths. Retrieve by requirement ID only (T34).
- Locate owners via `ARCHITECTURE.md` and local reference searches (T35). Inspect relevant source ranges and direct dependencies only; for glTF assets inspect node/accessor metadata rather than raw vertex dumps (T16, T26, T37). Never assume persistence across sessions or reconstruct unseen source. Batch independent reads. Emit bounded excerpts, changed ranges, errors, counts and SHAs only (T29, T36).
- Apply localized patches and batch approved app/doc changes in a single pass (T14, T15, T30, T38, T39). Antigravity owns implementation and publication during the session; stop on unexpected HEAD movement, blocker, owner decision or execution limit (T19). Use economical reasoning for routine work; deepen for concurrency, math, AI integration and safety-critical changes (T32). Avoid routine subagents.
- Preserve code/data, module boundaries and shared presentation helpers (T28); keep interfaces explicit, behavior deterministic, resources bounded and one refresh owner per view. Avoid duplicate owners, speculative work, unrelated refactors, new dependencies and premature abstraction.

## Safety and evidence
No public-road actuation or traffic-cabinet integration; controlled physical demos require explicit authorization and appropriate safety validation. Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback for missing/stale data. Protect credentials and personal/saved data; never commit secrets or runtime records.
Classify evidence as measured, executed simulation, estimate, external literature, proposed or synthetic. Distinguish implemented, inspected, pending and owner-validated work; source inspection alone does not establish completeness (T17). Never invent results, capabilities or endorsements.

## Delivery
1. Inspect affected source, implement and review diff. Preserve tests; add only on explicit request or to specify a critical safety contract.
2. Owner validates virtual candidates on PC. No AI tests, builds, browser runs, CI monitoring or test-infrastructure work unless requested. Correct source defects; record deferred checks in `STATE.md`. Untested candidates remain unverified; CI is not acceptance.
3. Conditional doc updates (T27): `STATE.md` for compact status/next action/blockers/pending IDs (T18, T33); `PROJECT.md` for changed requirements/acceptance; `ARCHITECTURE.md` for changed contracts/owners. No duplicate plans, audits, release bundles or handoffs.
4. Before publication recheck remote HEAD; stop on unexpected movement. Commit coherently, push without force and verify remote HEAD.
5. Emit delta-only completion reports: changed requirement IDs, commit SHA, blockers, pending owner validation and necessary PowerShell launch commands (T20, T31, T40). Never claim unexecuted checks passed.

Version `X_Y_Z`: new candidate increments `Z` once; fixes to unaccepted candidate retain version; `X`/`Y` require approval. Only explicit owner PASS establishes baseline.
