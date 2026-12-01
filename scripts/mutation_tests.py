"""Mutation tests: deliberately broken implementations must FAIL the pipeline.

Each test monkey-patches one behaviour in the simulations, runs
``run.main()`` into a fresh temp directory, and asserts the pipeline
exits non-zero with the expected invariant/failure marker in its log. A
mutation that still exits 0 means the fail-closed wiring is broken, and
this script exits non-zero.

Mutations (each targets one of the repaired checks):
  1. quorum_wrong -- Aave Level 1 quorum is off by one (320,001), so the
     cost recomputation disagrees with the pinned table. Must trip the
     aave/quorum invariant.
  2. dcomp_multiple_wrong -- the dCOMP vote count is changed so the
     quorum multiple is no longer 4.5513625. Must trip the
     compound/quorum invariant.
  3. arb_clamp_broken -- the Arbitrum quorum clamp returns the raw
     (unclamped) value, so the floor/cap boundary checks fail. Must trip
     the arbitrum/quorum invariants.
  4. timeline_wrong -- Compound's timelock is lengthened by one day, so
     the 2+3+2 == 7 day path sum fails. Must trip the
     compound/censorship and compound/amendment invariants.
  5. steward_compounding_wrong -- the GHO steward per-update cap bound
     is halved (+100% -> +50%), so the 7-day compound multiple is no
     longer 128x. Must trip the aave/emergency invariant.

Usage: python3 scripts/mutation_tests.py   (run from the pack directory)
Writes nothing into the pack; every run goes to a temp dir that is
removed afterwards. Exit 0 iff every mutation is detected (non-zero
pipeline exit with the expected marker); exit 1 otherwise.
"""

from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
from pathlib import Path

# Never write interpreter bytecode into the pack, including when this
# script is run standalone (run_all.sh also exports PYTHONDONTWRITEBYTECODE).
sys.dont_write_bytecode = True

PACK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACK / "model"))
sys.path.insert(0, str(PACK))

import run as runner  # noqa: E402
from model import parameters as P  # noqa: E402
from model import simulations as S  # noqa: E402


def _run_main_mutated() -> tuple[int, str]:
    """Run run.main() into a fresh temp dir; return (exit code, log)."""
    tmp = tempfile.mkdtemp(prefix="gov-attack-surface-mutation.")
    try:
        old_argv = sys.argv
        sys.argv = ["run.py", tmp]
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc = runner.main(sys.argv)
        except BaseException as exc:  # noqa: BLE001 - a crashing run is also a detection
            # The runner may raise (e.g. a cost-table assert) instead of
            # returning 1; either way the pipeline did not pass. The FAIL
            # markers printed before the crash stay in the log.
            buf.write(f"\nMUTATION RUN RAISED: {type(exc).__name__}: {exc}\n")
            rc = 1
        finally:
            sys.argv = old_argv
        return rc, buf.getvalue()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _test_quorum_wrong() -> tuple[int, str]:
    """Aave Level 1 quorum off by one (320,001)."""
    orig = P.AAVE["l1_quorum"]
    P.AAVE["l1_quorum"] = 320_001
    try:
        return _run_main_mutated()
    finally:
        P.AAVE["l1_quorum"] = orig


def _test_dcomp_multiple_wrong() -> tuple[int, str]:
    """dCOMP vote count changed so the quorum multiple is wrong."""
    orig = P.COMPOUND["dcomp_votes"]
    P.COMPOUND["dcomp_votes"] = 1_820_000
    try:
        return _run_main_mutated()
    finally:
        P.COMPOUND["dcomp_votes"] = orig


def _test_arb_clamp_broken() -> tuple[int, str]:
    """Arbitrum quorum clamp returns the raw value (no floor/cap)."""
    orig = S.arb_quorum

    def broken(delegated: int, kind: str = "core") -> int:
        if kind == "core":
            return int(P.ARBITRUM["core_quorum_pct"] * delegated)
        return int(P.ARBITRUM["treasury_quorum_pct"] * delegated)

    S.arb_quorum = broken
    try:
        return _run_main_mutated()
    finally:
        S.arb_quorum = orig


def _test_timeline_wrong() -> tuple[int, str]:
    """Compound timelock lengthened by one day (2 -> 3)."""
    orig = P.COMPOUND["timelock_delay_days"]
    P.COMPOUND["timelock_delay_days"] = 3
    try:
        return _run_main_mutated()
    finally:
        P.COMPOUND["timelock_delay_days"] = orig


def _test_steward_compounding_wrong() -> tuple[int, str]:
    """GHO steward per-update cap bound halved (+100% -> +50%)."""
    orig = P.AAVE["gho_borrow_supply_cap_per_update_pct"]
    P.AAVE["gho_borrow_supply_cap_per_update_pct"] = 50
    try:
        return _run_main_mutated()
    finally:
        P.AAVE["gho_borrow_supply_cap_per_update_pct"] = orig


TESTS = [
    ("quorum_wrong", _test_quorum_wrong, "aave/quorum"),
    ("dcomp_multiple_wrong", _test_dcomp_multiple_wrong, "compound/quorum"),
    ("arb_clamp_broken", _test_arb_clamp_broken, "arbitrum/quorum"),
    ("timeline_wrong", _test_timeline_wrong, "compound/censorship"),
    ("steward_compounding_wrong", _test_steward_compounding_wrong, "aave/emergency"),
]


def main() -> int:
    print("=== mutation tests: broken implementations must FAIL ===")
    failures = 0
    for name, fn, marker in TESTS:
        rc, log = fn()
        detected = rc != 0 and f"FAIL {marker}" in log
        status = "DETECTED" if detected else "MISSED"
        print(f"  {name}: exit={rc} marker={'yes' if f'FAIL {marker}' in log else 'no'} -> {status}")
        if not detected:
            failures += 1
            print(f"    log tail:\n{log[-1500:]}")
    if failures:
        print(f"RESULT: {failures} mutation(s) NOT detected -- pipeline is not fail-closed")
        return 1
    print("RESULT: all 5 mutations detected (pipeline exit 1 each)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
