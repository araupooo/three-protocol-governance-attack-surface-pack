#!/bin/bash
# Run the full governance attack-surface pipeline end to end:
#   simulations (12 scenarios, 4 attack classes x 3 protocols) ->
#   unedited log saved to outputs/simulation.log -> regenerate both
#   SHA-256 manifests -> verify both manifests -> mutation tests
#   (deliberately broken implementations must FAIL).
# Usage: bash scripts/run_all.sh   (run from the pack directory)
# Exit code is non-zero if any step fails. The runner itself exits
# non-zero on any invariant failure (fail closed: a passing exit means
# the invariants passed, not merely that the runner ran), and this
# script fails fast on that exit code instead of announcing success.
#
# The whole run is also written to outputs/run_all_console.txt (excluded
# from both manifests -- it contains the run's own output) and printed to
# the terminal. The transcript is produced by piping main() through tee
# (not by exec + process substitution, which can hang the shell at exit
# waiting for the tee process).
#
# Determinism note: every generated file is deterministic (no timestamps,
# no randomness, no absolute paths in output; PYTHONHASHSEED=0 below and
# sorted iteration everywhere), so the manifests verify both before and
# after a run.
set -euo pipefail

# Never write interpreter bytecode into the repo; fix hash seed so
# output does not depend on interpreter hash randomisation.
export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED=0

PACK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PACK"

main() {
    echo "=== three-protocol governance attack-surface pack ==="
    echo "pack: . (relative path; absolute paths are never printed)"
    echo "python: $(python3 --version)"
    echo ""

    echo "--- 1. run the simulations (unedited log -> outputs/simulation.log) ---"
    # Fail fast on the runner's exit code: it exits non-zero on any
    # invariant failure. Capture it explicitly (set -e would otherwise
    # abort before the log is printed).
    set +e
    PYTHONHASHSEED=0 python3 model/run.py outputs > outputs/simulation.log 2>&1
    RUNNER_EXIT=$?
    set -e
    echo "runner exit code: $RUNNER_EXIT"
    cat outputs/simulation.log
    if [ "$RUNNER_EXIT" -ne 0 ]; then
        echo "simulations FAILED (exit $RUNNER_EXIT); failing fast --"
        echo "no manifests regenerated, no success announced"
        return 1
    fi
    echo ""

    echo "--- 2. regenerate both manifests ---"
    bash "$PACK/scripts/make_manifests.sh"
    echo ""

    echo "--- 3. verify digests (root manifest + per-outputs manifest) ---"
    bash "$PACK/scripts/verify_digests.sh"
    echo ""

    echo "--- 4. mutation tests (broken implementations must FAIL) ---"
    PYTHONHASHSEED=0 python3 "$PACK/scripts/mutation_tests.py"
    echo ""
    echo "=== run_all.sh: ALL STEPS PASSED ==="
}

main "$@" 2>&1 | tee outputs/run_all_console.txt
