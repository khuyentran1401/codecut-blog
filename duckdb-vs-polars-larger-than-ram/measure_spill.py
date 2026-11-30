"""Run a query script and report the peak size of DuckDB's .tmp spill folder.

usage: python measure_spill.py <script>
DuckDB spills to .tmp in the working directory. Polars reports its own spill
through POLARS_OOC_LOG_METRICS, which spill.sh reads.
"""

import os
import runpy
import sys
import threading
import time

peak_bytes = 0
finished = False


def folder_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass  # DuckDB may delete a file between listing and sizing
    return total


def watch_spill_folder():
    global peak_bytes
    while not finished:
        peak_bytes = max(peak_bytes, folder_size(".tmp"))
        time.sleep(0.01)


watcher = threading.Thread(target=watch_spill_folder)
watcher.start()
runpy.run_path(sys.argv[1], run_name="__main__")
finished = True
watcher.join()
print(f"DUCKDB_SPILL_MB {peak_bytes / 1e6:.0f}")
