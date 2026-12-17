# 0_7_0 — Map-centred frontend candidate

Candidate `0_7_0`; previous version `0_6_13`; passed baseline `0_6_5`; owner PASS pending.

- [ ] Review mandatory CI for the exact candidate commit.
- [ ] Run the full Windows runner and live smoke checks.
- [ ] Complete the FE00–FE11 owner acceptance checks below, including source freshness, configuration persistence, safety and Presentation View.
- [ ] Record owner PASS before any promotion. Controlled hardware checks require separate authorization.

---

## Previous 0_6_13 acceptance record

# 0_6_13 — Six-model fleet consolidation

Candidate `0_6_13`; previous version `0_6_12`; passed baseline `0_6_5`; owner PASS pending.

- [x] Native fixture type mismatch identified in exact 0_6_12 renderer log and corrected to contractual bus label.
- [x] Six retained asset records unchanged; retired IDs removed from active export; compatibility regression updated.
- [ ] Exact candidate full CI, renderer browser trial, Windows visual acceptance and owner PASS.
- [ ] Review all retained meshes including underside and topology; no new geometry qualification claimed.
- [ ] No promotion or physical output.

---

## Historical 0_6_12 acceptance record

# 0_6_12 — Hong Kong double-decker R1 integration

Candidate `0_6_12`; previous version `0_6_11`; passed baseline `0_6_5`; owner PASS pending.

- [x] Exact original R1 JSON source verified; 1,494 triangles; deterministic export; other seven assets byte-identical.
- [x] Shared visual selector updated; explicit and generic bus mappings checked offline.
- [x] Frontend and native renderer regression fixtures updated.
- [ ] Exact CI, Windows and live Three.js visual acceptance.
- [ ] Owner PASS; no migration, baseline promotion or physical output.

---

## Historical 0_6_11 acceptance record

# 0_6_11 — Bounded SUMO shadow startup catch-up

Candidate `0_6_11`; previous version `0_6_10`; passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Owner API output confirms startup backlog retirement.
- [x] Separate bounded startup queue, FIFO catch-up and explicit timeout; steady-state limit unchanged.
- [x] Focused regression cases added for catch-up, startup timeout and running overload.
- [ ] Exact CI and Windows native rendering acceptance.
- [ ] Owner PASS; no promotion, migration or physical output.

---

## Historical 0_6_10 acceptance record

# 0_6_10 — TL-01-R1 traffic light integration

Candidate `0_6_10`; previous version `0_6_9`; passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Recovered exact approved traffic signal source and design archive from historical commit.
- [x] Ordinary road renderer uses TL-01-R1 and existing observed signals; vehicle library preserved.
- [x] Added actual Three.js geometry/aspect/disposal regressions to existing frontend test.
- [ ] Exact candidate CI/browser and owner Windows visual acceptance.
- [ ] Native signal placement and SUMO runtime diagnostics remain separate.
- [ ] Owner PASS; no physical output or promotion.

---

## Historical 0_6_9 acceptance record

# 0_6_9 — Detailed camera controls and SUMO startup guidance

Candidate `0_6_9`; previous version `0_6_8`; passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Owner screenshot confirms detailed Three.js camera and disabled native shadow.
- [x] Manual legacy switch removed; coordinate/editor and WebGL recovery retained. Actionable startup flags shown.
- [x] Browser regression updated for native 3D on source changes and disabled status.
- [ ] Exact candidate CI and manual Windows acceptance.
- [ ] Owner PASS; no promotion, migration or physical output.

---

## Historical 0_6_8 acceptance record

# 0_6_8 — Default detailed simulation camera candidate

Candidate `0_6_8`; previous version `0_6_7`; passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Owner screenshot identifies legacy CSS camera default; source confirms false initial Three.js preference.
- [x] Ordinary camera and native shadow default to detailed Three.js; explicit legacy/editor/overlay/WebGL fallback preserved.
- [x] Existing browser regression updated for automatic 3D and explicit 2D diagnostics.
- [ ] Exact candidate TypeScript build, standard CI and browser regression pass.
- [ ] Owner Windows runner and manual camera/renderer acceptance in [PATCH_0_6_8](PATCH_0_6_8.md) pass.
- [ ] Explicit owner PASS; no baseline promotion or physical actuation.

---

## Historical 0_6_7 acceptance record

# 0_6_7 — Default native simulation preview candidate

Candidate `0_6_7`; previous version `0_6_6`; passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Owner requested the default simulation change.
- [x] Isolated native workspace and initial native 3D defaults wired; no authority migration.
- [x] Prior exact CI failure traced to CRLF; actual mesh generation and LF/CRLF/modified-content checks executed in JS harness.
- [ ] Exact candidate standard CI, frontend build and native 3D/ownership browser trial pass.
- [ ] Owner Windows runner, fallback, camera isolation, and manual tests in [PATCH_0_6_7](PATCH_0_6_7.md) pass.
- [ ] Explicit owner PASS; no baseline promotion implied. Existing migration, research and hardware gates remain separate.

---

## Historical 0_6_6 acceptance record

# 0_6_6 — Vehicle model integration candidate

Candidate `0_6_6`; previous version and passed baseline `0_6_5`; owner PASS pending. Main only.

- [x] Explicit owner candidate authorization.
- [x] All eight exact reference mesh exports reproduced; triangle counts, Float32 bounds and deterministic selector checked.
- [x] Shared factory wiring and renderer-owned geometry cache implemented; regression source and Windows trial updated.
- [ ] Exact candidate standard CI, frontend build and real Three.js lifecycle regression pass.
- [ ] Exact candidate Windows browser trial, full fleet and native fixture screenshots reviewed.
- [ ] Owner normal Windows runner and manual tests in [PATCH_0_6_6](PATCH_0_6_6.md) pass.
- [ ] Reference-PC frame time/memory/draw calls and outstanding visual/topology/steering limitations reviewed.
- [ ] Explicit owner PASS; no baseline promotion implied.
- [ ] Existing OT, research freeze, native migration and hardware/physical qualification gates remain separate.

---

## Historical acceptance records

# 0_6_5 — Owner-accepted stable release

Stable release `0_6_5`; previous version `0_6_4`; passed baseline `0_6_5`.

On 13 December 2026 the owner explicitly authorized stable promotion of `0_6_5`. The accepted main candidate HEAD `84e66909817a86fae37f18afb963d49891edf291` passed [post-merge CI 49099683536](https://github.com/henrywork059/AiTL/actions/runs/49099683536); [PR #15](https://github.com/henrywork059/AiTL/pull/15) passed [PR CI 49099326776](https://github.com/henrywork059/AiTL/actions/runs/49099326776), and PR #16 integrated the approved working-logic documentation. The post-merge run passed backend/frontend, seeded-network producer and independent verifier, aggregate checks and CI01/CI03 advisory checks.

This is a release-metadata promotion only. Owner acceptance is explicit authorization, not an independently observed owner Windows/ESP test. Prior Windows software/browser trials remain evidence at their recorded implementation revisions. OT00–OT09 accuracy, reference-PC performance, stress/endurance, native migration, physical qualification, research freeze and all safety gates remain open or unchanged as applicable. Legacy simulator/tracker defaults and opt-in experimental tracking are preserved; no physical-output authority, field-performance claim, or public-road actuation is granted. Exact promotion-commit CI is separate and must be checked.

**Current branch policy:** `main` only for authorized tasks; see [AGENTS.md](../AGENTS.md). Historical feature-branch commands and approvals are dated records, not current checkout instructions.

- [x] Explicit owner stable-promotion authorization.
- [x] PR #15 and #16 consolidated; exact main candidate CI passed.
- [x] Stable version and frontend label synchronized in one metadata commit.
- [x] Exact stable-promotion CI [49102695003](https://github.com/henrywork059/AiTL/actions/runs/49102695003) verified at `27e10a838d592672e0a31c16f65db295fcf42cf6`.
- [x] Owner-reported standard Windows software validation (22/22 live smoke checks after startup recovery; see PATCH_0_6_5).
- [ ] Independent manual Windows UI, ESP and physical qualification evidence recorded.
- [ ] Full OT00–OT09 representative accuracy, reference-PC performance, stress/endurance and authorized hardware qualification.

See [PATCH_0_6_5](PATCH_0_6_5.md) and [ROADMAP](ROADMAP.md). Calibration must be revalidated after camera movement or backend restart. Physical queue length remains unavailable; association/conflict outputs are experimental advisories.

---

## Historical accepted baseline and earlier evidence

# 0_6_4 — Owner-accepted stable release

Stable release `0_6_4`; previous version `0_6_3`; passed baseline `0_6_4`.

The owner explicitly accepted candidate 0_6_4 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `6046a8e7d15b9a17cf78f98181e1cc42fd9efd49` passed [candidate closure CI 46170543624](https://github.com/henrywork059/AiTL/actions/runs/46170543624) and [PR CI 46171206625](https://github.com/henrywork059/AiTL/actions/runs/46171206625). [PR #12](https://github.com/henrywork059/AiTL/pull/12) merged as `a590b4c94a1b0fdea932abef1f97a662da8565a6`; Git tree SHA `449358d9c6e1564fd8d82b27ca6a5de21b9ee2f9` is identical to the accepted candidate tree.

This promotion changes release metadata only. The bounded Update 28D camera-workspace ownership, functional compatibility and rollback scope is software-qualified and owner-accepted. Full Update 28/S04 migration remains open; no engine replacement, production detector equivalence, target Windows resource acceptance, physical qualification or field-performance claim is implied. Legacy default, saved data, negative evidence, six reserved holdouts, research freeze, mandatory migration and all physical-output/safety restrictions remain unchanged. Numbered roadmap remains 29/39 delivered. Exact stable-promotion CI is separate and must be verified on its own SHA.

- [x] Explicit owner PASS and stable promotion authorization.
- [x] Exact implementation CI and independent selected artifact review.
- [x] Exact closure and PR CI passed.
- [x] PR #12 merged; accepted and merged Git trees identical.
- [x] Stable release metadata and frontend label synchronized atomically.
- [ ] Exact stable-promotion CI independently checked.
- [ ] Full migration, resource, production detector and physical qualification (not waived).

See [PATCH_0_6_4](PATCH_0_6_4.md).

---

# Historical 0_6_4 candidate qualification — before stable promotion

Candidate `0_6_4`; previous version and passed baseline `0_6_3`; owner PASS pending. Feature branch only. Exact implementation HEAD `ffba4c56aa70ad0b747fcb1335206dc7cb9eed03`: [standard CI 46169431177](https://github.com/henrywork059/AiTL/actions/runs/46169431177), [native SUMO CI 46169431179](https://github.com/henrywork059/AiTL/actions/runs/46169431179), and [Windows browser CI 46169431214](https://github.com/henrywork059/AiTL/actions/runs/46169431214) all passed.

- [x] Stable starting point 0_6_3 and promotion CI 46167672832 verified.
- [x] Four-view ownership and rollback regression implemented.
- [x] All three exact implementation CI workflows passed.
- [x] Native and browser artifact integrity and selected evidence independently inspected.
- [ ] Exact release metadata closure CI.
- [ ] Owner Windows test and explicit PASS.
- [ ] Full S04 migration, production parity, resource, detector and physical qualification (not waived).

See [PATCH_0_6_4](PATCH_0_6_4.md) for complete evidence, limitations and owner test.

The bounded Update 28D functional software scope is qualified at the implementation SHA; full Update 28/S04 migration remains open (29/39 numbered roadmap updates delivered). Candidate metadata closure CI and owner Windows acceptance remain pending. Legacy default, saved data, negative evidence, six reserved holdouts, detector research freeze, mandatory migration gates and physical-output restrictions unchanged. No production equivalence or physical safety qualification. No other objective started.

---

# 0_6_3 — Owner-accepted stable release

Stable release `0_6_3`; previous version `0_6_2`; passed baseline `0_6_3`.

The owner explicitly accepted candidate 0_6_3 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `d0d97bdf30fc9996c42645e29453c57750133883` passed [candidate closure CI 46165926206](https://github.com/henrywork059/AiTL/actions/runs/46165926206) and [PR CI 46167287401](https://github.com/henrywork059/AiTL/actions/runs/46167287401). [PR #11](https://github.com/henrywork059/AiTL/pull/11) merged as `eb211621c90bbc7813de797feaa22646463a5a52`; Git tree SHA `541afec09bfa25bf04c853efcab2f0e0f4ac44ea` is identical to the accepted candidate tree.

- [x] Explicit owner PASS and stable promotion authorization.
- [x] Implementation standard/browser CI and independent screenshot review passed.
- [x] Exact closure and PR CI passed.
- [x] PR #11 merged; candidate and merged trees identical.
- [x] Stable release metadata and frontend label synchronized atomically.
- [ ] Exact stable-promotion CI independently checked.
- [ ] Separate physical qualification and mandatory S04 gates (not waived).

See [PATCH_0_6_3](PATCH_0_6_3.md).

---

# Historical 0_6_3 candidate checklist — before stable promotion

Previous version and passed baseline `0_6_2`; owner PASS pending.

- [x] Stable starting point CI 46164521527 passed.
- [x] Paired comparison charts and focused synthetic browser assertions implemented.
- [x] Exact standard/browser implementation CI 46165419834 / 46165419827 passed; artifact 15271611438 SHA-256/CRC and actual desktop experiment screenshot independently checked.
- [ ] Exact documentation-closure CI.
- [ ] Owner Windows verification and explicit PASS.

See [PATCH_0_6_3](PATCH_0_6_3.md). Migration, hardware and safety gates unchanged.

---

# 0_6_2 — Owner-accepted stable release

Stable release `0_6_2`; previous version `0_6_1`; passed baseline `0_6_2`.

The owner explicitly accepted candidate 0_6_2 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `fc4547793b431df28d2f8a97d601c88e1ef505f6` passed [candidate closure CI 46161684763](https://github.com/henrywork059/AiTL/actions/runs/46161684763) and [PR CI 46163040714](https://github.com/henrywork059/AiTL/actions/runs/46163040714). [PR #10](https://github.com/henrywork059/AiTL/pull/10) merged as `ea80d3fea0e8c5735bbdf3dc87a71d4e9f552743`; Git tree SHA `93348f0d3dc9b2cc1df8df1df02e51f93950fc83` is identical to the accepted candidate tree.

- [x] Explicit owner PASS and stable promotion authorization.
- [x] Implementation standard/browser CI and independent screenshot review passed.
- [x] Exact closure and PR CI passed.
- [x] PR #10 merged; candidate and merged trees identical.
- [x] Stable release metadata and frontend label synchronized atomically.
- [ ] Exact stable-promotion CI independently checked.
- [ ] Separate physical qualification and mandatory S04 gates (not waived).

See [PATCH_0_6_2](PATCH_0_6_2.md).

---

# Historical 0_6_2 candidate checklist — before stable promotion

Previous version and passed baseline `0_6_1`; owner PASS pending.

- [x] Stable starting point CI 46159936511 passed.
- [x] Selected-run provenance UI and focused browser fixture implemented.
- [x] Exact standard/browser implementation CI 46161279248 / 46161279313 passed; artifact 15269726379 SHA-256/CRC and desktop experiment screenshot independently checked.
- [ ] Exact documentation-closure CI.
- [ ] Owner Windows verification and explicit PASS.

See [PATCH_0_6_2](PATCH_0_6_2.md). Migration, hardware and safety gates unchanged.

---

# 0_6_1 — Owner-accepted stable release

Stable release `0_6_1`; previous version `0_6_0`; passed baseline `0_6_1`.

On 28 November 2026 the owner explicitly accepted candidate 0_6_1 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `fd01cedf733b1f6920d4548405b2490aea16bb8c` passed [candidate CI 46157886256](https://github.com/henrywork059/AiTL/actions/runs/46157886256) and [PR CI 46159292927](https://github.com/henrywork059/AiTL/actions/runs/46159292927). [PR #9](https://github.com/henrywork059/AiTL/pull/9) merged as `dd3aa64f707b4bbcb3de38b5a05706aa24decbbd`; Git tree SHA `63306f9f0a56b531be89652b008e23086be5f99b` is identical to the accepted candidate tree.

- [x] Explicit owner PASS and stable promotion authorization.
- [x] Exact candidate and PR CI passed.
- [x] PR #9 merged; candidate and merged trees identical.
- [x] Stable release metadata and frontend label synchronized atomically.
- [ ] Exact stable-promotion CI independently checked.
- [ ] Separate physical Windows/two-ESP acceptance and mandatory S04 migration gates (not waived).

See [PATCH_0_6_1](PATCH_0_6_1.md).

---

# Historical 0_6_1 candidate qualification — before stable promotion

Candidate `0_6_1`; previous version `0_6_0`; passed baseline `0_6_0`. Owner PASS pending. Feature branch only; main remains accepted stable 0_6_0. Update 30 software scope is closed at the qualified implementation HEAD `9f605a7a1e775d5649a0954ea05216f40a7f4b83`; physical Windows/two-ESP acceptance remains separate. This candidate retains concurrent post-baseline development and negative evidence already on that branch; it does not qualify other roadmap objectives by association.

- [x] Exact standard and Windows browser implementation CI passed.
- [x] Independent latest ZIP SHA-256/CRC and screenshots checked.
- [x] Dashboard/device software scope qualified; synthetic evidence clearly identified.
- [x] Release surfaces synchronized atomically.
- [ ] Exact release metadata commit CI.
- [ ] Owner Windows/two-ESP physical acceptance and explicit PASS.
- [ ] Separate mandatory S04 and research gates (unchanged).

See [PATCH_0_6_1](PATCH_0_6_1.md).


## Update 32 independent software scope — 0_6_1

- [x] Exact implementation CI 46156955212 / 46156955313 passed.
- [x] Artifact 15268146900 SHA-256/CRC and actual desktop/narrow screenshots independently verified.
- [x] Independent isolated workspace controls, applied settings, four views, playback, region toolbar, signal observations and failure/recovery qualified.
- [ ] Full replacement-dependent Update 32 acceptance and S04 migration (unchanged).
- [ ] Explicit owner PASS and separate physical acceptance.

See [PATCH_0_6_1](PATCH_0_6_1.md) for evidence and limitations. Documentation-only closure commit CI remains separate.

---

# 0_6_0 — Owner-accepted stable release

Stable `0_6_0`; previous `0_5_78`; accepted baseline `0_6_0`.

- [x] Explicit owner PASS and stable promotion authorization.
- [x] Exact 0_5_78 release CI 46042804089 and PR CI 46042810610 passed.
- [x] PR #8 merged; candidate and merged application trees identical.
- [x] Release metadata and frontend version synchronized atomically.
- [ ] Exact stable-promotion CI independently checked.
- [ ] Outstanding S04 migration and physical calibration gates (not waived by stable release).

See [PATCH_0_6_0](PATCH_0_6_0.md).

---

# V0578 — Qualified simulator editor-edge coordinate compatibility (Update 28B)

Candidate `0_5_78`; previous `0_5_77`; passed baseline `0_5_0`.

- [x] Exact 0_5_77 release CI 46040786995 passed.
- [x] Exact implementation standard/native CI 46041638586 / 46041638617 passed.
- [x] Fresh archive SHA-256 matched; 44 decoded views, 556 truth assignments, 154 truth and 154 palette outlines, 11 fixture digests independently verified.
- [x] Synthetic semantic edge transform and saved-region compatibility qualified; limitations explicit.
- [ ] Exact 0_5_78 release and PR CI, merge qualification.
- [ ] Owner Windows PASS, physical calibration, production wait parity and other S04 migration gates.

See [PATCH_0_5_78](PATCH_0_5_78.md).

---

# V0577 — Independently qualified simulator waiting-time measurement (Update 28A)

Candidate `0_5_77`; previous `0_5_76`; passed baseline `0_5_0`.

- [x] Exact application standard and native CI passed (46039170194 / 46039170178).
- [x] Fresh archive SHA-256 matched and all 20,000 samples, 99,642 observations, 222 episodes independently replayed.
- [x] Common metric, repeatability and explicit negative parity verdict recorded.
- [ ] Exact release-bundle CI on the metadata commit.
- [ ] Owner Windows PASS; production historical wait equivalence and other S04 gates remain open.

See [PATCH_0_5_77](PATCH_0_5_77.md).

---

# V0576 — Capture freshness, managed dataset integrity and independent S04 evidence candidate

Candidate `0_5_76`; previous `0_5_75`; accepted baseline `0_5_0`. Reconciled authorized HEAD 00f4d542c20899816758114b012e83650a8e9263 retained, including 8 MiB bounded upload regression and historical main integration. Concurrent P3/P4/P5 independent candidate; Updates 30/33/37/38 remain partial, S04 / Update 28 gated. Delivered milestones remain 30/39 (76.9%), not acceptance.

- [x] Authorized reconciled HEAD and push/PR CI 46028075101 / 46028088239 verified.
- [x] Application CI 46030780891 passed offline, bounded upload, managed launch and evidence regressions, build and audit.
- [x] Browser CI 46030781055 passed; artifact 15213763479 SHA checked and capture/training screenshots inspected.
- [x] Fresh native CI 46030002341 passed; actual archive 15213988017 verified including 44 content digests and renderer screenshot.
- [x] Independent S04 verifier passed both retained archives and CI audit step 46030592878, three tamper checks.
- [x] Integrated native full CI 46030592878 passed.
- [ ] Exact 0_5_76 release commit CI after version synchronization.
- [ ] Owner Windows/ESP controlled integration and PASS.
- [ ] Trusted trained holdout, calibrated production coordinates, accepted common wait estimand, resource budget and migration/rollback gate approval.

See [PATCH_0_5_76](PATCH_0_5_76.md).

---

# V0575 — Independent source-qualified capture, training-safety and evidence-verification candidate

Candidate 0_5_75; previous 0_5_74; accepted baseline 0_5_0. Independent concurrent P3/P4/P5 progress, partial Updates 30/33/37/38. Updates 31 and 36 remain delivered candidates from 0_5_74. 30/39 delivered candidate milestones (76.9%), not owner acceptance. Update 28 / S04 remains gated.

- [x] Initial 0_5_74 exact release CI 46019581638 passed, including verifier and tampering regression.
- [x] P3/P4/P5 application CI 46022866121 passed and newer 46025214608 completed offline regression checks, including source-switch race.
- [x] Browser CI 46025031969 passed all real-clock capture, training, crosswalk, network, review and renderer fixtures; evidence ZIP checksum verified and screenshots inspected.
- [x] Independent archive 15209410327 reconciled all member digests, local/primary rows, timeline samples, decisions and busy repeats.
- [x] Exact pre-reconciliation 0_5_75 release commit CI 46025843286 passed.
- [ ] Main reconciliation CI, including preserved upload-stream boundary regression.
- [ ] Authorized Windows/ESP bench and owner manual editor/source-mode/physical integration PASS.
- [ ] Qualified trusted holdout, production calibration/common waiting metric, owner resource budget and migration/rollback approval for S04.

See [PATCH_0_5_75](PATCH_0_5_75.md).

---

# V0574 — Independent network, region, AI review and reproducible experiment candidate

Candidate `0_5_74`; previous `0_5_73`; accepted baseline `0_5_0`. Updates 31 / U02 and 36 / E02 delivered as software candidate milestones. Updates 30, 33, 37 and 38 partial; Update 28 / S04 remains gated. Owner PASS pending.

- [x] Application standard CI 46018941752; full offline suite, build and audit.
- [x] Browser CI 46016827486; real-clock junction, region and review pointer/identity workflows, inspected screenshots.
- [x] Latest paired evidence archive independently checked; adverse cases retained; read-only verifier tested locally against two archives and tampered inputs.
- [ ] Exact release standard CI, including new verifier integration and tamper smoke regression.
- [ ] Owner Windows/live authorized bench and manual acceptance; remaining 30/33/37/38 evidence.
- [ ] S04 migration qualification; legacy default and all safety restrictions retained.

See [PATCH_0_5_74](PATCH_0_5_74.md).

---

# V0573 — Independent P4 hardware-first workspace candidate

Candidate `0_5_73`; previous `0_5_72`; accepted baseline `0_5_0`. Update 29 / U01 delivered as candidate; Updates 30–31 / U02 and 33 / U02 partial. Owner PASS pending.

- [x] Application revision standard CI, 126 offline regression scripts, frontend tests, typecheck, build, blocking audit.
- [x] Browser CI; navigation, camera state transitions, keyboard link/save/reload, model activation/failure/recovery.
- [x] Verified artifact checksum and inspected corrected camera/network screenshots.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP and manual editor/visual PASS; partial Updates 30, 31 and 33 acceptance.
- [ ] S04 migration gates, legacy default and physical restrictions unchanged.

See [Patch 0_5_73](PATCH_0_5_73.md).

---

# V0572 — Isolated SUMO two-junction corridor and spillback

Candidate `0_5_72`; previous `0_5_71`; accepted baseline `0_5_0`; Update 27 / S04. Owner PASS pending.

- [x] Standard CI, compile, structure, offline regressions, frontend tests/build and blocking audit passed on 27a.
- [x] Pinned native dependencies, previous trials and corridor permissions/capacity regressions passed.
- [x] Actual two-junction identity, reproducible travel times, blocked admission/spillback, independent permissions and pedestrian WALK/CLEAR verified in native logs.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP, editor drag/save and manual visual acceptance.
- [ ] Replacement default migration: matched parity/resource tests, API/capture/editor and four-view integration, experiment export and rollback; physical gates unchanged.

See [Patch 0_5_72](PATCH_0_5_72.md).

---

# V0571 — Isolated SUMO lane queues and turning scenarios

Candidate `0_5_71`; previous `0_5_70`; accepted baseline `0_5_0`; Update 26 / S04. Owner PASS pending.

- [x] Standard CI, compile, structure, offline regressions, frontend tests/build and blocking audit passed on 26b.
- [x] Native pinned dependency, shadow lifecycle, deterministic demand and lane trials passed.
- [x] Actual stop-line queue, blocked exit, straight and turning movement, entry permission, WALK/CLEAR and completed journeys verified in native logs.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP, editor drag/save and manual visual acceptance.
- [ ] Multi-intersection transfer/spillback, matched parity/resource checks, native endurance and physical gates.

See [Patch 0_5_71](PATCH_0_5_71.md).

---

# V0570 — Persistent articulated pedestrians and observed gait

Candidate `0_5_70`; previous `0_5_69`; accepted baseline `0_5_0`; Update 25 / S03. Owner PASS pending.

- [x] Standard CI, exact dependencies, typecheck/build and blocking audit passed on application revision.
- [x] Three actual movement-helper fixtures for WALK/CLEAR, curb holds, slow motion and seeded reentry passed.
- [x] Deterministic presentation motion and actual WebGL pedestrian group identity, gait, interpolation, pause and removal passed; screenshot inspected.
- [x] React legacy editor/overlay fallback, retry and rollback passed.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP, actual editor drag/save, full motion and four-camera visual acceptance.
- [ ] Physical-obstruction/collision and downstream-capacity tests, full clearance safety, GPU benchmarks and endurance; physical gates unchanged.

See [Patch 0_5_70](PATCH_0_5_70.md).

---

# V0569 — Persistent vehicle meshes and bounded motion interpolation

Candidate `0_5_69`; previous `0_5_68`; accepted baseline `0_5_0`; Update 24 / S03. Owner PASS pending.

- [x] Standard CI, locked dependencies, typecheck/build and blocking audit passed on application revision.
- [x] Deterministic motion, mirrored heading, reentry, pause/resume, reset and removal fixtures passed.
- [x] Actual WebGL mesh variants, drawing, context-loss/disposal and React fallback tests passed; downloaded screenshot inspected.
- [x] Stable group mapping reviewed in source; direct browser reference-identity test remains outstanding.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP, actual editor drag/save, full motion and four-camera visual acceptance.
- [ ] Native GPU benchmarks, endurance and physical gates.

See [Patch 0_5_69](PATCH_0_5_69.md).

---

# V0568 — Opt-in Three.js road renderer

Candidate `0_5_68`; previous `0_5_67`; accepted baseline `0_5_0`; Update 23 / S03. Owner PASS pending.

- [x] Exact dependencies, geometry, audit, typecheck/build passed.
- [x] Actual WebGL draw/pixels/top/context-loss/disposal and React integration fallback/retry/rollback passed.
- [x] Standard CI passed on application revision 6380561a6038d0dc3ee85a4bd7cf2bd1a0dc705f.
- [ ] Exact release commit CI.
- [ ] Owner Windows/ESP, actual editor drag/save round trip, four-view manual check.
- [ ] GPU benchmarks, detailed agents and interpolation; physical gates unchanged.

See [Patch 0_5_68](PATCH_0_5_68.md).

---

# V0567 — Optional SUMO shadow integration

Candidate `0_5_67`; previous `0_5_66`; accepted baseline `0_5_0`; Update 22 / S02. Owner PASS pending.

- [x] Pinned SUMO/TraCI/libsumo reference and controlled native repeatability trials passed.
- [x] Python 3.10.11 native compatibility, package closure and advisory metadata checks passed.
- [x] Camera integration, asynchronous worker, lifecycle, error recovery and virtual permission tests passed in CI.
- [x] Standard frontend build/typecheck/regressions and blocking audit passed on application revision.
- [ ] Exact release metadata commit CI (pending at publication).
- [ ] Owner Windows default-mode acceptance and optional shadow end-to-end exercise.
- [ ] Matched legacy comparison, native dependency binary audit, endurance and physical hardware validation.

See [Patch 0_5_67](PATCH_0_5_67.md).

---

# V0566 — Frontend dependency security remediation

Candidate `0_5_66`; previous `0_5_65`; accepted baseline `0_5_0`; security prerequisite 21b (not a numbered roadmap completion).

- [x] Exact Windows trial dependency resolution and npm ci passed.
- [x] Trial blocking audit reported zero vulnerabilities; frontend regression, typecheck and build passed.
- [x] Complete generated manifests recovered and dependency diff reviewed.
- [x] Committed 0_5_66 full CI and blocking audit passed (45644478903; zero reported vulnerabilities).
- [ ] Owner Windows/ESP PASS and browser acceptance.
- [ ] Real SUMO smoke and new dependency review before Update 22.

See [Patch 0_5_66](PATCH_0_5_66.md).

---

# V0565 — Fixed-step legacy simulator adapter

Candidate `0_5_65`; previous `0_5_64`; accepted baseline `0_5_0`; Update 21 / S02.

- [x] Fixed-step clock adapter, seed/monotonic injection and legacy ownership retained.
- [x] Three isolated scheduler tests and syntax checks passed; exact hashes verified.
- [x] Fourth actual legacy-agent regression, integrated compile/test/API parity and full CI passed (45621580527).
- [ ] Owner Windows/ESP PASS.
- [ ] Remediate identified npm vulnerabilities and execute pinned SUMO smoke before engine adoption.
- [ ] Physical gates unchanged.

See [Patch 0_5_65](PATCH_0_5_65.md).

---

# V0564 — Simulation engine evaluation foundation

Candidate `0_5_64`; previous `0_5_63`; accepted baseline `0_5_0`; Update 20 / S01.

- [x] Upstream comparison and conditional selection documented.
- [x] Offline fixture, trace and missing-binary regressions passed; compile and exact source hashes verified.
- [x] Real invocation attempted; blocked explicitly, zero external trials.
- [ ] Current CI and owner PASS.
- [ ] Pinned SUMO Windows smoke, matched engine/render benchmarks and dependency security review before adoption.
- [ ] Physical gates unchanged.

See [Patch 0_5_64](PATCH_0_5_64.md) and [engine evaluation](SIMULATION_ENGINE_EVALUATION.md).

---

# V0563 — Centralized frontend polling and cancellation

Candidate `0_5_63`; previous `0_5_62`; accepted baseline `0_5_0`; Update 19 / A04.

- [x] Shared polling scope and API cancellation implemented.
- [x] Mocked core/API runtime regression and isolated strict TypeScript compilation passed.
- [x] Initial CI failure localized to obsolete V059 source predicate; corrected predicates checked directly.
- [x] Correction 19a full offline regressions passed in CI.
- [x] Correction 19b replaces incompatible TypeScript compiler API; corrected harness passed locally on TypeScript 5.8.3, exact staged hashes verified.
- [ ] Locked TypeScript 7.0.2 Windows CI, integrated typecheck/build, browser and owner acceptance.
- [ ] Investigate two high-severity npm audit findings before adopting new dependencies.
- [ ] Physical gates unchanged.

See [Patch 0_5_63](PATCH_0_5_63.md).

---

# V0562 — Source-qualified traffic observations

Candidate `0_5_62`; previous `0_5_61`; accepted baseline `0_5_0`; Update 18 / A03.

- [x] Source-qualified analytics and observation lifetime guards staged.
- [x] Isolated observation helper checks and compilation passed.
- [ ] Full trajectory/queue/history/network/signal regressions, candidate CI and owner PASS.
- [ ] Physical gates and matched ESP throughput/CPU measurements remain outstanding.

See [Patch 0_5_62](PATCH_0_5_62.md).

---

# V0561 — Scope selected-source tracking by camera and junction

Candidate `0_5_61`; previous `0_5_60`; accepted baseline `0_5_0`; Update 17 / A03.

- [x] Camera/junction/acquisition scope and bounded replay watermark implemented.
- [x] Isolated continuity helper checks and compilation passed.
- [ ] Full tracker/route regressions, candidate CI and owner Windows/ESP acceptance.
- [ ] Matched ESP throughput/CPU comparison and physical peripheral prerequisites.

See [Patch 0_5_61](PATCH_0_5_61.md).

---

# V0560 — Separate ATL1 transport framing from camera lifecycle

Candidate `0_5_60`; previous `0_5_59`; accepted baseline `0_5_0`; Update 16 / A04.

- [x] Existing packet and socket-read implementation extracted without changing wire framing or worker ownership.
- [x] Isolated transport regression groups and compilation passed.
- [x] Initial CI failure localized to outdated legacy source assertion; corrected static predicates checked directly against parent source.
- [ ] Corrected legacy test and new compatibility-import regression execution in CI.
- [ ] Full candidate CI and Windows/ESP owner acceptance.
- [ ] Matched before/after ESP throughput and PC CPU measurements.
- [ ] Physical lighting/speaker remain blocked.

See [Patch 0_5_60](PATCH_0_5_60.md).

---

# V0559 — Unified camera observation identity

Candidate `0_5_59`; previous `0_5_58`; accepted baseline `0_5_0`; Update 15 / A02.

- [x] Immutable internal identity contract, existing public frame metadata preserved by design.
- [x] Isolated contract assertions and compilation.
- [ ] Full producer and freshness regression CI, Windows/ESP owner acceptance.
- [ ] Physical lighting/speaker authorization and hardware prerequisites remain blocked.

See [Patch 0_5_59](PATCH_0_5_59.md).

---

# V0558 — Synthetic speaker preparation

Candidate `0_5_58`; previous `0_5_57`; accepted baseline `0_5_0`; roadmap Update 14 / H07.

- [x] Fixed synthetic notice catalog, normalized volume/duration bounds and explicit arming; existing fake controller reused.
- [x] Seven speaker and six lighting focused tests and isolated compilation passed locally.
- [x] No actual audio, physical output, live route, driver or firmware integration.
- [ ] Full candidate CI and owner acceptance.
- [ ] Physical speaker BLOCKED: confirm hardware/electrical/acoustic specs, driver, independent fail-safe and authorization before real output. Physical lighting gate remains open.

---

# V0557 — Synthetic lighting preparation

Candidate `0_5_57`; previous `0_5_56`; accepted baseline `0_5_0`; roadmap Update 13 / H07.

- [x] Existing fake controller reused, disabled by default, synthetic-only binary pulse.
- [x] Six focused tests and isolated Python compilation passed locally.
- [x] No physical output, firmware, network command, live route or physical capability advertisement.
- [ ] Full candidate CI and owner acceptance.
- [ ] Physical lighting gate BLOCKED: verify hardware model, voltage/current, driver/interface, controlled-bench authorization and independent hardware fail-safe before real output.

---

# V0556 — Fake-only bench output abstraction

Candidate `0_5_56`; previous `0_5_55`; baseline `0_5_0`.

- [x] Disabled-by-default, explicit local test authorization, fake adapter only.
- [x] Bounded commands, matched acknowledgment, timeout, disconnect, explicit off and monotonic expiry; eight local deterministic tests and compilation passed.
- [x] No public route, live controller integration, GPIO, network transport or physical output.
- [ ] Full candidate CI and owner acceptance.
- [ ] Before any future physical lighting adapter: verify actual hardware/interface, authorization, electrical safety and independent fail-safe design.

---

# V0555 — Camera setup and connection workflow

Candidate `0_5_55`; previous `0_5_54`; accepted baseline `0_5_0`.

- [x] Source-coherent selected status; network probe outside manager lock.
- [x] Validated camera form, source-qualified error/stale/waiting labels, retry and saved profile retention; stale poll/preview guards.
- [ ] Focused backend and UI regression, full offline suite, structure, TypeScript typecheck and frontend build pass in CI.
- [ ] Windows application validation, two-camera selection, unplug/retry, restart and explicit owner PASS.
- [ ] Preserve disabled physical/public-road outputs.

---

# V0554 — Derived device capability contract

Candidate `0_5_54`, previous `0_5_53`, accepted baseline `0_5_0`.

- [x] Source-qualified capability/health projector passes 3/3 isolated pytest cases, 11 physical states, simulated mode and unknown/unsupported module guards.
- [x] Unsupported lighting/speaker output always unavailable and physical output explicitly disabled; existing saved profile fields unchanged by implementation.
- [x] New V0554 registry round-trip and existing saved-camera lifecycle tests passed in CI run 45425380717.
- [x] V0525 token-aware diagnostics fixture correction resolved CI run 45424883577's failure, preserving retired-source invalidation.
- [x] CI structure, targeted API/source tests, full offline suite, TypeScript typecheck and frontend build passed (run 45425380717, commit 1840f9bc).
- [ ] Complete Windows owner runner, real ESP failure/recovery checks and obtain explicit owner PASS.
- [ ] Do not promote baseline or activate any public-road signal output.

---

# V0553 — Camera endurance benchmarking

Candidate `0_5_53`, previous `0_5_52`, accepted baseline `0_5_0`.

- [x] Read-only, hardware-free recorder using existing `/api/camera/remote/status` per-camera projection; no stream control or decoding.
- [x] Deterministic, locally executed synthetic two-camera/counter/reset/outage/CSV/JSON/privacy tests (3/3 passed); compiled local Python sources.
- [ ] Full repository offline regressions and `scripts/check_structure.py`, Windows UI/backend runner, frontend build.
- [ ] Actual ESP test records firmware, settings, power/Wi-Fi conditions, duration, frame age/FPS, missing frames and observed recovery.
- [ ] Process CPU/memory separately measured with an identified backend PID and optional psutil, or explicitly reported unavailable.
- [ ] Explicit owner PASS before baseline promotion; no physical/public-road signal output.

---

# V0552 — Camera transport diagnostics

Candidate `0_5_52`, previous `0_5_51`, accepted baseline `0_5_0`.

- [ ] Repeated sequence packets do not publish duplicate observations; gaps, resets and TCP reopens are counted/baselined correctly.
- [ ] Measured FPS/interval use monotonic receive timing; original per-source cache age and disconnected/stale state are correct.
- [ ] Multi-camera isolation, retired worker, source selection and existing response fields remain compatible.
- [ ] Run V0552 and existing camera lifecycle regressions, full offline suite, structure, frontend typecheck/build, Windows smoke.
- [ ] Run actual ESP/reboot/weak Wi-Fi verification separately. Explicit owner PASS required; no hardware signal output.

---

# V0551 — Emergency evidence and virtual network clearance

Candidate `0_5_51`, previous `0_5_50`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Compatible grant preserves prior conflict clearance; overlapping release histories and standalone invalid lamps safe.
- [ ] Distinct fresh same-source frames required; negative/missing/expired evidence and route removal withdraw pending priority.
- [ ] Protected clearance and configured conflict regression; V0551 and prior emergency/network tests, full structure/offline/typecheck/build and live smoke pass.
- [ ] Explicit owner PASS required. No physical actuation.

---

# V0550 — Stale-input virtual signal fallback

Candidate `0_5_50`, previous `0_5_49`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Camera source-time expiry and replay; missing/future/unavailable observations suppressed.
- [ ] Persistence restarts after gaps; unverified class conditions unavailable; fused evidence age uses oldest view.
- [ ] Protected amber, all-red, WALK and CLEAR sequence maintained without conflicting virtual permissions.
- [ ] V0550 and related signal/crosswalk regressions, full structure/offline/typecheck/build and live smoke pass.
- [ ] Explicit owner PASS required. No physical actuation.

---

# V0549 — Reproducible offline regression execution

Candidate `0_5_49`, previous `0_5_48`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Shared offline discovery lists the same suite in Windows and CI; hardware and live smoke remain excluded from offline tests.
- [ ] Focused camera/inference/model/firmware changes select full offline suite; unknown/deleted tests fall back safely.
- [ ] Runner and selector regressions, structure, full offline suite, frontend typecheck/build and live smoke pass in owner environment.
- [ ] Owner Windows/ESP acceptance pending; explicit owner PASS before baseline promotion. No physical actuation.

---

# V0548 — Invalidate disconnected camera observations

Candidate `0_5_48`, previous `0_5_47`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Stop/disconnect/restart clears only affected source and rejects old worker delivery.
- [ ] Retired/mode-obsolete inference results unavailable; active neighbour and normal inference survive.
- [ ] V0548, V0544–V0547, multi-camera and inference-shutdown regressions; full structure/offline/typecheck/build pass.
- [ ] Windows/ESP acceptance; explicit owner PASS required. No physical actuation.

---

# V0547 — Preserve ESP cached-frame identity

Candidate `0_5_47`, previous `0_5_46`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Cached promotion preserves timestamp, source and frame ID, including A/B/A replay and simulation return.
- [ ] New accepted packets get distinct IDs, including equal receive milliseconds; background frames do not replace the selected source.
- [ ] Stale cache rejected; ordinary receiver upload remains functional; multi-camera publication race and V0544–V0546 regressions pass.
- [ ] Full offline checks, typecheck/build and Windows/ESP acceptance pass. Explicit owner PASS required; no physical actuation.

---

# V0546 — ESP worker retirement and recovery

Candidate `0_5_46`, previous `0_5_45`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Retired-worker errors, cleanup and recovery do not change replacement socket, status, settings or counters.
- [ ] Join remains bounded; normal transport/reconnect and V0544/V0545 regressions pass.
- [ ] V0546 deterministic cases, remote-camera integrations, structure, full offline tests and frontend typecheck/build pass.
- [ ] Windows/ESP reboot, start/stop and mode switching verified; owner PASS before promotion. No physical signal actuation.

---

# V0545 — ESP TCP socket-open cancellation

Candidate `0_5_45`, previous `0_5_44`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] A socket returned after cancellation, replacement or simulation entry is closed without publishing connection state or entering the receive loop.
- [ ] Cleanup of an unowned socket does not clear the replacement connection; normal open and reconnect behavior is preserved.
- [ ] Focused V0545/V0544 and remote camera regressions, structure, full offline checks, frontend typecheck/build pass.
- [ ] Owner Windows/ESP checks pass; explicit owner PASS before any baseline change. No physical signal actuation.

---

# V0544 — ESP TCP post-read cancellation boundary

Candidate `0_5_44`, previous `0_5_43`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Late packet completed after stop or simulation entry is not counted or published by the receive loop.
- [ ] Ordinary packet delivery and EOF remain unchanged; stop/simulation EOF outcomes are not misclassified as unexpected stream endings.
- [ ] Focused TCP cancellation and existing remote camera regressions, structure, full offline checks, frontend typecheck/build pass.
- [ ] Windows/ESP repeated stop/start and simulation switching pass; no physical signal actuation; explicit owner PASS before baseline changes.

---

# V0543 — Bounded fragmented camera upload buffering

Candidate `0_5_43`, previous `0_5_42`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] HTTP upload body aggregation uses one bounded bytearray; no per-chunk list and join remain.
- [ ] Valid fragmented JPEG/PNG bytes survive exactly, including empty chunks.
- [ ] 8 MiB boundary accepted; first oversized chunk rejected immediately with existing 413 envelope and exact size details.
- [ ] Strict HTTP decode, ESP TCP fast path, simulation signals, 3D scene and original-image coordinates are unchanged.
- [ ] V0540/V0541/remote camera regressions, structure, full offline suite, frontend typecheck/build and Windows owner runner pass; explicit owner PASS before baseline changes.

---

# V0542 — Separate HTTP image validity from ESP TCP transport

Candidate `0_5_42`, previous `0_5_41`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Legacy HTTP uploads require fully decodable MIME-matched images and ≤16,777,216 pixels, while preserving the 8 MiB streaming byte limit.
- [ ] ESP TCP frame path uses existing lightweight header validation, with no redundant OpenCV decode or changed camera transport framing.
- [ ] Old remote-camera TCP fixture regressions, V0540/V0541 upload tests and unchanged signal/3D tests pass.
- [ ] Structure, offline regressions, frontend TypeScript/build, Windows `update_test_run.ps1 -SkipUpdate`, actual ESP hardware and owner acceptance.
- [ ] No baseline promotion or merge without explicit owner PASS.

---

# V0541 — Decodable camera frames

Candidate `0_5_41`, previous `0_5_40`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Complete JPEG/PNG uploads pass with correct metadata; truncated and MIME-mismatched uploads return stable 422 without mutating the latest frame or counter.
- [ ] More than 16,777,216 declared pixels are rejected before image decoding; the existing 8 MiB upload-body cap is preserved.
- [ ] Camera inference, 3D simulation, signal interlocks and ESP transport/preview remain unaffected.
- [ ] Focused V0541/V0540/camera service/API regressions, structure, offline suite, TypeScript typecheck/build, Windows `update_test_run.ps1 -SkipUpdate`.
- [ ] Owner explicitly confirms PASS before baseline change or merge.

---

# V0540 — Bounded camera-frame upload

Candidate `0_5_40`, previous `0_5_39`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] `POST /api/camera/frame` consumes an 8 MiB stream but immediately rejects bytes above the limit without reading the rest.
- [ ] Oversized requests retain `CAMERA_FRAME_TOO_LARGE`, HTTP 413, request ID and error metadata; no invalid frame reaches service storage.
- [ ] Existing 3D simulation, vehicle/pedestrian signals, physical camera previews, uploads and image-coordinate editor remain unchanged.
- [ ] Focused streaming, camera service/API, structure, full offline regressions, frontend typecheck/build and Windows `update_test_run.ps1 -SkipUpdate` pass.
- [ ] Explicit owner PASS before baseline promotion or any merge to `main`.

---

# V0539 — Shared 3D keyboard/mirror regression

Candidate `0_5_39`, previous `0_5_38`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] V0523 regression checks the exported `simulationSourcePoint` helper and preview wiring, not the removed inline declaration.
- [ ] Keyboard orbit/tilt/zoom/Home, editor safety, four 3D camera views and signal-post mirroring remain unchanged.
- [ ] Focused V0523 and V0515 regressions, structure, offline suite, frontend typecheck/build and Windows `update_test_run.ps1 -SkipUpdate` pass.
- [ ] Explicit owner PASS before acceptance, baseline promotion or merging to `main`.

---

# V0537 — Mirrored 3D signal post placement

Candidate `0_5_37`, previous `0_5_36`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Both 3D signal posts mirror with Camera B/C/D along with agents.
- [ ] `test_v0515_3d_simulation.py`, structure, offline regressions and frontend typecheck/build pass.
- [ ] Run Windows `update_test_run.ps1 -SkipUpdate`; inspect four views and confirm PASS before baseline promotion.

---

# V0538 — Documentation restoration

Candidate `0_5_38`, previous `0_5_37`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Full changelog and local-testing history are retained.
- [ ] `0_5_37` mirrored signal-post code remains unchanged.
- [ ] Run the Windows owner test and confirm PASS before baseline promotion.

---

# V0537 — Mirrored 3D signal post placement

Candidate `0_5_37`, previous `0_5_36`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Both 3D signal posts mirror with Camera B/C/D along with agents.
- [ ] `test_v0515_3d_simulation.py`, structure, offline regressions and frontend typecheck/build pass.
- [ ] Run Windows `update_test_run.ps1 -SkipUpdate`; inspect four views and confirm PASS before baseline promotion.

---

# V0536 — Correct vehicle-type layout regression

Candidate `0_5_36`, previous `0_5_35`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Legacy source-frame test accepts all four synthetic vehicle types and still rejects metadata banners/signal lamps.
- [ ] V0535 3D visuals, pedestrian reentry, phases, image-coordinate editor and ESP preview remain unchanged.
- [ ] Focused layout/3D/legacy tests, structure, offline regressions and frontend typecheck/build pass.
- [ ] Run Windows `update_test_run.ps1 -SkipUpdate` and explicitly confirm PASS before baseline promotion.

---

# V0535 — Diverse vehicles, better people and safe respawn presentation

Candidate `0_5_35`, previous `0_5_34`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

- [ ] Car, SUV, van and bus are visibly distinct from all four simulated camera viewpoints.
- [ ] Pedestrians show head/hair, clothing, arms, legs and feet, and do not slide backwards when recycled after exiting.
- [ ] Ordinary movement remains smooth; pause/resume, orbit, zoom, overlays and camera editing/capture remain unchanged.
- [ ] Focused agent/legacy tests, structure, offline regressions, frontend typecheck/build, and Windows `update_test_run.ps1 -SkipUpdate` pass.
- [ ] Owner confirms PASS before any baseline change or merge to `main`.

---

# V0534 — Volumetric 3D preview

Candidate \`0_5_34\`, previous \`0_5_33\`, accepted baseline \`0_5_0\`, branch \`feature/interactive-3d-simulation\`.

- [ ] Cars have raised cabins/body walls/wheels; pedestrians stand upright with heads and limbs on all four cameras.
- [ ] Eastbound/westbound cars respawn off-screen without backwards animation; regular motion interpolates smoothly.
- [ ] Orbit, zoom, top/editor view, overlays, pause/resume, signals, source-image coordinates, capture and ESP views still work.
- [ ] Run focused `test_v0515_3d_simulation.py`, structure, offline regressions, TypeScript typecheck, build and Windows `update_test_run.ps1 -SkipUpdate`.
- [ ] Explicit owner PASS before baseline promotion or any merge to `main`.

---

# V0533 — Correct Hallmark shell test

Candidate `0_5_33`, previous `0_5_32`, baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

- [ ] The V0532 regression verifies dashboard redirection only when tools are being hidden from Simulation Experiments.
- [ ] Existing V0532 UI remains unchanged and the full offline CI suite, structure and frontend typecheck/build pass.
- [ ] Run `update_test_run.ps1 -SkipUpdate` after pulling the feature branch on Windows; verify pointer/keyboard, light/dark and narrow layouts.
- [ ] Confirm explicit owner PASS before baseline or `main` changes.

---

# V0532 — Hallmark sidebar clarity

Candidate `0_5_32`, previous `0_5_31`, accepted baseline `0_5_0`; feature branch `feature/interactive-3d-simulation`.

- [ ] Brand panel is not interactive; a labeled native Simulation tools button responds to mouse and keyboard and indicates `aria-pressed`.
- [ ] When tools are hidden from Simulation Experiments, existing navigation returns to Dashboard; no other page/state behavior changes.
- [ ] Light/dark theme, visible focus, narrow layout, legacy descriptions and persistent version/status still work.
- [ ] `test_v0532_hallmark_shell.py`, related navigation/style regressions, structure, full offline CI and frontend typecheck/build pass.
- [ ] Pull the feature branch and run `update_test_run.ps1 -SkipUpdate` on Windows; explicitly confirm PASS before baseline promotion.

---

# V0531 — Align legacy camera-region structure regression

Candidate `0_5_31`, previous `0_5_30`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

- [ ] V0418 camera/region test checks the shared phase lookup and both phase-aware movement calls.
- [ ] The `0_5_30` runtime optimization remains unchanged: one controller evaluation per 50 ms simulator substep, with protected vehicle/pedestrian phase behavior.
- [ ] Full candidate CI passes, including all offline regressions and frontend typecheck/build.
- [ ] Pull feature branch, run `update_test_run.ps1 -SkipUpdate`, verify synthetic movement/camera views and unchanged ESP preview on Windows.
- [ ] Explicit owner PASS before accepting a baseline or merging to `main`.

---

# V0530 — Shared protected simulation phase snapshot

Candidate `0_5_30`, previous `0_5_29`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

- [ ] Regression confirms exactly one protected controller query per 50 ms substep (four for 200 ms), used for both vehicle and pedestrian movement.
- [ ] Vehicle stop-line queuing and release, curb waiting/WALK and yellow/all-red/pedestrian-clear phases remain correct.
- [ ] Camera simulation API, 3D scene, previous mirror-render optimization and complete candidate CI pass.
- [ ] Pull the feature branch; run `update_test_run.ps1 -SkipUpdate` from the repository root (default runner updates `main`).
- [ ] Confirm normal simulated movement, pause/resume, density changes and unaffected ESP preview on Windows.
- [ ] Owner explicitly confirms PASS before accepting the baseline or merging.

---

# V0529 — Simulation mirror-render optimization

Candidate `0_5_29`, previous `0_5_28`, baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

- [ ] Mirror B/C/D frames are pixel-identical to the expected flips without re-decoding canonical PNG.
- [ ] Simulation API and 3D scene regressions pass; full candidate CI passes.
- [ ] Pull the feature branch and run `update_test_run.ps1 -SkipUpdate` (default runner targets `main`).
- [ ] Inspect four virtual camera orientations, pause/resume, density change, capture and real ESP camera preview on Windows.
- [ ] Explicit owner PASS before changing the baseline or merging into `main`.

---

# V0528 — Emergency evidence after camera reconnect

Candidate `0_5_28`, previous `0_5_27`, accepted baseline `0_5_0`. Trust strictly newer source timestamps for emergency-evidence freshness even if a camera reconnect resets its frame counter. A negative reconnect frame clears older ambulance evidence, while equal/older timestamp replays remain rejected. Confirmation still requires two distinct positive observations at least one second apart from the same camera; protected virtual traffic signals and disabled physical outputs are unchanged.

---

- [ ] A newer ambulance-positive frame with reset frame number may complete valid same-source confirmation.
- [ ] A fresh negative with reset counter clears old positives; an older-timestamp replay cannot confirm priority.
- [ ] Existing emergency, camera freshness and virtual safety regressions pass; CI and Windows/ESP owner PASS pending.

# V0527 — Late inference shutdown guard

Candidate `0_5_27`, previous `0_5_26`, accepted baseline `0_5_0`. Discard late inference results when stop is requested, preventing a model call that finishes after the bounded worker shutdown from repopulating cleared per-camera caches or publishing obsolete Crosswalk observations. The prior duplicate-worker guard, normal inference behavior and disabled physical outputs remain unchanged.

---

- [ ] Block an inference call, stop the worker, then finish detection; its result and Crosswalk publication must be discarded.
- [ ] Previous worker-lifecycle and camera source-freshness regressions remain passing.
- [ ] CI compile/structure/regression/frontend checks pass; Windows/ESP and explicit owner PASS pending.

# V0526 — Inference worker shutdown safety

Candidate `0_5_26`, previous `0_5_25`, accepted baseline `0_5_0`. Preserve a live inference worker reference after its 2-second bounded shutdown join expires; subsequent start attempts cannot create parallel inference threads while the prior worker is running. Clear cached observations as before; no changes to inference results, traffic signals or physical outputs.

---

- [ ] A worker still active after the bounded join remains tracked; restart cannot launch a second worker.
- [ ] A completed worker can be started again, and results clear on stop.
- [ ] Existing AI/camera and virtual signal regressions remain green.
- [ ] CI, Windows/ESP and explicit owner PASS pending.

# V0525 — Per-camera inference diagnostics

Candidate `0_5_25`, previous `0_5_24`, accepted baseline `0_5_0`. Expose measured per-camera inference latency, source frame age and freshness in the existing inference response and Camera AI Preview. Diagnostics are per-source and never fabricated; stale/mismatched-model frames are unavailable for AI overlay. Existing signal decisions and physical-output restrictions are unchanged.

---

- [ ] Camera A/B diagnostics reflect only their own source.
- [ ] Stale/missing/model-switched detections remain unavailable.
- [ ] CI, typecheck/build, local Windows/ESP and explicit owner PASS.

# V0524 — Multi-camera source freshness

Candidate `0_5_24`, previous `0_5_23`, accepted baseline `0_5_0`. Harden existing per-source background inference: discard repeated or out-of-order camera samples independently, allow frame-number resets only with newer timestamps, and prevent detection-cache reuse across reconnects. Existing simulation/real frame routing and selected-source traffic state remain distinct.

---

- [ ] Source ordering and inference cache reconnect regressions PASS.
- [ ] Separate camera routing and source selection remain intact.
- [ ] CI, Windows camera reconnect and owner PASS.

# V0523 — Keyboard-accessible 3D camera

Candidate `0_5_23`, previous `0_5_22`, accepted baseline `0_5_0`. The existing 3D viewport supports keyboard orbit/tilt, zoom and view reset with a visible focus indicator. This is a view-only enhancement: simulator agents, image-coordinate regions, AI detections and ESP camera feeds are untouched.

---

- [ ] Keyboard-only 3D camera controls and focus are visible.
- [ ] Image-aligned region editing remains unchanged.
- [ ] TypeScript/build, Windows/ESP tests and owner PASS.

# V0522 — Disconnected/conflicting network safety

Candidate `0_5_22`, previous `0_5_21`, accepted baseline `0_5_0`. Virtual network signals now fail closed on contradictory lamp/phase data and hold a connected movement red when a conflict-linked neighbor's signal state disappears. Existing clearance and priority rules are retained; no physical signal output.

---

- [ ] Missing-controller and contradictory-lamp regressions PASS.
- [ ] Existing coordination/emergency tests PASS.
- [ ] CI, Windows and ESP validation PASS; owner explicitly accepts.

# V0521 — Same-source ambulance confirmation

Candidate `0_5_21`, previous `0_5_20`, accepted baseline `0_5_0`. Emergency evidence must include two distinct valid, positive camera frames at least 1,000 ms apart from the same source. Positive observations from different camera views alone never confirm a route. Existing protected phases and hardware-disabled behavior are unchanged.

---

- [ ] Same-source emergency, older emergency and conflict regressions pass.
- [ ] CI, local Windows runner and owner PASS are confirmed.

# V0520 — Candidate CI automation

Candidate `0_5_20`, previous `0_5_19`, accepted baseline `0_5_0`. Windows GitHub Actions runs Python compile, project structure, offline regressions and frontend typecheck/build on the feature branch. Local Windows smoke and ESP checks remain pending; no traffic-signal runtime behavior changes.

---

- [ ] CI PASS on candidate commit.
- [ ] Owner Windows startup/API smoke PASS.
- [ ] Owner hardware/3D checks and explicit PASS.

# V0519 — Emergency evidence confirmation candidate

- [ ] On `feature/interactive-3d-simulation`, version `0_5_19` follows `0_5_18`; accepted baseline remains `0_5_0`.
- [ ] Re-reading one positive frame and updating an unrelated camera cannot create a second confirmation.
- [ ] Synchronized views of one observation do not satisfy the one-second frame-time span; two distinct fresh positive frames can request an explicitly configured route.
- [ ] Negative, missing, stale and model-switched observations clear invalid evidence.
- [ ] Unique route validation, conflict interlock, protected pedestrian/amber/all-red transitions, request duration/expiry and hardware-disabled status remain intact.
- [ ] The emergency safety regressions, 3D/camera/Crosswalk checks, structure guard, and frontend typecheck/build pass.
- [ ] The feature-branch Windows runner, startup and any connected ESP/camera checks pass.
- [ ] Owner confirms PASS; do not change `passed_baseline` before confirmation.

---

# V0518 — Interactive 3D simulation typecheck repair candidate

- [ ] On `feature/interactive-3d-simulation`, version `0_5_18` after `0_5_17`; accepted baseline stays `0_5_0`.
- [ ] Frontend TypeScript typecheck and Vite production build pass.
- [ ] 3D status phase/count render while a scene is active and switch to the error/loading state when no active scene is available.
- [ ] Prior `0_5_17` runtime, camera-frame, two-pair, and Crosswalk regressions still pass.
- [ ] `scripts/test_crosswalks_frontend_structure.py` accepts 3D simulated camera preview source/region editing and still verifies physical MJPEG.
- [ ] Existing camera-frame, two-pair, and Crosswalk regressions pass.
- [ ] Frontend typecheck/build, backend `/health`, and application startup/smoke pass on Windows.
- [ ] Camera Settings, Crosswalks, Region Editor, AI Preview and Dataset Capture show expected 3D simulation behavior; region saves, physical ESP images and signal safety remain unchanged.
- [ ] Owner confirms PASS; prior candidate `0_5_15` did not pass.

---

# V0515 — All live synthetic-camera views in 3D (candidate)

- [ ] Checked out `feature/interactive-3d-simulation`; `main` unchanged, VERSION `0_5_15`, accepted baseline `0_5_0`.
- [ ] Backend live simulation scene test and existing camera/frame, second-pair and Crosswalk tests pass.
- [ ] Structure gate, TypeScript/Vite build, backend `/health`, startup and smoke pass on Windows.
- [ ] Camera Settings and Camera Sources replace synthetic images with 3D; all four camera IDs select distinct source-aware views.
- [ ] Crosswalk Side A/B paired previews use their **assigned source IDs**, not hard-coded Pair 1; both render 3D.
- [ ] Crosswalk Region Editor opens 3D perspective with region footprints; Edit regions mode aligns the 3D top view and vertices save/reload correctly on A/B/C/D, even after switching sides.
- [ ] Camera AI Preview shows synthetic cars, people, configured regions and detector footprints together; visibility toggles and counts remain correct.
- [ ] Dataset Capture shows 3D synthetic preview and explicitly saves original PNG for real detector labeling/training.
- [ ] Orbit, Top, Zoom, Reset, pause, resume and density work; no stale source frames or false hardware-control claim.
- [ ] Real ESP previews, saved 2D label review, Network connections and traffic-signal arbitration are unchanged.
- [ ] Owner confirms PASS; stable baseline stays `0_5_0` until then.

---

# V0514 Release Consistency Repair Candidate

```text
version: 0_5_14
previous_version: 0_5_13
passed_baseline: 0_5_0
status: Unaccepted release-bundle correction candidate
```

- [ ] Connected Network links allow explicit movement-conflict selection and persist; invalid/duplicate conflicts are rejected.
- [ ] Coordinated virtual signals never report both conflicting movements green, including vehicle amber and pedestrian clearance.
- [ ] Blocked crossing shows virtual red hold with reason; phase clock remains paused and resumes after protected 2 s clearance.
- [ ] Emergency route requires configured conflicts; destination priority is bounded, cancelled on expiry/removal and preserves pedestrian safety.
- [ ] Camera AI observations still feed their own crosswalk controllers, with stale/partial source safeguards.
- [ ] Version/structure guard passes and finds current `PATCH_0_5_14.md`, three candidate documents, changelog section and only `0_5_14` in frontend version constant.
- [ ] `CameraDetectionView` TypeScript typecheck passes with missing `cameraStatus`; preview correctly falls back to frame or 1280×720 dimensions.
- [ ] Vite build, backend `/health` and startup/smoke pass on Windows.
- [ ] Existing camera AI preview, crosswalk independent simulation signals and Network virtual-only emergency priority do not regress.
- [ ] Owner confirms PASS; accepted baseline remains `0_5_0` until then.

## Previous 0_5_13

Two null-safe preview resolution reads were patched, but the candidate's incomplete release files prevented running the normal startup validation.

---

# V0512 Camera-to-Crosswalk Observation Candidate

```text
version: 0_5_12
previous_version: 0_5_11
passed_baseline: 0_5_0
status: Unaccepted candidate — full Windows and hardware tests pending
```

- [ ] Opt-in one-way emergency route defaults Off, confirms ambulance in two distinct frames across ≥1s, and requests only the configured next-crosswalk virtual controller.
- [ ] Emergency priority is bounded and never bypasses pedestrian clearance or amber/all-red transition.
- [ ] Ambiguous multiple routes are rejected; no physical LED outputs.
- [ ] Background inference routes assigned Side A/B frames into the matching independent controller without opening Network.
- [ ] Multi-camera region average, single-view, zero-objects and missing/stale/model-switched cases.
- [ ] Class-specific conditions use physical Crosswalk regions; untyped regions do not claim waiting/crossing/queue metrics.
- [ ] AI source/coverage and per-class counts visible in Network, selectable physical Crosswalk regions in Live Signal Adjustments.
- [ ] Real ESP camera AI drives only virtual, clearly labeled software signals; missing/stale streams stop the virtual preview.
- [ ] Existing signal transition limits, API envelopes, legacy traffic/AI pipeline, Network drag/persistence, camera switching and non-simulation mode unchanged.
- [ ] Focused Python tests, full Windows runner, TypeScript/Vite, backend startup/smoke and owner PASS.

## Previous V0511 Independent Controllers

# V0511 Independent Controllers Candidate

version: 0_5_11; previous_version: 0_5_10; passed_baseline: 0_5_0.

- [ ] Each saved Crosswalk has a separate simulated controller with isolated runtime/test state.
- [ ] Network shows independent states from new read-only API; no fabricated physical signal state.
- [ ] Crosswalk addition/deletion updates controller registry; simulation off clears simulation states.
- [ ] Network links report neighbors only. Coordination remains disabled; movement conflicts are not configured.
- [ ] Existing signal phases/protected transitions, camera, global simulation, Network drag/save and rule settings regressions pass.
- [ ] Full Windows runner, frontend build, API smoke and owner PASS. Baseline stays 0_5_0.

# V0510 Network Signal and Adjustment Checklist (partial)

```text
version: 0_5_10
previous_version: 0_5_9
passed_baseline: 0_5_0
status: Partially implemented; full validation and owner PASS pending
```

- [ ] Traffic Light Settings and Live Signal Adjustments appear under Traffic; existing Signal Control page still works.
- [ ] Default signal phase time saves/reloads, respects minimums/maximums, preserves profile scenarios.
- [ ] New adjustment templates are disabled by default; enabling supported class/zone or crowd rules persists without overwriting unrelated settings.
- [ ] Pedestrian near-end rule checks crossing count and phase-remaining seconds; no unsafe clearance shortening or conflicting vehicle green.
- [ ] Network cards show live simulator source-scoped signal colours/countdown and active adjustment label only for observed crossing; other crossing lamps are unavailable.
- [ ] Directly linked neighbours display advisory-only adjustment notices; no false crosswalk phase or controller claim.
- [ ] Existing Network drag/links/persistence, simulation, traffic state, tracking, camera operations and safety regression PASS.
- [ ] Full Python/TypeScript/Vite/startup/smoke/Windows/manual checks and owner PASS; baseline `0_5_0` stays unchanged.

## Previous V059 Global AI and Preview Candidate Checklist

```text
version: 0_5_9
previous_version: 0_5_8
passed_baseline: 0_5_0
status: Global AI multi-camera preview candidate
```

- [ ] Traffic section above AI, AI Models / Camera AI Preview in AI, Settings page absent.
- [ ] Upload/import .pt without overwrite, load one running model, set default, delete inactive model; active deletion rejected.
- [ ] Global confidence and model interval slider (100–2000 ms) persist after app restart; no duplicated confidence slider in Preview.
- [ ] Active saved ESP and simulated camera frames are independently inferred with one global model. No stale frame queues; missing cameras do not show stale observations.
- [ ] Preview switches among saved cameras without changing global selected source. Boxes/labels/confidence show on exact source image; saved Side A/B polygon aligns, per-class per-region counts appear separately and do not count an object twice in overlapping regions.
- [ ] Existing camera, crosswalk, legacy traffic analytics, Network, dataset capture and signal safety operate unchanged.
- [ ] Full Python regression, TypeScript/Vite, backend startup/`/health`, live smoke and owner hardware/UI acceptance; accepted baseline remains `0_5_0`.

## Previous V058 AI & Network Drag Candidate Checklist

```text
version: 0_5_8
previous_version: 0_5_7
passed_baseline: 0_5_0
status: AI workspace and Network drag connections candidate
```

- [ ] Camera Settings above AI group, with Camera AI Preview and AI Models only in AI group.
- [ ] Preview shows real selected camera inference, labeled boxes and class filters; no fake fallback detections or duplicate model mutation controls.
- [ ] AI Models loads/unloads/selects/defaults saved models and persists validated default detection confidence through existing runtime settings.
- [ ] Network connects only by dragging edge label to a different crossing edge label (or keyboard activation); preview line, cancel, duplicate rejection, and saved exact label-to-label lines work.
- [ ] Moving crossing boxes uses the title drag; previous connections/save API remain intact.
- [ ] Full Python regression, TypeScript/Vite build, backend startup/smoke and Windows visual acceptance pass; baseline remains `0_5_0`.

## Previous V057 Crossing-first Network Checklist

```text
version: 0_5_7
previous_version: 0_5_6
passed_baseline: 0_5_0
status: Crossing-first Network workspace candidate
```

- [ ] Crosswalks navigation above Network; saved crossing creates a Network box without another add action.
- [ ] Connections use numbered edges 1–4, can be removed, and remain after Save/reload; draggable positions persist.
- [ ] Deleting a crossing removes its Network links; invalid graph data rejected without overwriting prior config.
- [ ] Camera health on each box, selected-source-only AI observations, clear unavailable status for unobserved crossings.
- [ ] Legacy junction management accessible in Advanced section; no signal-control changes.
- [ ] Full Python offline regressions, frontend TypeScript/build, live backend smoke, responsive UI and owner PASS.

## Previous V056 Shared Physical Region Checklist

```text
version: 0_5_6
previous_version: 0_5_5
passed_baseline: 0_5_0
status: Two-view region geometry candidate
```

- [ ] Region 1 uses one name on A/B, top polygon on A and bottom polygon on B.
- [ ] Side switching retains logical region selection; no backend ID field is shown.
- [ ] Save/reload retains both polygons and shared name; legacy saved regions remain valid.
- [ ] Per-camera inferred counts have distinct camera-region IDs and a shared physical-region ID, without double-counting.
- [ ] Run full offline regression suite, frontend TypeScript/build, live smoke/startup and Windows visual acceptance. Baseline remains `0_5_0`.

## Previous V055 Regression Alignment Candidate Checklist

```text
version: 0_5_5
previous_version: 0_5_4
passed_baseline: 0_5_0
status: Camera/region regression alignment candidate
```

- [ ] Camera Settings structural regression accepts the current paired simulator API call and hidden-controls wiring.
- [ ] Historical V0418 regression verifies Side A/B switching clears stale polygon selection.
- [ ] Full offline regressions, frontend build, live backend smoke and visual confirmation on Windows.
- [ ] No camera/simulation/region persistence or signal behavior changed; owner PASS pending.

## Previous V054 Candidate Checklist

```text
version: 0_5_4
previous_version: 0_5_3
passed_baseline: 0_5_0
status: Camera-scoped counting candidate
```

- [ ] Different regions and IDs per camera side, Save regions persists both.
- [ ] Count detected classes only for active camera; no signal policy changes.
- [ ] Windows frontend build, smoke and user acceptance.

## V053 Release Consistency Candidate

```text
version: 0_5_3
previous_version: 0_5_2
passed_baseline: 0_5_0
status: V052 release metadata repair candidate
```

- [ ] Simulator controls and Experiments initially hidden; physical ESP options remain usable.
- [ ] Brand toggle by click/Enter/Space reveals/hides simulator tools across Camera Settings, Crosswalks, Region Editor and Junction Network.
- [ ] Saved source state, assignments and signal behavior unchanged; run Windows frontend tests and app smoke.

## V053 acceptance

- Verify update runner structure/version validation, frontend typecheck/build, backend smoke and Region Editor Save regions persistence.
- V052 Save regions implementation remains unchanged. Owner PASS pending.

## V0501 acceptance


```text
version: 0_5_0
previous_version: 0_4_24
passed_baseline: 0_5_0
status: Owner-accepted stable release
```

- [x] Owner confirmed PASS for `0_4_24` and explicitly requested the next stable version.
- [x] No application code, API, camera, hardware, data or signal logic changed for the V050 promotion.
- [ ] Optional local confirmation: app displays `0_5_0 Stable`.
- [ ] Optional local revalidation: Windows updater/test runner and existing Crosswalk/Region Editor acceptance paths.

## Historical V0424 and earlier checks (archival)


```text
version: 0_4_24
previous_version: 0_4_23
passed_baseline: 0_4_14
status: Crosswalk camera-side layout candidate
```

- [ ] Side A appears left and Side B right, each with one camera selector and its status above the schematic.
- [ ] The duplicate camera status section and the bottom Side B selector are removed.
- [ ] At narrow widths the columns stack without clipping.
- [ ] Camera assignments, status updates, save/reload, missing-source warnings and simulation remain functional.
- [ ] Focused Crosswalk regression, frontend typecheck/build, backend smoke and actual Windows browser layout are verified.

## Historical V0423 and earlier checks (archival)


```text
version: 0_4_23
previous_version: 0_4_22
passed_baseline: 0_4_14
status: Translucent region overlay candidate
```

- [ ] Crosswalk Region Editor unselected polygons show mint RGBA 0.10 fill over a visible camera frame.
- [ ] Selected polygon shows pale cream RGBA 0.22 fill, fully opaque 6px pale-yellow dashed stroke and draggable numbered vertices.
- [ ] Side A/B previews, geometry save/reload and both simulation camera pairs work normally.
- [ ] Hidden legacy editor uses the equivalent 0.10/0.22 translucent fills; Live AI/simulation overlays remain clear and dataset boxes unchanged.
- [ ] Focused Python regressions, frontend typecheck/build, backend smoke, startup and browser appearance are verified.

## Historical V0422 and earlier checks (archival; superseded appearance)

```text
version: 0_4_22
previous_version: 0_4_21
passed_baseline: 0_4_14
status: Responsive text layout and clear selected-region outline candidate
```

- [ ] Shared headings, buttons, status pills, cards and panel headers resize or wrap without text clipping.
- [ ] Junction camera IDs/link labels, Signal Control scenario descriptions and Simulation Experiment summaries show complete text.
- [ ] Short-height desktop windows can scroll Simulation Experiment results; data tables remain horizontally scrollable where necessary.
- [ ] Both selected and unselected region interiors remain fully clear; selected outline is thicker and brighter.
- [ ] Selected Python regressions, frontend typecheck/build, backend startup and live smoke pass.
- [ ] Camera Settings can add Pair 1 and then a second pair (C/D); all four saved IDs persist after restart.
- [ ] Saved camera selection and preview stream work for A/B/C/D; corresponding views are mirrored and share one signal-clock simulation.
- [ ] Deleting one simulation pair preserves the other pair and unrelated ESP profiles.
- [ ] Crosswalk camera-side dropdowns can select Pair 2 cameras, and saving/reloading keeps assignments.
- [ ] Python regressions, frontend typecheck/build, backend smoke and startup pass.
- [ ] Unselected Crosswalk Region polygons are fully transparent.
- [ ] Selected polygon has no fill, visible camera, brighter yellow dashed border and editable vertices.
- [ ] Legacy selected regions match; Live AI and simulation overlays remain fully transparent.
- [ ] Regression tests, frontend typecheck/build, backend smoke and startup pass.
- [ ] V0418 regression examines all matching camera-status-entry CSS declarations (cursor + background).
- [ ] All selected offline regressions, frontend typecheck/build, backend live smoke and startup pass on Windows.
- [ ] Saved cameras click selects the camera and shows the correct stream; keyboard and busy states work.
- [ ] Simulation frames contain only cars/people on the road/crossing, without labels or signal heads; signal-state API and behavior are intact.
- [ ] Crosswalk region Camera side uses selectable Side A/B toggle buttons.
- [ ] Region polygons remain completely unfilled, selected outlines/handles remain visible.
- [ ] Simulation active pill text is centered in its rounded border.
- [ ] Pre-patch source and regression reminder archive exists.
- [ ] TypeScript/build, Python regressions, startup and backend live smoke pass.
- [ ] Crosswalk region polygons are completely transparent in both normal and selected states, with outlines and draggable vertices preserved.
- [ ] Live AI and simulation region outlines remain visible without hiding camera frames.
- [ ] Dataset Review bounding boxes are unchanged; region geometry and saves work normally.
- [ ] Frontend typecheck/build and backend smoke pass.
- [ ] Traffic sidebar has no empty Zones page; Junctions and Crosswalks remain.
- [ ] Crosswalks → Edit regions still creates/edits/saves the same region geometry.
- [ ] Live AI, Signal Control, Analytics and feature descriptions show Region/Regions wording.
- [ ] Existing `/api/zones`, `zone_id` and saved configs remain fully compatible.
- [ ] Python regressions, TypeScript build, backend live smoke and app startup pass.
- [ ] Main dark canvas uses `#444557` without changing the sidebar, panels, mint accent or light mode.
- [ ] Palette/design regressions, frontend build, startup and live smoke pass on Windows.
- [ ] Old V0409 palette regression no longer requires `color-nav-heading-surface`.
- [ ] V0413 dedicated navigation regression still verifies the current sidebar.
- [ ] Python regressions, frontend typecheck/build, live backend smoke and app startup pass.
- [ ] Sidebar group headings use muted text and hairline divider instead of mint-bordered boxes.
- [ ] Selected navigation row uses neutral slate, no mint bar or dot, with clear text contrast.
- [ ] Sidebar hover remains subtle and keyboard focus is visibly outlined; other mint control states remain.
- [ ] Light/dark appearance and navigation work; frontend typecheck/build and smoke pass.
- [ ] V0411 layout regression checks the last alert CSS declaration and does not stop on its earlier grouped selector.
- [ ] Windows typecheck, frontend build, live smoke and app startup proceed.
- [ ] Junction cards display full-width draggable title bar with name and ID.
- [ ] Junction load, camera count, phase and alert statuses remain centered and readable without clipping.
- [ ] Numbered edge controls are placed north/east/south/west of the information area, not the whole card.
- [ ] Long names/IDs/statuses wrap and font sizes scale with card width at desktop/mobile sizes.
- [ ] Edge selection, node dragging, crosswalk linking and frontend typecheck/build work.
- [ ] Camera Settings ESP-only form has no unreachable `simulation` comparisons (TS2367).
- [ ] `npm run typecheck` and `npm run build` pass locally.
- [ ] ESP Save/Connect enable/disable states and simulation-pair creation work normally.
- [ ] Dark canvas `#4D4E61` and opaque sidebar, input, panel, selected, and semantic layers are legible.
- [ ] Sidebar brand and each navigation group title are visually separated from page links.
- [ ] Junction edge labels 1–4 are inside the card and leave all card data and drag handle accessible.
- [ ] Light mode and selected/toggled mint/teal styling remain usable; frontend build passes.
- [ ] Mocked Windows PowerShell worker/parent identity regression passes.
- [ ] System-Python Uvicorn child on port 8000 restarts through verified AiTL parent.
- [ ] Application startup and backend health/live smoke pass; unrelated processes remain untouched.
- [ ] Windows runner safely restarts project Uvicorn reload parent/worker on port 8000, without closing unrelated processes.
- [ ] Other Python services on port 8000 remain protected.
- [ ] Backend health, frontend launch and smoke pass.
- [ ] Junction Network regression asserts current mode text and primary-camera selector, not removed copy.
- [ ] Windows update/test/run continues past the prior Junction Network failure.
- [ ] Dark mode displays `#57FFED` accent; light mode uses accessible dark teal.
- [ ] Selected navigation, tabs, mode buttons, Crosswalks and Dataset rows show dots/bars/rings as applicable.
- [ ] Live AI checked filters and Junction edge selection have visible active styling.
- [ ] Keyboard focus, button hover, app startup and existing camera/junction behavior remain correct.
- [ ] Updated structure validator accepts the new semantic dark base token and rejects an invalid token.
- [ ] V0404 changed-tests startup proceeds beyond the previous structure failure.
- [ ] Shared semantic palette passes contrast validation; light/dark page styles share tokens.
- [ ] Buttons, input fields, panels, navigation selection and analytics/simulation tabs are usable.
- [ ] Simulation tabs support keyboard navigation; chart labels remain readable.
- [ ] Windows build and live smoke pass; prior functionality unchanged.
- [ ] Crosswalk static regression passes with mirrored-pair assertions.
- [ ] Both simulation profiles are saved and are vertically mirrored views of the same scene.
- [ ] Crosswalk labels 1–4, pair assignment, preview, region editor and save/restart are valid.
- [ ] Junction drag has no initial jump; edge controls do not overlay text.
- [ ] Legacy pages are hidden but remain reachable in code; new Zones page is blank.
- [ ] Dashboard, Camera Settings and Crosswalks have no test-ready labels; page titles are concise.
- [ ] Windows changed-tests startup, typecheck/build and live smoke pass; existing ESP and configuration remain intact.

## Prior acceptance history

- [ ] Camera Settings regression asserts both selected simulation and physical ESP preview isolation and passes.
- [ ] Windows changed-tests startup completes all selected regressions, frontend checks, backend health and live smoke.
- [ ] New Camera supports selecting and saving one simulation camera without IP; its preview and Crosswalk assignment work after restart.
- [ ] Junctions show 1–4 edge labels with no N/E/S/W visible; topology links persist selected endpoint numbers.
- [ ] Existing crosswalk-to-edge mappings and physical ESP stream controls remain intact.
- [ ] Camera Settings and Crosswalks page regressions pass without relying on adjacent entries in `CAMERA_POLL_PAGES`.
- [ ] Windows update/test/run completes, frontend opens and backend health/live smoke pass.
- [ ] V0324 junction-edge acceptance checks below still pass.


- [ ] All junction cards show clickable N/E/S/W edge labels, linked/selected styling and tooltips.
- [ ] Selecting an edge opens its crossing assignment in Junction Network inspector.
- [ ] The dropdown lists saved crosswalks, shows missing references and supports No crosswalk.
- [ ] One crossing cannot occupy more than one edge; backend rejects duplicate or malformed IDs.
- [ ] Older network JSON without `crosswalk_edges` loads as four empty edges; save/restart preserves mappings.
- [ ] Existing junction camera, simulation, drag, topology and traffic state behaviors remain unchanged.
- [ ] `python scripts/test_intersection_network.py` passes.
- [ ] `python scripts/test_junction_network_frontend_structure.py` passes.
- [ ] `python scripts/check_structure.py`, frontend typecheck/build and full Windows runner pass.
- [ ] Owner confirms PASS, otherwise `0_4_0` remains accepted baseline.


Security remediation preparation 21a: Preparation 21a (same candidate, no package or runtime changes): [0_5_65 CI 45621580527](https://github.com/henrywork059/AiTL/actions/runs/45621580527) passed the complete offline suite, including all four V0565 scheduler/agent tests, frontend regression, typecheck and build. Its non-blocking audit still reports two high-severity vulnerable packages and exit 1. Local npm registry DNS resolution failed; integrity metadata and regenerated lockfile cannot be guessed. A feature-branch-only, read-only Windows CI trial resolves Vite 8.3.8 and an exact source-map-js 1.2.2 override using npm, emits the generated manifests for inspection, verifies installed versions, tests frontend compatibility and runs a blocking high-severity audit. The trial never commits, publishes or changes the existing candidate's lockfile. Review the generated dependency diff and CI evidence before an atomic 0_5_66 remediation candidate; retain the current owner-accepted baseline. Update 22 remains blocked by security and real SUMO smoke.


Update 22a: Preparation 22a / S02 (same candidate; CI-only evaluation, not engine integration): [committed 0_5_66 CI 45644478903](https://github.com/henrywork059/AiTL/actions/runs/45644478903) passed full offline suite, frontend regressions, typecheck, production build and blocking npm audit (0 total, 0 high, 0 critical at audit time). Select Eclipse SUMO 1.28.0 for isolated Windows x64 trial, official PyPI wheel published 8 Oct 2026, SHA-256 c8c898237d0a98f7f87ae762195a62114baca7b54394a430a06bbfc166145aa8, no trusted-publishing provenance reported; upstream sources: https://sumo.dlr.de/docs/Downloads.php and https://pypi.org/project/eclipse-sumo/1.28.0/. Do not treat the checksum as proof of software safety. Feature-branch-only read-only CI installs the hash-pinned binary wheel without dependencies in a disposable runner (not PC requirements), verifies both executable versions, runs the existing two seeded smoke trials, then a separate diagnostic of the identical fixture. Diagnostic retains network, routes, trajectories, trip info, collision file and subprocess logs in temporary CI artifacts (14-day retention); requires the eight expected directed edges, pedestrian-accessible lane on each edge, a signalized center, generated crossings, all 12 expected person IDs observed on crossings and zero reported collisions. Report completed trip counts separately; not a calibrated safety test. Executed local Python 3.13.5 compile and three synthetic XML parser checks (valid, missing crossing observation, missing pedestrian lane); no actual SUMO run locally: neither executable installed and PyPI/GitHub DNS failed. CI-only script staged hash must match local 1504a0d14506e528c6fcb7b407a63bb371132cf9. Actual smoke, geometry/trace inspection, optional dependency review (including any future TraCI package) and owner PASS pending. No runtime, dependencies, signal or renderer changes; existing engine remains default. Update 22 is not delivered; no version increment for trial-only preparation.


## SUMO evaluation setup correction 22b

Correction 22b / S02 (same candidate 0_5_66; no production changes): [22a standard CI 45730286292](https://github.com/henrywork059/AiTL/actions/runs/45730286292) passed full regressions/build/blocking audit. [Pinned SUMO trial 45730286356](https://github.com/henrywork059/AiTL/actions/runs/45730286356), job 139610312735, downloaded and hash-verified the 158 MB eclipse-sumo 1.28.0 wheel and installed successfully; setup then failed because wheel metadata listed two sumo.exe paths (Scripts launcher and native site-packages/sumo/bin). The prior no-deps install also omitted the declared sumo-data dependency. No simulation or topology check ran, and no artifacts were produced. Correct workflow explicitly pins both wheels (sumo-data 1.28.0 Windows x64 SHA-256 48120c1b0174fe7af69a5711d936fc4d3b6d41f28e48326602d7d6d6b6efcc42, upstream https://pypi.org/project/sumo-data/1.28.0/; no trusted-publishing provenance), retains --require-hashes/--no-deps and read-only permissions, selects only metadata's native sumo/bin/sumo.exe alongside netconvert.exe, checks matching data version, explicitly probes native executable versions, and adds a discovery fixture test before installation. Local synthetic metadata unittest: 2/2 passed (dual location, missing binary and launcher-only rejection); both files compiled; no actual local SUMO run. Exact test source hashes ac0daa6049bf3438ab0f837193c893ca8bc804cf and 607d9cd21c6616bdaa165c091e1f266783005d5b. Corrective Windows trial pending; production dependency manifests, simulator and all control interfaces unchanged. Update 22 remains incomplete and shadow integration blocked until actual smoke, topology and proposed-dependency review.


## SUMO version verification correction 22c

Correction 22c / S02 (same candidate 0_5_66; CI-only): [22b standard CI 45732266973](https://github.com/henrywork059/AiTL/actions/runs/45732266973) completed successfully. [22b SUMO trial 45732267014](https://github.com/henrywork059/AiTL/actions/runs/45732267014), job 139616902352, passed discovery regression, strict hash-pinned installation of eclipse-sumo and sumo-data 1.28.0 and actual execution of native sumo.exe --version. The executable returned success and printed `Eclipse SUMO sumo 1.28.0`; the workflow incorrectly required the literal word Version. netconvert version probe, smoke runs and topology diagnostic were skipped, no evidence artifacts produced. Replace the brittle PowerShell pattern with a tested standard-library verifier that resolves the native directory from matching pinned distribution metadata, calls each exact executable path with --version and a 30-second timeout, requires successful exit and an exact tool-specific first-line banner for 1.28.0 (optional literal Version), and rejects wrong versions, suffixes, wrong tools and later-line matches. Hash and dependency pinning, read-only workflow and topology requirements unchanged. Executed four local unittest cases (including actual logged banner and synthetic netconvert banner, negative cases and prior discovery tests), all passed; both files compiled; staged blobs must match local hashes 71d584e9b765ce079fb528cc90bcfbb9745774d5 and 6db59fa467e641da1968c45dd8c5ed95defec8fd. No actual netconvert or simulation run locally; CI-only corrective trial pending. No production runtime or dependency changes; existing simulator remains default; Update 22 incomplete until smoke, topology and proposed-dependency review pass.


## FE00–FE11 owner acceptance

- [ ] Review the exact candidate's mandatory CI, including frontend typecheck/build, focused regressions, offline and seeded-network checks.
- [ ] Run the normal Windows runner and confirm live backend/frontend startup and existing smoke checks.
- [ ] At desktop and narrow widths, check all twelve workspaces, keyboard focus, map pan/zoom/rotation, selection, semantic detail, logical links and accessible fallback.
- [ ] Confirm physical and synthetic sources are labelled correctly. Disconnect or stall a source and confirm stale metrics, phases and frames are unavailable.
- [ ] Open and close junction inspection and Vision, verify camera source identity and overlays, and check resources release on leaving the workspace.
- [ ] Verify history filters, passage counts, completed waiting-time trends, decision records, export and empty or legacy data.
- [ ] Inspect saved evidence and technology descriptions. Confirm missing measurements remain unavailable.
- [ ] Edit and discard a network draft, validate and apply an authorized configuration, and verify saved settings survive navigation.
- [ ] Verify read-only engineering views, explicit diagnostic actions, safety warnings, and existing physical-output restrictions.
- [ ] Enter and exit Presentation View, check English and Traditional Chinese audience labels, and confirm the view changes no control state.
- [ ] Complete any separately authorized controlled-bench checks and record owner PASS. Browser or CI success alone does not establish hardware acceptance.
