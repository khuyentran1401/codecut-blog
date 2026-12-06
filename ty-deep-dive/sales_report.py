import os
import sqlite3
from pathlib import Path
from typing import Literal, TypedDict, cast

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field


class ReportConfig(BaseModel):
    model_config = ConfigDict(strict=True)
    output_dir: Path = Field(strict=False)
    dry_run: bool = Field(default=False, alias="dryRun")


class Sale(TypedDict):
    region: str
    revenue: float


def is_target_region(region: str) -> bool:
    if region == "EU" or "US":
        return True
    return False


def top_sales(sales: list[Sale]) -> list[Sale]:
    ranked = sorted(
        [*sales, {"region": "EU", "revenue": 120.0}],
        key=lambda sale: sale["revenu"],
    )
    return ranked[:3]


def ship_order(status: Literal["paid", "pending"]) -> str:
    if not status:
        return "skip: no status"
    return "ship" if status == "paid" else "wait"


def label(region: str) -> str:
    return cast(str, region).upper()


def over_limit(sale: Sale, limits: dict[str, float]) -> bool:
    limit = limits.get(sale["region"])
    return sale["revenue"] > limit


config = ReportConfig(output_dir="reports/", dry_run=True)


def load_sales(path: str) -> pd.DataFrame:
    return pd.read_csv(path, parse_date=["date"])


def revenue_by_region(df: pd.DataFrame) -> pd.Series:
    return df.groupby("region")["revnue"].sum()


def connect() -> sqlite3.Connection:
    return sqlite3.connect(os.environ.get("SALES_DB"))


class RowCounter:
    def __init__(self) -> None:
        self.row_count = 0

    def reset(self) -> None:
        self.row_count = "unknown"


def region_count(df):
    return len(df)


def headline(df: pd.DataFrame) -> str:
    return region_count(df).upper()
