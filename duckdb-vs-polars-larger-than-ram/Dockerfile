FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends time \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir duckdb==2.0.0 polars==2.2.0 pyarrow
WORKDIR /work
