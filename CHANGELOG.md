# Changelog

The format is that of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.0.2] - 2026-12-30

The main charts also with plotly, and many repairs after a review.

### Added
- `mplchartkit.plotly` draws `fan`, `shares`, `heatmap`, `ridge`, `boxes`, `contributions` and `waterfall` with plotly, for web pages and dashboards. The names and main arguments are those of the matplotlib functions. Texts under the mouse, what a click gives back (*keys*) and one legend for several panels are built in.

- *number_format* takes a bare format such as `"+.1f"` as well as `"{:+.1f} km"`.

### Changed
- `shares`: where one share is missing, the whole time stays empty. Give 0 for an empty bin.
- `boxes`: where a number is missing, there is no box.
- `Rows` writes the day of a date, and the time if there is one. A format that you gave to the x axis still counts.
- The total of `contributions` has the colour of texts in the style, so it is seen on a dark ground.
- `ridge` takes a word that is a colour and a colormap, such as "pink", as the colour.
- Options that make no sense, such as `peak=0`, `levels=0` or `total=5`, raise an error that names them.

### Fixed
- `shares` as bars: one missing share made the bars of all times start at zero.
- `waterfall`: beside very large amounts, small changes became zero and wrong totals were accepted.
- `heat_strip`: a wide bin of a sample was darker for its width.
- `Rows`: an end lost its number when a marker elsewhere had the same text. A layer and a marker of the same name are both in the legend. A band or box with a missing number is refused.
- `dots`: colours and line widths of single dots stay with their value when others are missing.
- `to_plotly` warns when it leaves out tables or round axes, and refuses *hover* and *keys* of the wrong length.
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
