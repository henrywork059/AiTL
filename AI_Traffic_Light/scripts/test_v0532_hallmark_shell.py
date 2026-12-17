"""Hallmark shell regression: explicit simulation toggle with preserved navigation."""
from pathlib import Path
import re

SRC = Path(__file__).resolve().parents[1] / "apps" / "pc-studio" / "frontend" / "src"


def read(path: str) -> str:
    return (SRC / path).read_text(encoding="utf-8")


def main() -> None:
    shell = read("layout/AppShell.tsx")
    layout = read("styles/layout.css")
    base = read("styles/base.css")
    components = read("styles/components.css")
    app = read("App.tsx")
    status = read("components/AppStatusBar.tsx")

    assert "<strong>M.E.S.H.</strong>" in shell
    assert 'aria-pressed={showSimulationTools}' in shell
    assert 'onClick={onSimulationToolsToggle}' in shell
    assert "APP_VERSION_LABEL" in shell and 'className="mesh-header"' in shell
    assert "APP_VERSION_LABEL" in status
    assert 'aria-current={workspace === item.id ? "page" : undefined}' in shell
    assert 'aria-label="Application layers"' in shell and 'aria-label="Workspaces"' in shell
    assert 'aria-expanded={railOpen}' in shell
    assert "critical-status" in status and "Unavailable" in status
    assert "onSimulationToolsToggle={toggleSimulationTools}" in app
    assert 'if (showSimulationTools && activePage === "simulation_lab") setActivePage("dashboard");' in app
    assert "setShowSimulationTools((current) => !current);" in app
    assert ".mesh-header" in read("styles/meshWorkspace.css")
    assert ".mesh-rail:is(:hover, :focus-within)" in read("styles/meshWorkspace.css")
    assert "button:focus-visible" in base
    assert 'button[aria-pressed="true"]:not(.primary):not(.danger)' in components
    assert "@media (max-width: 600px)" in read("styles/meshWorkspace.css")

    print("[PASS] Simulation tools has a native labeled control with existing state and keyboard support")
    print("[PASS] Branding is informational; navigation, status and compact layout remain wired")


if __name__ == "__main__":
    main()
