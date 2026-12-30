# mplchartkit

hub: toolkit
kind: library
stage: alpha
naming reference: matplotlib

Charts for comparing with matplotlib: in rows, over time, by parts or at places. A sibling of mplfigurekit and mpltablekit.

## Commands
- Setup: `uv sync --group dev`
- Tests: `uv run pytest -q`
- Lint: `uv run prek run --all-files`
- Docs: `uv run sphinx-build -W --keep-going -b html docs docs/_build/html` (strict; runs every example)
- After a change of the README: `uv run python docs/make_index.py` (writes `docs/index.md` and the picture from it)

## Facts
- Scope: charts for comparing that need many matplotlib calls. A new one takes finished numbers or a sample, draws into a given axes, and works in a row, a table cell or at a place. Not: pie, treemap, Sankey, radar, coloured maps.
- Draw only what converters of figures can read: `fill_between` along x without gaps, `plot`, dots, `hlines`, `vlines`, bars that start at zero or on another bar, one `pcolormesh`. `test_marks.py` guards the elements.
- `to_plotly` leaves as much as possible to matplotlylib. `_bridge.py` holds only what breaks our charts without it, short and without polish; small flaws are notes in `docs/plotly_notes.json`. It builds on classes of matplotlylib, so the extra pins the minor version.
- `plotly.py` has plotly versions of the seven main charts. Both versions share their calculations (`_get_…` in `_over_time.py` and `_parts.py`); a change of an argument goes into both, and `test_plotly.py` compares them. The kit itself must not import plotly.
- No statistics beyond a density and quantiles of one sample.
- `edge_labels` imports the private `mplfigurekit._line_labels`; `test_edge_labels.py` guards it.
- Siblings: mplfigurekit and mpltablekit. The README, the docs, the setup and the words are alike; look there before a choice.
- `Rows` is meant for subclasses: `draw_layer`, `draw_frame` and `pad_range` are its open places.
- Output is figures: look at the gallery after a visual change.
