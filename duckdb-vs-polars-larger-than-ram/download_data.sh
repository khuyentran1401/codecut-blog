#!/usr/bin/env bash
# Download Jan to Oct 2024 NYC yellow taxi trips into data/
set -euo pipefail
mkdir -p data
base=https://d37ci6vzurychx.cloudfront.net/trip-data
for month in 01 02 03 04 05 06 07 08 09 10; do
  curl -sSfo "data/yellow_tripdata_2024-${month}.parquet" "${base}/yellow_tripdata_2024-${month}.parquet"
done
