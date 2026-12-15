# 0_6_7 — Default native simulation preview candidate

Candidate `0_6_7`; previous version `0_6_6`; passed baseline `0_6_5`; owner PASS pending. Main only.

Owner requested the default simulation change on 15 December 2026. Starting main HEAD `75823f7b8c75bf2559f4f1ef6818bf9da5dd2846`.

## Scope

Camera Sources opens the existing isolated native evaluation workspace when simulation tools are visible. Native SUMO (1.28.0) and the midblock scenario are already the workspace defaults; its initial renderer is now Three.js. The owner still explicitly starts and plays the protected evaluation; no automatic reset or ownership takeover. Other native evaluation workspaces, ordinary camera settings, editor/overlay source planes, synthetic provenance, APIs, legacy camera/AI/control authority and safety gates are unchanged. Python remains available via Return to selected camera; native 2D remains a WebGL fallback. This is a display/workspace default, not production simulator replacement. Full S04 migration remains blocked by detector/coordinate/wait/resource/owner gates. Physical actuation remains prohibited.

## Corrective regression

Previous exact main standard CI [49443517271](https://github.com/henrywork059/AiTL/actions/runs/49443517271) and renderer CI [49443517258](https://github.com/henrywork059/AiTL/actions/runs/49443517258) failed at the generated asset equality check: Windows checkout had CRLF while exporter generated LF. Normalize CRLF only for the verification read; preserve exact content and source geometry, no changes to generated mesh bytes. Executed the original generator from exact GitHub sources in a JS harness: all eight assets matched, LF and CRLF accepted, modified content rejected. Added source-structure default assertions and a camera-workspace browser fixture assertion for initial native 3D before existing SVG mirror/ownership tests. Actual TypeScript build, browser and Windows runner not executed in the connector environment; exact CI pending.

## Acceptance

1. Enable simulation tools and open Camera Sources. The isolated native workspace must appear first, with SUMO selected and midblock geometry. Start evaluation, then Play evaluation. The first valid scene should render in native Three.js without selecting Native 3D.
2. Verify A/B/C/D, pause/resume, reset, Native 2D, model geometry, and lease release on exit. If SUMO is unavailable, the existing native status and Return to selected camera provide an explicit Python fallback. WebGL failure retains native 2D fallback.
3. Return to selected camera; verify legacy simulation start/stop, Three.js preview, camera settings, saved regions, AI source, and physical camera selection remain unchanged. No automatic engine/session takeover, production migration, detector changes, or physical output.
4. Verify the full regression runner, exact candidate CI/browser trial and manual Windows/resource checks before owner PASS.
