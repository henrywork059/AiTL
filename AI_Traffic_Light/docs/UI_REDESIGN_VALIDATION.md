# M.E.S.H. UI00–UI06 — local implementation and validation

Executed 12–13 December 2026 (Asia/Shanghai). Local-only work on `feature/interactive-3d-simulation`. Runtime implementation SHA: `f8f51a25684c7a5e1ad1814702684bc035b73341`; UI06 adds documentation, source-comment reconciliation, an evidence utility and a final status review correction: stale frames are labelled Stale, context is labelled last-reported, and simulation faults remain visible while collapsed. The integration trial verifies stale/fault/disconnected snapshots. Final edge testing also preserves a keyboard-focused tooltip across pointer departures and internal child transitions. The final UI06 commit is reported in the handoff / `git log -1`. No push, merge, new candidate or baseline promotion.

## Subsequent release context (14 December 2026)

Paths under repository-root `outputs/ui-redesign/` in this record identify local owner evidence. The files are intentionally excluded from Git and their availability was not independently verified during the documentation review; they are not GitHub download links.

The local evidence below is retained at its original revision. UI00–UI06 were subsequently consolidated in PR #15 and included in owner-accepted stable 0_6_5. See [PATCH_0_6_5](PATCH_0_6_5.md) for exact CI and owner-reported Windows startup evidence. No additional manual interaction, hardware, resource/endurance or field qualification is established by this update.

## Recovery and package completion

Preflight found HEAD `25528b91098105ddf3fd292be0dcfab9f2b3a2a3` (Antigravity's UI00 specification commit), no tracked/staged code edits, and preserved untracked datasets, model/configuration files, outputs, caches, dependencies and builds. A successful `git fetch origin` confirmed remote development HEAD `0c40c30b454a15f8d6020d79436045843fbb45d0`, with exactly the expected unpushed UI00 commit and no divergence. Fetched main HEAD was `6397eabf2148526a176e925c90420e9054b3aae5`; its VERSION remained accepted `0_6_4`. No fast-forward was needed. Existing component/page/polling ownership was reused.

| Package | Result | Local commit |
| --- | --- | --- |
| UI00 | Recovered and verified approved specification, ownership and migration/rollback scope | `25528b9` |
| UI01 | Carbon & Orange, genuine local Lato 400/500/600/700, contrast and font validation | `bd7e1d4` |
| UI02 | Four-edge shell, group/page navigation, responsive workspace and truthful status | `69331dc` |
| UI03 | Shared headers/actions/inputs/status, sticky striped tables and sortable detection table | `49087b6` |
| UI04 | 19 awaited confirmations, native modal focus, notifications and contextual tooltips | `ae5d12c` |
| UI05 | All 16 navigable workspaces, narrow layouts, lazy routes and scene separation | `f8f51a2` |
| UI06 | Integrated local software validation, actual screenshot inspection and documentation reconciliation | This evidence-closure commit |

These are local software-completion results, not owner acceptance, physical qualification or closure of the numbered research/migration roadmap. Numbered delivery remains 29/39. VERSION, previous_version and passed_baseline are unchanged (`0_6_4`, `0_6_3`, `0_6_4`). All backend contracts, source lifecycles, coordinate systems, safety arbitration, research freeze/holdouts and legacy engine default remain unchanged. No backend source was modified.

## Executed checks

Commands below are relative to `AI_Traffic_Light` unless marked frontend. The existing `.venv/Scripts/python.exe` was used for Windows/backend execution. Node v24.19.0 and locked frontend dependencies were used; Python environment reports 3.13.14. Font conversion used temporary fonttools 4.69.1, without adding an application dependency.

| Actual command | Actual result |
| --- | --- |
| `git fetch origin`; branch/status/diff/log checks | PASS; expected UI00-only local lead; no tracked changes initially |
| `python scripts/check_structure.py` | PASS, including exact approved dark palette and unchanged release state |
| `python scripts/test_v0403_visual_design.py` | PASS; 10 contrast checks and negative palette-guard case |
| `python scripts/test_v0405_theme_selection.py` | PASS; selection semantics and accent/on-accent contrast |
| `python scripts/test_v0409_palette_layout.py` | PASS; 13 contrast checks and unchanged junction edge layout |
| `python scripts/test_v0413_quiet_navigation.py` | PASS; neutral navigation selection and readable text |
| `python scripts/test_v0422_responsive_layout.py` | PASS; headings, wrapping, short-screen scroll and region tint/outline |
| `python scripts/test_v0532_hallmark_shell.py` | PASS; labelled Simulation tools, navigation and status wiring |
| `python scripts/test_frontend_polling_structure.py` | PASS; shared serial ownership, drain/retirement and stale-error behavior |
| `python scripts/test_crosswalks_frontend_structure.py` | PASS; side selectors, schematic/API wiring |
| `python scripts/test_camera_settings_page_structure.py` | PASS; status strip, preview and setup |
| `python scripts/test_junction_network_frontend_structure.py` | PASS; lazy route wiring, source assignment, memoized views and drag layout |
| `& ./scripts/update_test_run.ps1 -SkipUpdate` with `Start-Process:WindowStyle=Hidden` default | PASS on retry; compile, structure, preflight, **163 discovered offline regressions**, dependency refresh, typecheck, production build, whitespace/clean-tree gate, safe service launch and live smoke |
| `& apps/pc-studio/backend/.venv/Scripts/python.exe scripts/test_backend_smoke.py` | PASS standalone and inside final runner; 20 JSON endpoint checks and two CSV checks, including request IDs/version |
| `& apps/pc-studio/backend/.venv/Scripts/python.exe scripts/seeded_network_batch.py --output ../outputs/ui-redesign/seeded-network --duration 120` | PASS; 12 paired synthetic queue-model cases, repeat equality |
| `& apps/pc-studio/backend/.venv/Scripts/python.exe scripts/verify_seeded_network_evidence.py ../outputs/ui-redesign/seeded-network` | PASS; 43 members, 36 primary rows, 732 timeline samples, 19,725 decision records; content consistency, not field efficacy |
| Frontend: `npm run typecheck` | PASS, repeated at package boundaries and final runner |
| Frontend: `npm run build` | PASS, including production static export and lazy route/scene chunks |
| Frontend: `npm run test:data-access` | PASS; 16 experiment operation/selection assertions, 15 camera-admission cases, polling/error/abort semantics; repeated after fresh `npm ci` |
| Frontend: `node node_modules/typescript/bin/tsc --project trials/tsconfig.json` | PASS |
| Frontend: `node node_modules/vite/bin/vite.js build --config trials/vite.config.ts` | PASS; trial static export includes local font assets |
| Frontend: `node trials/browserTrial.mjs` | PASS after fresh dependency installation; all existing workflow, coordinate, WebGL and native-fixture assertions, with same-session real browser screenshots |
| Frontend: `node --experimental-strip-types trials/roadGeometry.test.mjs` | PASS; road bounds, four mirrors and bounded pose |
| Frontend: `node --experimental-strip-types trials/vehicleMotion.test.mjs` | PASS; interpolation, lifecycle/source/reset/pause/stale boundaries |
| Frontend: `node --experimental-strip-types trials/pedestrianMotion.test.mjs` | PASS; observed motion/gait, repeated frames and lifecycle boundaries |
| Frontend: `npm audit --audit-level=high --json` | PASS; zero reported vulnerabilities; no automatic fixes |
| Frontend: `MESH_URL=http://127.0.0.1:5173 MESH_PHASE=controls node tests/redesignBrowser.mjs` (PowerShell environment assignments) | PASS; 1440/600/420 shell dimensions and navigation, actual fonts, numeric sort directions, keyboard row selection, native Space toggle |
| Same frontend command with `MESH_PHASE=overlays` | PASS; safe initial focus, focus containment/restoration, Escape cancellation, explicit approval, duplicate suppression, >10s focus pause, expiry/persistent warning, 1500ms tooltip delay and left/right bottom-edge collision placement |
| Same frontend command with `MESH_PHASE=accessibility` | PASS; actual custom-font platform metadata, actual system-font fallback when WOFF2 blocked, touch navigation, 200% text scaling, forced colours and reduced motion |
| Frontend: `node tests/workspaceScreenshots.mjs` against production preview `:4173`, then final runner app `:5173` | PASS; **48 actual live-backend viewport screenshots**, 16 pages × 1440×1000 / 600×900 / 420×900; zero page overflow, console errors, uncaught exceptions or observed network failures in final pass |
| Frontend: `node tests/shellEvidence.mjs` against runner-launched `:5173` | PASS; four expanded edges plus actual saved-camera confirmation at all three widths; each confirmation cancelled, no profile removed |
| Visible Edge app window via computer-use skill | Actual browser zoom indicator 110% inspected; restored to 100%. Dedicated local-only profile, no user browser tab changed |
| `git diff --check`; final branch/version/baseline checks | PASS; tracked tree clean after package commits; runtime/untracked files preserved |

PowerShell example for focused tests: `$env:MESH_URL='http://127.0.0.1:5173'; $env:MESH_PHASE='overlays'; node tests/redesignBrowser.mjs`. Environment assignment syntax in the table is explanatory, not a literal PowerShell invocation.

The successful dependency-refresh runner log is `outputs/ui-redesign/windows-runner-retry.log` (local-only: windows-runner-retry.log). Browser workflow log: `outputs/ui-redesign/ui06-browser-final/browserTrial.log` (local-only: ui06-browser-final/browserTrial.log). Focused logs: `outputs/ui-redesign/ui06-controls.log` (local-only: controls), `outputs/ui-redesign/ui06-overlays-critical.log` (local-only: overlays), `outputs/ui-redesign/ui06-accessibility.log` (local-only: accessibility), `outputs/ui-redesign/ui06-shell-evidence-retry.log` (local-only: shell/dialog evidence). Seeded `outputs/ui-redesign/seeded-network.log` (local-only: producer) and `outputs/ui-redesign/seeded-verifier.log` (local-only: verifier) logs and `outputs/ui-redesign/npm-audit.json` (local-only: dependency audit) are retained locally outside source commits.

The complete runner qualified UI05 runtime `f8f51a2`. UI06's subsequent status correction passed the full browser trial and TypeScript, and the focused tooltip/focus correction passed its targeted real-clock checks. A further full runner repetition was not performed after the owner requested only critical checks and handoff; the earlier full-suite result is not represented as an exact final-HEAD run.

## Screenshot evidence and inspection

Open the `outputs/ui-redesign/live-workspaces/index.html` (local-only: actual workspace gallery); its `outputs/ui-redesign/live-workspaces/results.json` (local-only: results.json) identifies every viewport, title, font, page-overflow result and network/exception observations. All 16 desktop, 600px and 420px captures were visually inspected using labelled contact sheets, with full-size inspection of problem cases and corrections. Original PNGs are retained intact. No design mockup or generated image is represented as a running application screenshot.

Covered pages: Dashboard, System Logs, Camera Settings, Camera Diagnostics, Crosswalks, Network, Traffic Light Settings, Live Signal Adjustments, Signal Control, AI Models, Camera AI Preview, Dataset Capture, Dataset Review, Model Training, Simulation Experiments and Traffic Analytics. Legacy source/editor IDs and rendering cases remain; these hidden compatibility cases are not additional navigable pages in APP_SECTIONS. Narrow overflowing tables remain internally scrollable and keyboard reachable.

`outputs/ui-redesign/shell-states/` (local-only: Expanded shell states and real cancelled confirmations) supplement the 48-page gallery. The Windows browser trial has additional actual component screenshots with explicitly synthetic API fixtures: saved-camera failure/recovery, review/deletion/annotation pointer round trips, network transfer/save, crosswalk side geometry save/reload, capture identity, training workflow, experiment provenance/chart parity/selection, independent native ownership/commands/four transforms and renderer fallback. These synthetic fixture results do not imply physical ESP, detector or actual SUMO qualification.

## Corrections and retained limitations

Resolved actual failures: outdated light/slate/mint source expectations were aligned with the approved dark palette while retaining contrast/negative checks; Dataset Review 420px toolbar overflow was fixed without changing image coordinates; narrow logs now stack, phase tables scroll, experiment labels/header reflow; a missing favicon was added; browser fixture reload readiness was scoped to workspace content so retained toast text cannot prematurely satisfy it. First Windows runner failed at `npm ci` with EPERM on a Rolldown binary held by task-owned Vite processes. Stopping those processes released the lock; the entire runner passed on retry. Failed logs remain beside successful logs. The initial shell-dialog evidence attempt correctly found no removable camera while simulation profiles were hidden; the successful attempt explicitly enabled Simulation tools and cancelled the real dialog.

No unresolved blocking software regression was observed in executed checks. Remaining limitations:

- Physical cameras were absent; live screenshots truthfully show no current feed/unavailable hardware. Real ESP transport/touch-device/physical bench acceptance was not performed.
- No live detector model loading/training, reserved-holdout analysis, actual SUMO resource trial or production engine migration was initiated. Saved data/model/capture state was preserved. Existing synthetic/offline/browser qualification is separate from these gates.
- Shared scene chunk remains 590.33 kB minified and triggers Vite's advisory >500 kB warning. It is deferred, not removed.
- Native browser zoom was inspected at 110% and reset; 200% text scaling was separately tested. This is not an exhaustive browser/OS accessibility audit.
- Status telemetry absent from existing shell-owned data remains Unavailable. Recent errors are a bounded recent-log count, not total historical errors.
- This is local qualification. Remote CI was not triggered, nothing was pushed, no owner PASS or release promotion is claimed.

## Measured build comparison

Same local toolchain/dependencies, production build output:

| Artifact | UI04 before route splitting | UI06 final |
| --- | --- | --- |
| Entry JavaScript, minified | 1,129.20 kB | 253.94 kB |
| Entry JavaScript, gzip | 294.90 kB | 78.74 kB |
| Shared scene chunk | Included in entry | 590.33 kB / 149.96 kB gzip, deferred |

These are measured emitted-file sizes, not measured loading latency, memory, FPS or traffic-control performance. No runtime speedup is asserted.

## Local inspection and rollback

The successful Windows runner left frontend `http://localhost:5173/` and backend `http://127.0.0.1:8000` running with hidden service shells. A dedicated visible Edge app window was opened for inspection. Simulation tools remain hidden by default; enabling the UI utility does not start a simulation or change its engine default. Package commits contain source/docs/fonts/tests only. Rollback requires dependency-aware reverse package reverts, preserving runtime data and the unchanged accepted VERSION. Do not use reset/clean or restore user datasets/configuration from source history.
