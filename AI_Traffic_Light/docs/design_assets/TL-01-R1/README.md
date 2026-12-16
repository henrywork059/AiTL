# TL-01-R1 — M.E.S.H. traffic signal model

**Status:** owner-approved visual design and interactive preview (15 December 2026); standalone design asset, not integrated into PC Studio. The owner approved the corrected WebGL preview. This is not approval of physical deployment or signal-control behaviour.

## Files

- [preview.html](preview.html): self-contained local browser viewer, WebGL depth testing, orbit, zoom, front/side/rear/top views, individual model and lamp appearance controls. Open the downloaded file locally; GitHub's file preview does not run JavaScript.
- [build.py](build.py): procedural GLB mesh generator, matching the design parameters. Exports vehicle_signal.glb and pedestrian_signal.glb to a specified output directory. Python dependencies: numpy, trimesh. Generated binaries are not tracked.

```powershell
python -m pip install numpy trimesh
python build.py --output-dir "$env:TEMP/mesh-tl01"
```

The preview procedurally reconstructs the geometry; it is not a GLB loader. The source generator preserves the original mesh parameters; the original GLB binary files are not checked in. No PC Studio dependency or runtime changes are needed.

## Geometry contract

Y up, +Z forward, pole foot at Y=0; dimensions in metres. Model dimensions are nominal visual assumptions, not certified installation dimensions.

| Parameter | Vehicle | Pedestrian |
|---|---:|---:|
| Pole height excluding cap | 3.45 | 2.80 |
| Pole diameter | 0.13 | 0.13 |
| Pole sides | 16 | 16 |
| Head centre Y | 2.94 | 2.39 |
| Head width | 0.31 | 0.37 |
| Head height | 0.99 | 0.74 |
| Lens diameter | 0.206 | 0.29 |
| Aspect centre spacing | 0.315 | 0.362 |
| Visor projection | 0.15 | 0.145 |
| Visor arc | 210 degrees | 210 degrees |
| Visor segments | 12 | 12 |

Vehicle: vertical red/amber/green, recessed circular lenses, matte black head, contrast backboard, upper/lower brackets. Pedestrian: red standing figure and green walking figure, black housing, two visors and yellow tactile unit at approximately 1.08 m. Nominal colors: pole #777e80, housing #252a2c, illuminated red #ff373f, amber #ffb326, green #28ed83. Both models use independent named aspect meshes (aspect_red, aspect_amber, aspect_green; pedestrian symbol head/strokes under corresponding aspect prefixes). Original design generator checks exported scene mesh count, finite bounds and ground anchor; the source here also checks closed mesh winding.

## R1 rendering decision

Replace the initial painter-style polygon sorting with a per-pixel depth buffer, triangulated geometry, aspect-correct orthographic projection, antialias request, reusable GPU buffers and double-sided shading. Keep independent visual lamp controls, reset, orbit, auto-rotation and zoom. Controls illustrate lamp appearance only, not legal signal phases or traffic control. Future runtime integration must consume existing authoritative simulation indications, including stale/unknown status, without introducing a second controller or any physical signal actuation. Never infer a safe movement from an illuminated preview.

## Evidence and limits

Owner approved the interactive R1 preview; this standalone copy is a source archive of the approved design and equivalent renderer. Browser execution of this archived copy and GLB generation should be checked locally before integrating. No runtime regression or hardware qualification is claimed. No version promotion or passed-baseline change.

## Runtime integration status (0_6_10 candidate)

Recovered from historical commit `f9ec1ef75483becac0a9142aa17ff6e60b724735`. Ordinary Three.js RoadRenderer now uses the equivalent procedural factory `apps/pc-studio/frontend/src/components/signalMeshes.ts`; no runtime GLB load or Python dependencies. The standalone archive and its original historical approval remain intact. Native signal placement is not yet qualified; no physical output or owner PASS.
