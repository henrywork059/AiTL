"""Offline checks for conservative manifest command binding."""
from ci03_suite_manifest import step_blocks


def main():
    workflow = """jobs:
  native:
    steps:
      - uses: actions/checkout@v4
      - name: Example
        run: |
          echo fixture
      - name: Final
        run: python -c "print(1)"
"""
    parts = step_blocks(workflow)
    assert [p[0] for p in parts] == ["uses: actions/checkout@v4", "name: Example", "name: Final"]
    assert "echo fixture" in parts[1][1] and "print(1)" in parts[2][1]
    print("[PASS] CI03 per-suite exact workflow command boundaries")


if __name__ == "__main__":
    main()
