# Changelog

The format is that of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `mplchartkit.plotly` draws `fan`, `shares`, `heatmap`, `ridge`, `boxes`, `contributions` and `waterfall` with plotly, for web pages and dashboards. The names and main arguments are those of the matplotlib functions. Texts under the mouse, what a click gives back (*keys*) and one legend for several panels are built in.

### Fixed
- Tables of polars are accepted as values.

## [0.0.1] - 2026-12-30

First version: charts in rows, over time, by parts and at places.

### Added
- `set_rows` names the rows of a chart and returns their places. `band`, `box`, `violin`, `heat_strip`, `dots` and `raincloud` draw into them.
- `violin` and `ridge` mark *quantiles*, `violin(part=...)` draws a tail, and `dots(side=...)` lets dots stand on a line, for example to show a chance.
- `Rows` keeps the rows of a chart together: limits with room for the numbers, markers, one legend, an optional center, and a scale for a row of another unit.
- `fan`, `shares`, `heatmap`, `ridge` and `boxes` show a distribution over time.
- `to_row`, and *y* of `shares` and `heatmap`, put a small chart over time into each row.
- `contributions` shows what each part adds to a total, over time or in rows, and `waterfall` how changes lead from one level to the next.
- `axes_at` puts a small axes at each place of a map, a grid of tiles or any other chart.
- `to_plotly` turns a figure into an interactive one of plotly, with [matplotlylib](https://github.com/plotly/matplotlylib) and a few additions. *hover* and *keys* give points, bars and shapes their own texts under the mouse and what a click gives back.
- `edge_labels` of `fan` and `shares` write the levels or edges at the end of the areas, with [mplfigurekit](https://github.com/saemeon/mplfigurekit).
