#!/bin/bash
# Benchmark wrapper with trajectory tracking.
# Usage: bash task/.../scripts/bench.sh [label]
set -eo pipefail
cd "$(dirname "$0")/.."

LABEL="${1:-}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

set +e
{{BENCH_COMMAND}}
BENCH_EXIT=$?
set -e

if [ -n "$LABEL" ]; then
    TRAJ_DIR="trajectory/${TIMESTAMP}_${LABEL}"
else
    TRAJ_DIR="trajectory/${TIMESTAMP}"
fi

mkdir -p "$TRAJ_DIR"

if [ -d solution ]; then
    cp -r solution/* "$TRAJ_DIR/" 2>/dev/null || true
fi

find . -maxdepth 1 -type f -name "_bench_*" -exec mv {} "$TRAJ_DIR/" \;
echo "Trajectory saved to: $TRAJ_DIR"

exit $BENCH_EXIT
