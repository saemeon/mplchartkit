[![PyPI](https://img.shields.io/pypi/v/mplchartkit)](https://pypi.org/project/mplchartkit/)
[![Python](https://img.shields.io/pypi/pyversions/mplchartkit)](https://pypi.org/project/mplchartkit/)
[![Docs](https://img.shields.io/badge/docs-saemeon.github.io%2Fmplchartkit-blue)](https://saemeon.github.io/mplchartkit/)
[![Tests](https://github.com/saemeon/mplchartkit/actions/workflows/test.yml/badge.svg)](https://github.com/saemeon/mplchartkit/actions/workflows/test.yml)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

# mplchartkit

**Charts for comparing things, with matplotlib.**

Which group is higher? Is today's value unusual? What changed over the years, and which part caused it? mplchartkit draws the charts that answer such questions, each with one or a few calls. They are normal matplotlib charts, so you can change everything about them.

![Eight charts: rainclouds of three groups, today's value in rows, a fan chart, shares over time, a ridgeline, a waterfall, bars with positive and negative parts, and small violins on a map of Europe](https://raw.githubusercontent.com/saemeon/mplchartkit/main/docs/assets/overview.png)

**Full documentation at [saemeon.github.io/mplchartkit](https://saemeon.github.io/mplchartkit/)**

## What you can draw

| Your question | Charts for it | Functions |
|---|---|---|
| [How do groups differ?](https://saemeon.github.io/mplchartkit/auto_examples/0_groups/index.html) | violins, boxes, dots and rainclouds in named rows | `violin`, `box`, `dots`, `heat_strip`, `raincloud` |
| [Is this value unusual?](https://saemeon.github.io/mplchartkit/auto_examples/1_today/index.html) | today's value marked in its usual range | `Rows`, `band` |
| [How does it change over time?](https://saemeon.github.io/mplchartkit/auto_examples/2_time/index.html) | fan charts, shares, heatmaps, ridgelines | `fan`, `shares`, `heatmap`, `ridge`, `boxes` |
| [How large is each part?](https://saemeon.github.io/mplchartkit/auto_examples/3_parts/index.html) | waterfalls, and bars with positive and negative parts | `waterfall`, `contributions` |
| [Where?](https://saemeon.github.io/mplchartkit/auto_examples/5_places/index.html) | a small chart at each place of a map | `axes_at` |

The [gallery](https://saemeon.github.io/mplchartkit/auto_examples/index.html) has over 60 charts, each with its code to copy. Some of them need only matplotlib.

Most charts can also become [interactive](#interactive-charts), for a web page or a dashboard.

## Installation

```bash
pip install mplchartkit
```

You need Python 3.11 or newer. Two extras add more:

- `pip install "mplchartkit[plotly]"` for interactive charts
- `pip install "mplchartkit[labels]"` for labels at the end of a fan or of shares (*edge_labels*)

The package is new, so names may still change.

## A first chart

```python
import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

# Made-up waiting times, in minutes
rng = np.random.default_rng(1)
waits = {
    "Bus": rng.gamma(6, 1.5, 300),
    "Tram": rng.gamma(5, 1.0, 300),
    "Train": rng.gamma(9, 1.2, 300),
}

fig, ax = plt.subplots(figsize=(7, 3.2), layout="constrained")
styles = {"Today": {"color": "C3", "number": "right"}}
rows = mck.Rows(ax, marker_styles=styles, number_format="{:.0f} min")
for name, past in waits.items():
    rows.add(name, violin=past, markers={"Today": past[-1]})
ax.set_xlabel("Waiting time in minutes")
ax.legend()
plt.show()
```

![Three rows, bus, tram and train, each with a violin and a red dot with today's value](https://raw.githubusercontent.com/saemeon/mplchartkit/main/docs/assets/showcase.png)

`Rows` names the rows, finds the limits, and draws the markers and the legend.

## How it works

- **You give the axes.** Every function draws on the matplotlib axes that you pass, so it fits into any figure. Titles, labels and ticks are set as always in matplotlib.
- **You get back what was drawn,** to change its look or to make a colorbar.
- **You can mix.** Put several things into one row, or a small chart over time into each row.
- **You bring the numbers for charts over time:** quantiles for a fan, shares for `shares`. Violins, dots and strips take your data as it is.

### All functions

| Function | Draws |
|---|---|
| **In rows** | |
| `Rows(ax)` | rows with names, markers, numbers and a legend |
| `set_rows(ax, names)` | only the names; it returns the place *y* of each row |
| `violin(ax, y, sample)` | where the values lie, as a smooth shape |
| `box(ax, y, numbers)` | a box from numbers that you have |
| `dots(ax, y, sample)` | one dot for each value |
| `heat_strip(ax, y, sample)` | a strip that is darker where there are more values |
| `raincloud(ax, y, sample)` | half a violin, a box and the dots together |
| `band(ax, y, low, high)` | a bar from one value to another |
| `to_row(values, y, limits)` | nothing; it scales a line or a fan to fit into a row |
| **Over time** | |
| `fan(ax, x, levels, values)` | bands around the middle, wider where values spread |
| `shares(ax, x, edges, values)` | how much falls into each class, stacked |
| `heatmap(ax, x, edges, values)` | cells that are darker where there are more values |
| `ridge(ax, x, densities)` | a hill for each time |
| `boxes(ax, x, numbers)` | a box for each time |
| **Parts of a total** | |
| `contributions(ax, x, values)` | what each part adds or takes away, and the total |
| `waterfall(ax, x, values)` | the steps from one total to the next |
| **At places** | |
| `axes_at(ax, places)` | a small empty chart at each place, for you to fill |
| **Interactive** | |
| `to_plotly(fig)` | the figure as an interactive plotly chart |

The [API reference](https://saemeon.github.io/mplchartkit/api.html) explains every option.

## Interactive charts

There are two ways, both with `pip install "mplchartkit[plotly]"`.

**Draw with plotly from the start.** This is the best way for a web page or a dashboard. `fan`, `shares`, `heatmap`, `ridge`, `boxes`, `contributions` and `waterfall` also exist for plotly:

```python
import mplchartkit.plotly as mcp
import plotly.graph_objects as go

fig = go.Figure()
mcp.contributions(fig, months, values, labels=names)
fig.show()
```

The texts under the mouse are ready, and a click in a Dash app gives back the name of the part. [Charts for dashboards](https://saemeon.github.io/mplchartkit/dashboards.html) shows all seven.

**Turn a finished figure into an interactive one,** with one call:

```python
mck.to_plotly(fig).write_html("chart.html")
```

You can choose what shows under the mouse, and what a click gives back, for example in a Dash app:

```python
bars = ax.bar(cities, visitors)
mck.to_plotly(fig, hover={bars: texts}, keys={bars: cities})
```

This uses [matplotlylib](https://github.com/plotly/matplotlylib) of the plotly team, with a few additions. Not everything comes through: tables and round axes are left out, for example. The [plotly gallery](https://saemeon.github.io/mplchartkit/plotly.html) shows every chart next to its interactive version, and says what is missing.

## What it leaves to others

- **Simple charts:** for a line, a histogram or plain bars, use matplotlib or seaborn.
- **Maps:** draw the map yourself, for example with geopandas. mplchartkit puts the small charts on it.
- **Statistics:** compute quantiles or shares with numpy, pandas or polars.

## Works with

- **[mplfigurekit](https://github.com/saemeon/mplfigurekit):** titles, notes and logos around a chart.
- **[mpltablekit](https://github.com/saemeon/mpltablekit):** tables, also with these charts inside their cells.
- **[mplbrandkit](https://github.com/saemeon/mplbrandkit):** your own house style, with its colours and fonts, in one file.

## Documentation

- Docs: [saemeon.github.io/mplchartkit](https://saemeon.github.io/mplchartkit/)
- Gallery: [saemeon.github.io/mplchartkit/auto_examples](https://saemeon.github.io/mplchartkit/auto_examples/index.html)
- For agents: [llms.txt](https://saemeon.github.io/mplchartkit/llms.txt)
- Changes: [CHANGELOG.md](https://github.com/saemeon/mplchartkit/blob/main/CHANGELOG.md)

## Licence

MIT
