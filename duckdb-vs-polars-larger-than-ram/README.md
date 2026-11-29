# DuckDB 2.0 vs Polars 2.2 on Limited Memory

Runs the same group-by and join in DuckDB 2.0 and Polars 2.2 under Docker memory limits, and records whether each one finishes, how long it takes, and its peak memory.

## Files

```text
duckdb-vs-polars-larger-than-ram/
├── Dockerfile            # Python 3.12 with duckdb 2.0.0, polars 2.2.0, pyarrow
├── download_data.sh      # NYC taxi trips, Jan to Oct 2024 (33.9M rows)
├── make_trip_tables.py   # builds the 100M-row rides and payments tables
├── duckdb_groupby.py     # group-by in DuckDB
├── polars_groupby.py     # group-by in Polars
├── duckdb_join.py        # join in DuckDB
├── polars_join.py        # join in Polars
└── run.sh                # runs one script 3 times under a memory limit
```

## Setup

Install Docker, then download the data and build the join tables (about 2.3 GB on disk):

```bash
./download_data.sh
pip install polars==2.2.0
python make_trip_tables.py
docker build -t ooc-bench .
```

## Run

Pass a memory limit and a script:

```bash
./run.sh 2g polars_join.py
./run.sh 2g duckdb_join.py
```

```text
2g polars_join.py run 1: killed
2g duckdb_join.py run 1: 4.30 s, 1862 MB
```

To repeat the article's tables, run every script at `6g`, `4g`, `2g` and `1g`:

```bash
for mem in 6g 4g 2g 1g; do
  for script in duckdb_groupby.py polars_groupby.py duckdb_join.py polars_join.py; do
    ./run.sh "$mem" "$script"
  done
done
```

`run.sh` sets `--memory-swap` equal to `--memory`, so a process that runs out of memory is killed rather than swapping. Times vary between runs, especially on macOS, where Docker reads the data through a file share.
