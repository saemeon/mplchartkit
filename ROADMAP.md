# Roadmap

## Open questions
- None.

## Ideas
- Plotly: after each release of matplotlylib, raise it in `uv.lock` and `pyproject.toml`, take out of `_bridge.py` what it does by itself now, look at the plotly gallery and correct `docs/plotly_notes.json`. Reports for its authors are drafted in `devdocs/matplotlylib.md`.
- More charts in `mplchartkit.plotly`, if a dashboard needs them: labels at the end of a fan, quantiles in `ridge`, charts in rows.
- `to_plotly` follows the program's rcParams and `matplotlib.units.registry`: a style with zero margins cut the outer boxes, and an own axis for dates froze the ticks. Reset both during the export, after a test that shows it.
- Several rows in one step for `Rows`: each `add` draws all rows again, so 100 violins take over 2 seconds.
- A mark and a warning in `Rows` for a sample with fewer than two different values, instead of an error, if grouped data need it.
- Groups side by side in `shares`, and small rows in the plotly versions, if a dashboard needs them.
- A function for flows between places, if the example `plot_8_flows_on_a_map` is copied often. The same holds for `plot_9_flows`.
- The share of an area in the hover of `to_plotly`, instead of its upper end.
- `waterfall` and `contributions` as small charts in a row (*y*, *height*), if someone needs them.
- Texts and arrows beside the center of `Rows`, if a second package draws them.
- A shared top of `heat_strip`, as *peak* of `violin`, if strips of several rows must be compared.
- `weights` for `violin`, `heat_strip` and quantiles, for surveys, where a row stands for many units.
- A density in the units of a log axis, and one that stops at a bound, e.g. 0 for amounts.
- `LineLabels` as a public name of mplfigurekit, so that the private import goes away.
- Beyond the kit: a test helper for all siblings that says which artists a converter can read, and later a reader that turns a figure into an interactive chart.

Looked at and left out, since one call elsewhere does it or it shows no distribution: histogram, ECDF, letter-value plot, notches, 2D density, forest plot, horizon chart, streamgraph. Coloured maps, circles, flows, ECDF and uneven bins are in the gallery without a function.
