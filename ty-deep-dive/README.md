# ty vs Pyrefly, Pyright, and mypy

Code for the CodeCut article [Should You Switch to ty? Speed, Bugs Caught, and Migration Cost](https://codecut.ai/ty-vs-mypy-pyright-pyrefly/).

A small sales-report pipeline with eleven planted bugs, checked by four Python type checkers.

## Files

```text
ty-deep-dive/
├── sales_report.py       # the pipeline with eleven planted bugs
├── ignore_comments.py    # which ignore comments ty respects
├── run_checkers.sh       # runs ty, Pyrefly, Pyright, and mypy on one file
├── mypy-pydantic.ini     # mypy config that turns on the Pydantic plugin
├── requirements.txt      # pinned checker and library versions
├── data/ty-stars.csv     # ty's daily GitHub stars, exported from star-history.com
└── scripts/plot_ty_stars.py  # draws the star history chart
```

## Setup

Create an environment with [uv](https://docs.astral.sh/uv/) and install the pinned versions:

```bash
uv venv -p 3.12
uv pip install -r requirements.txt
```

Every checker is pointed at `.venv/bin/python`, so all four see the same pydantic, pandas, and pandas-stubs.

## Run

Run all four checkers on the pipeline:

```bash
./run_checkers.sh
```

Check how ty treats existing ignore comments:

```bash
.venv/bin/ty check --python .venv ignore_comments.py
```

Turn on ty's return type guessing for functions without type hints:

```bash
.venv/bin/ty check --python .venv -c 'analysis.return-type-inference="always"' sales_report.py
```

Apply ty's safe fixes:

```bash
.venv/bin/ty check --python .venv --fix sales_report.py
```

`--fix` edits `sales_report.py` in place. Run `git checkout sales_report.py` afterward to get the bugs back.

Redraw the star history chart (run from the `codecut_articles` repo root, since it uses the shared chart theme):

```bash
uv run --with matplotlib --with numpy python notebooks/ty-deep-dive/scripts/plot_ty_stars.py
```
