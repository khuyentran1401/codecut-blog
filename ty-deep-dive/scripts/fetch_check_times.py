"""Pull command-line check times for three projects from Astral's ty BENCHMARKS.md into data/check_times.csv."""

import csv
import re
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/astral-sh/ty/main/BENCHMARKS.md"
PROJECTS = ["black", "pandas", "sympy", "pytorch", "homeassistant"]
OUT = Path(__file__).resolve().parents[1] / "data" / "check_times.csv"
UNITS = {"ms": 0.001, "s": 1.0}


def main() -> None:
    text = urllib.request.urlopen(URL, timeout=60).read().decode()
    cli = text.split("## CLI")[1].split("\n## ")[0]
    rows = []
    for project in PROJECTS:
        block = cli.split(f"\n{project}\n")[1].split("\n---")[0]
        for name, value, unit in re.findall(r"Benchmark \d+: (\S+)\n\s+Time \(mean ± σ\):\s+([\d.]+) (ms|s)", block):
            if name != "Zuban":
                rows.append((project, name, round(float(value) * UNITS[unit], 3)))
    with OUT.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["project", "checker", "seconds"])
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
