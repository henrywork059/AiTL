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

    assert "<h1>M.E.S.H.</h1>" in shell
    assert 'className="simulation-tools-toggle"' in shell
    assert 'aria-pressed={showSimulationTools}' in shell
    assert 'onClick={onSimulationToolsToggle}' in shell
    assert "APP_VERSION_LABEL" in shell and 'className="workspace-context"' in shell
    assert "APP_VERSION_LABEL" in status
    assert "<p>{page.description}</p>" not in shell
    assert 'aria-current={activePage === navPage.id ? "page" : undefined}' in shell
    assert 'aria-label="PC Studio groups"' in shell and 'aria-label="PC Studio pages"' in shell
    assert 'aria-expanded={primaryOpen}' in shell and 'aria-expanded={secondaryOpen}' in shell
    assert "critical-status" in status and "Unavailable" in status

    assert "onSimulationToolsToggle={toggleSimulationTools}" in app
    assert 'if (showSimulationTools && activePage === "simulation_lab") setActivePage("dashboard");' in app
    assert "setShowSimulationTools((current) => !current);" in app
    button = re.search(r"\.simulation-tools-toggle\s*\{([^{}]+)\}", layout)
    assert button and "width: 100%;" in button.group(1)
    assert "margin-top: var(--space-3);" in button.group(1)
    brand_style = re.search(r"\.brand-block\s*\{([^{}]+)\}", layout)
    assert brand_style and "cursor: pointer;" not in brand_style.group(1)
    assert ".brand-block:hover" not in layout
    assert "button:focus-visible" in base
    assert 'button[aria-pressed="true"]:not(.primary):not(.danger)' in components
    assert "@media (max-width: 760px)" in layout

    print("[PASS] Simulation tools has a native labeled control with existing state and keyboard support")
    print("[PASS] Branding is informational; navigation, status and compact layout remain wired")


if __name__ == "__main__":
    main()
