"""Exhaustively verify the blocking aggregate's finite result matrix."""
from itertools import product
from ci02_parallel_gate import qualifies

def main():
    states = ("success", "failure", "cancelled", "skipped", "", "unknown")
    events = ("push", "pull_request", "workflow_dispatch", "")
    allowed = {("push", "success", "success"),
               ("pull_request", "success", "skipped")}
    cases = list(product(events, states, states))
    actual = {case for case in cases if qualifies(*case)}
    assert actual == allowed, actual ^ allowed
    print(f"[PASS] {len(cases)} aggregate result combinations; only two accepted")
if __name__ == "__main__":
    main()
