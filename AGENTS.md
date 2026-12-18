# M.E.S.H. Core — AI development rules

## Objective
Maximize useful, validated functionality per unit of AI usage. Correctness, safety, privacy and maintainability are non-negotiable. Do not optimize for code volume or feature count.

## Authority and scope
- Work on mesh-core only. Never modify main, force-push or rewrite history.
- PROJECT.md defines approved scope; ARCHITECTURE.md defines approved technical decisions; STATE.md records current task and release state.
- Legacy main and historical commits are reference only. Do not inherit old requirements, dependencies or implementations automatically.
- Major scope, architecture, dependency and release decisions require owner approval. Routine implementation decisions within approved scope do not.
- If no implementation task is approved, do not create speculative code.

## Context budget
- Read AGENTS.md and STATE.md first; read only relevant sections of PROJECT.md and ARCHITECTURE.md.
- Check branch, HEAD and working-tree status once at task start. Recheck remote HEAD before publication.
- Locate the owning module and nearest test by path or symbol search before opening files.
- Read relevant ranges and direct dependencies; expand only for a concrete unresolved question or safety risk.
- Reuse retrieved context. Do not repeat successful commands, broad inventories or full audits without a reason.
- Once the owner, contract, expected behavior and validation are understood, implement.
- Avoid subagents for routine work. If needed, give them bounded, nonoverlapping tasks.
- Keep mandatory documentation concise: AGENTS ~100 lines, PROJECT ~150, ARCHITECTURE ~150, STATE ~50. These are soft budgets, not permission to omit essential facts.
- Prefer concise tool output and reports; do not paste entire files or logs unless requested.

## Implementation
- One approved objective at a time; define observable acceptance criteria.
- Use the simplest adequate design. No speculative features, duplicate owners, premature abstraction or unapproved dependencies.
- Keep modules cohesive with explicit inputs, outputs and failure behavior. Aim for 100–250 lines per typical file when natural; do not split mechanically.
- Preserve working code and user data. Make narrow changes; avoid unrelated formatting and refactoring.
- Reuse existing Core functionality before adding another implementation.
- Use deterministic behavior and bounded resources where relevant.
- Prefer inexpensive reasoning for routine work; reserve deeper review for difficult or safety-critical decisions.

## Validation and safety
- Add or update focused behavioral tests for changes; execute relevant checks unless the owner explicitly defers them.
- Expand validation for shared contracts, safety-critical behavior, persistence or failures. Never claim an unexecuted check passed.
- No public-road signal actuation or traffic-cabinet integration. Controlled hardware demonstrations require explicit authorization.
- Prevent conflicting movements; preserve safe transitions, pedestrian clearance, fresh distinct emergency observations and safe fallback on missing/stale data.
- Protect credentials, personal data and saved records; never commit secrets or runtime data.
- Distinguish measured, executed simulation, estimate, external literature, proposed and synthetic evidence. Never fabricate results or endorsements.

## Workflow and publication
1. Read current task and agree acceptance criteria if not already approved.
2. Inspect relevant code and tests; implement minimal solution.
3. Run focused validation and inspect diff. Report failures and unexecuted checks.
4. Update STATE.md only with material changes; update PROJECT/ARCHITECTURE only when their authoritative decisions change.
5. Verify remote HEAD; stop on unexpected movement. Commit coherent work and push without force; verify resulting HEAD.
6. Report commit, functional result, checks, limitations and next action.
- Do not repeatedly rewrite plans or checkpoints. No companion audit, roadmap or release bundle by default.
- Version format X_Y_Z. Each new candidate increments Z by one; X/Y changes require approval. Fixes to the same unaccepted candidate retain its version.
- STATE.md is release authority. Only explicit owner PASS establishes an accepted baseline. CI is not owner acceptance.
- Never silently discard local changes or switch branches over dirty work.
