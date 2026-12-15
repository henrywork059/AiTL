# 0_6_8 — Default detailed simulation camera candidate

Candidate `0_6_8`; previous version `0_6_7`; passed baseline `0_6_5`; owner PASS pending. Main only.

Starting main HEAD `010276b1757a7ddd6c7eacd0b6a9025212010cee`. Owner requested immediate correction after proposed 0_6_8 plan; screenshot showed old CSS vehicles and the Three.js preview button. Previous exact candidate standard and renderer CI both passed; those results do not qualify this change.

## Root cause and scope

`SimulationCamera3D` initialized the renderer preference to false; the 0_6_7 change covered only the isolated native camera workspace. Native camera shadow likewise initially used SVG. Set the compatible ordinary camera and native shadow defaults to Three.js; do not overwrite the saved-in-component renderer preference when entering/exiting native. Indicate legacy fallback in the ordinary camera hint. Preserve explicit manual fallback and all existing geometry, source-coordinate editing, visible overlay, unsupported snapshot and context loss guards. Existing standalone lab diagnostic default unchanged.

The existing eight vehicle assets are reused unchanged. The inspected repository design directory contains vehicle assets, not verified separately approved human/signal/device assets; the existing procedural pedestrian/signal visuals remain, and new device placement is outside this focused correction. No backend changes, movement changes, detector labels, migration, new dependencies, or physical output.

## Regression and evidence

Updated the existing integration browser trial to require automatic ordinary and native shadow WebGL mounting, explicit native 2D diagnostic fallback, existing editor/overlay, context loss/retry and manual rollback checks, and restored detailed camera after exiting native. Source-level replacement and release bundle consistency checked before publication; real browser/TypeScript/build/Windows run not executed in connector environment. Exact CI and manual acceptance pending.

## Acceptance

1. Enable simulation mode and open the ordinary Camera A preview shown in the owner screenshot. Wait for a valid scene; the detailed Three.js vehicle meshes must render automatically and the control must read Legacy view, not Three.js preview.
2. Check A/B/C/D, source changes, orbit, top/zoom/reset, pause/resume and vehicle identity. Explicit legacy selection remains available; leaving native preview restores the previous camera renderer preference.
3. Native camera shadow and isolated Camera Sources evaluation default to native Three.js; standalone diagnostic lab retains its existing default. Verify native 2D, context-loss/retry, editor/overlay fallback, and return to Three.js when compatible.
4. No change to camera/AI source authority, region coordinates, controller, safety, observation semantics, or physical output. Run exact candidate CI and the normal Windows runner; owner PASS required.
