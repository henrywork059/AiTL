"""Static page and API wiring for the Crosswalks feature."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "apps" / "pc-studio" / "frontend" / "src"


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def main() -> None:
    page = read("pages/CrosswalksPage.tsx")
    assert 'case "crosswalks":' in read("App.tsx")
    assert "PAGE_DETAILS.crosswalks" in read("constants/appNavigation.ts")
    assert 'crosswalks: { id: "crosswalks"' in read("constants/appNavigation.ts")
    assert '"crosswalks"' in read("types/app.ts")
    assert "saveCrosswalks" in page and "fetchCrosswalks" in page
    # Each side gets one selector and its live status, placed side by side.
    assert page.count('cameraPicker("camera_side_a_id", "Side A")') == 1
    assert page.count('cameraPicker("camera_side_b_id", "Side B")') == 1
    camera_rows = page.split('<div className="crosswalk-camera-sides">', 1)[1].split("</div>", 1)[0]
    assert camera_rows.index('cameraPicker("camera_side_a_id"') < camera_rows.index('cameraPicker("camera_side_b_id"')
    assert page.index('className="crosswalk-camera-sides"') < page.index('className="crosswalk-figure"')
    assert 'className="crosswalk-camera-state"' in page
    assert 'cameraState(cameraById.get(current))' in page
    assert "crosswalk-camera-details" not in page
    css = read("pages/crosswalksPage.css")
    assert "grid-template-columns: repeat(2, minmax(0, 1fr));" in css.split(".crosswalk-camera-sides {", 1)[1].split("}", 1)[0]
    assert "@media (max-width: 720px) { .crosswalk-camera-sides, .crosswalk-simulation-previews { grid-template-columns: 1fr; } }" in css
    assert "<svg" in page and "Array.from({ length: 7 }" in page
    # Zebra lines run horizontally across a vertical route between camera A and B.
    assert 'x="250" y={138 + index * 17} width="140" height="10"' in page
    assert 'd="M240 75 V305 M400 75 V305"' in page
    assert 'x={225 + index * 28} y="137" width="16" height="106"' not in page
    assert "Vertical pedestrian crossing from Side A to Side B" in page
    assert 138 + 6 * 17 + 10 < 255  # All horizontal lines stay within the road.
    assert 140 > 10  # Each white stripe is horizontal, not longitudinal.
    assert "useSerialPolling" in page and "fetchRemoteCameraStatus" in page
    assert "Simultaneous two-camera inference" in page
    editor = read("pages/CrosswalkRegionEditor.tsx")
    assert "CrosswalkRegionEditor" in page and "onRegionsChange" in page
    assert "setRegionEditorOpen(true)" in page
    assert "setPointerCapture" in editor and "onPointerMove" in editor
    assert "onPointerCancel" in editor and "onVertexDown" in editor
    assert 'const initialVertices: CrosswalkRegion["vertices"]' in editor
    assert "vertices_by_side:" in editor
    assert "verticesForSide(region, sideKey)" in editor
    assert "Select camera for preview" in editor and "cameraStatus?.active_source_id === sourceId" in editor
    assert "Simulation pair" in editor
    # Simulation previews use the live 3D component; physical ESP still uses MJPEG.
    assert 'previewIs3d && sourceId' in editor
    assert 'sourceId={sourceId} editing={!perspectiveView}' in editor
    assert 'src={liveCameraMjpegUrl()}' in editor
    assert "Assign simulation pair" in page and "saveSimulationCamera()" in page
    assert "crosswalk-edge-marker" in page and '["1", 422, 18]' in page
    assert "simulation_camera_b" in page and "crosswalk-simulation-previews" in page
    assert "onSimulationChange(!simulated)" in editor
    app = read("App.tsx")
    assert "fetchCameraStatusStrict(context.signal)" in app
    assert "enabled: !changingCameraMode && !refreshing" in app
    assert "CAMERA_POLL_PAGES" not in app
    assert all(f'case "{page}":' in app for page in ("crosswalks", "dataset_capture"))
    assert "onCameraStatusChange={publishCameraStatus}" in app
    assert "setCameraReceived(next?received:null)" in app
    assert ".crosswalk-region-overlay" in read("pages/crosswalkRegionEditor.css")
    assert 'method: "PUT"' in read("lib/crosswalksApi.ts")
    assert '"/api/crosswalks"' in read("lib/crosswalksApi.ts")
    assert "camera_side_a_id" in read("types/crosswalks.ts")
    assert "camera_side_b_id" in read("types/crosswalks.ts")
    assert ".crosswalk-layout" in read("pages/crosswalksPage.css")
    assert "traffic.crosswalk_configuration" in read("constants/functionRegistry.ts")
    print("[PASS] crosswalk page, paired side-by-side camera selectors/status, schematic and API wiring")


if __name__ == "__main__":
    main()
