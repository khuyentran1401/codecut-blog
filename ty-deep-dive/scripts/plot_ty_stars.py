"""Plot ty's GitHub star history from data/ty-stars.csv (exported from star-history.com)."""

import csv
import sys
from datetime import date
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

OUT = ROOT.parents[1] / "articles/images/ty-vs-mypy-pyright-pyrefly/ty-star-history.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader((ROOT / "data" / "ty-stars.csv").open()))
dates = [date.fromisoformat(r["Date"]) for r in rows]
stars = [int(r["Stars"]) for r in rows]
by_date = dict(zip(dates, stars))

first_month = by_date[date(2025, 6, 1)]
release = by_date[date(2026, 12, 1)]
latest = stars[-1]
print(f"2025-06-01: {first_month}  2026-12-01: {release}  latest: {latest}  first-month share: {first_month / latest:.0%}")

theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(7.4, 3.9))
ax.plot(dates, stars, color=theme.color(0), linewidth=2.2)
ax.set_title("Nearly half of ty's GitHub stars came in its first month", pad=16)
ax.set_ylim(0, 23000)
ax.yaxis.set_major_formatter(lambda value, _: f"{value / 1000:.0f}k" if value else "0")
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

for when, count, text, offset in [
    (date(2025, 6, 1), first_month, f"{first_month:,} stars\nafter one month", (40, -60)),
    (date(2026, 12, 1), release, f"1.0 release\n{release:,} stars", (-120, -70)),
]:
    ax.scatter([when], [count], color=theme.color(0), zorder=3, s=28)
    ax.annotate(text, (when, count), xytext=offset, textcoords="offset points",
                color=theme.ink, fontfamily=theme.font, fontsize=10,
                arrowprops=dict(arrowstyle="-", color=theme.muted, linewidth=1, shrinkA=2, shrinkB=5))

theme.apply(ax)
theme.save(fig, OUT)
print(f"saved {OUT}")
