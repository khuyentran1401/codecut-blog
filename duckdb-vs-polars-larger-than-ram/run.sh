#!/usr/bin/env bash
# Run one script 3 times under a memory limit and print time and peak memory.
# usage: ./run.sh <memory, e.g. 2g> <script, e.g. polars_join.py>
set -uo pipefail
mem=$1; script=$2
for i in 1 2 3; do
  out=$(docker run --rm --memory "$mem" --memory-swap "$mem" --cpus 8 \
    -v "$PWD/data:/data:ro" -v "$PWD:/scripts:ro" -v /work ooc-bench \
    /usr/bin/time -f "TIME %e %M" python "/scripts/$script" 2>&1)
  if echo "$out" | grep -q "signal 9"; then
    echo "$mem $script run $i: killed"
  else
    echo "$out" | awk -v m="$mem" -v s="$script" -v i="$i" \
      '/^TIME/ {printf "%s %s run %s: %.2f s, %d MB\n", m, s, i, $2, $3/1024}'
  fi
done
