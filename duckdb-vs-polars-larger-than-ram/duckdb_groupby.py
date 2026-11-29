import duckdb

con = duckdb.connect()
routes_by_hour = con.sql("""
    SELECT PULocationID, DOLocationID,
           date_trunc('hour', tpep_pickup_datetime) AS pickup_hour,
           count(*) AS trips, avg(fare_amount) AS avg_fare
    FROM '/data/yellow_tripdata_2024-*.parquet'
    GROUP BY ALL
""").to_arrow_table()
print(routes_by_hour.num_rows)
