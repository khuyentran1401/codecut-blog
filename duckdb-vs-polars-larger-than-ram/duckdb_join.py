import duckdb

con = duckdb.connect()
tips_by_zone = con.sql("""
    SELECT r.PULocationID, avg(p.tip_amount) AS avg_tip
    FROM '/data/rides.parquet' r
    JOIN '/data/payments.parquet' p USING (trip_id)
    GROUP BY ALL
""").to_arrow_table()
print(tips_by_zone.num_rows)
