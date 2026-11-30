#!/usr/bin/env bash
# Run one script under a memory limit and print how much it spilled to disk.
# usage: ./spill.sh <memory, e.g. 3g> <script, e.g. duckdb_join.py>
set -uo pipefail
mem=$1; script=$2
out=$(docker run --rm --memory "$mem" --memory-swap "$mem" --cpus 8 \
  -e POLARS_OOC_LOG_METRICS=1 \
  -v "$PWD/data:/data:ro" -v "$PWD:/scripts:ro" -v /work ooc-bench \
  python /scripts/measure_spill.py "/scripts/$script" 2>&1)
status=$?
if [ "$status" -eq 137 ]; then
  echo "$mem $script: killed"
elif [[ "$script" == duckdb_* ]]; then
  echo "$out" | awk -v m="$mem" -v s="$script" '/^DUCKDB_SPILL_MB/ {print m, s ": spilled", $2, "MB"}'
else
  echo "$out" | grep -o 'written=[0-9.]*' | cut -d= -f2 \
    | awk -v m="$mem" -v s="$script" '{t += $1} END {printf "%s %s: spilled %.0f MB\n", m, s, t}'
fi
