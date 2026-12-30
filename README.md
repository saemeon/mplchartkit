[![PyPI](https://img.shields.io/pypi/v/mplchartkit)](https://pypi.org/project/mplchartkit/)
[![Python](https://img.shields.io/pypi/pyversions/mplchartkit)](https://pypi.org/project/mplchartkit/)
[![Docs](https://img.shields.io/badge/docs-saemeon.github.io%2Fmplchartkit-blue)](https://saemeon.github.io/mplchartkit/)
[![Tests](https://github.com/saemeon/mplchartkit/actions/workflows/test.yml/badge.svg)](https://github.com/saemeon/mplchartkit/actions/workflows/test.yml)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

# mplchartkit

**Charts for comparing with matplotlib: in rows, over time, by parts or at places.**

Put violins, boxes or swarms into rows with names and mark today's value in them, show how a distribution moves over the years or how parts add up to a total, or place small charts on a map. Every function draws on the axes that you give it and returns what it drew.

![On the left, three cities in rows, each with a violin, a box and today's value; on the right, a fan chart of the temperature over the year](https://raw.githubusercontent.com/saemeon/mplchartkit/main/docs/assets/showcase.png)

The package is in its alpha stage: its interface may still change.

**Full documentation at [saemeon.github.io/mplchartkit](https://saemeon.github.io/mplchartkit/)**

## Installation

```bash
pip install mplchartkit
```

It needs Python 3.11, matplotlib 3.10 and numpy 2.1, or newer. `pip install "mplchartkit[labels]"` adds what `edge_labels` needs, and `"mplchartkit[plotly]"` what `to_plotly` needs.

## Example

The code of the figure above:

```python
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")

# Made-up temperatures of three cities
rng = np.random.default_rng(1)
cities = {"Oslo": (6, 7), "Bern": (9, 6), "Rome": (16, 5)}
styles = {"Today": {"color": "C3", "number": "right"}}
rows = mck.Rows(left, marker_styles=styles, number_format="{:.0f}°")
for city, (middle, spread) in cities.items():
    past = rng.normal(middle, spread, 400)
    box = np.quantile(past, [0.25, 0.5, 0.75])
    rows.add(city, violin=past, box=box, markers={"Today": past[-1]})
left.set_xlabel("Temperature in °C")
left.legend()

# The temperature of one of them over the year
days = np.arange("2026-01-01", "2027-01-01", 7, dtype="datetime64[D]")
season = 9 - 10 * np.cos(np.arange(len(days)) / len(days) * 2 * np.pi)
levels = [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
quantiles = season[:, np.newaxis] + 4 * np.quantile(rng.normal(size=999), levels)
fan = mck.fan(right, days, levels, quantiles, color="C0")
fig.colorbar(fan.scale, ax=right, label="Quantile")
right.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
right.set_title("Bern", loc="left")

for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)

plt.show()
```

## The model

1. **Name the rows.** `y = mck.set_rows(ax, names)` writes the names from the top and returns the middle of each row.
2. **Draw into them.** Each function draws one thing at a height *y*, so you can put several into one row:

   | Function | Draws |
   |---|---|
   | `band(ax, y, low, high)` | a bar between two values or dates |
   | `box(ax, y, numbers)` | a box from 3 or 5 finished numbers |
   | `violin(ax, y, sample)` | a density, or its lower or upper half, or its part beyond a value |
   | `heat_strip(ax, y, sample)` | a strip, darker where more values fall |
   | `dots(ax, y, sample)` | each value, on a line, as a swarm or pile, or with jitter |
   | `raincloud(ax, y, sample)` | half a violin, a box and the dots |

3. **Or show the time.** These take finished numbers, with one row of the array per time:

   | Function | Draws |
   |---|---|
   | `fan(ax, x, levels, values)` | quantiles as bands around the median |
   | `shares(ax, x, edges, values)` | the shares of bins, stacked up or away from a pivot |
   | `heatmap(ax, x, edges, values)` | the density of bins as cells |
   | `ridge(ax, x, densities)` | densities as hills, also to compare groups |
   | `boxes(ax, x, numbers)` | upright boxes |

4. **Or both.** A row can hold a small chart over time. `heatmap` and `shares` take a *y* for that, and `mck.to_row(values, y, limits=(0, 10))` finds the places for anything else, e.g. a `fan` or a line.

5. **Show the parts of a total.** Values can be negative here:

   | Function | Draws |
   |---|---|
   | `contributions(ax, x, values)` | what each part adds, up from zero or down, and the total |
   | `waterfall(ax, x, values)` | changes that each start where the last one ended |

   Both also take *orientation* "horizontal", for rows.

6. **Or go to places.** `mck.axes_at(ax, places)` returns a small axes at each place of a map, a grid of tiles or any other chart. Draw into it what you like.

## Rows with markers and a center

`Rows` keeps the rows of a chart together. It finds the limits, with room for the numbers, and draws the markers and one legend for all rows.

```python
rows = mck.Rows(ax, center=0, marker_styles={"Today": {"number": "right"}})
rows.add("Temperature", violin=temperature, markers={"Today": 1.3})
rows.add("Rain", violin=rain, markers={"Today": 104}, center=100)
```

The *center* is optional. A row can have one of its own: here the rain in % of a normal month, around 100, stands beside a difference in temperature, around 0. The numbers beside the markers are the true ones, so the x axis has none.

For a house style, make a subclass with other `draw_layer` or `draw_frame`.

## Interactive with plotly

`mck.to_plotly(fig)` turns a figure into an interactive one of plotly:

```python
mck.to_plotly(fig).write_html("chart.html")
```

*hover* gives the parts of a chart their own texts under the mouse, and *keys* what a click gives back, for example in a Dash app:

```python
bars = ax.bar(cities, visitors)
mck.to_plotly(fig, hover={bars: texts}, keys={bars: cities})
```

The plotly team builds a converter for this, [matplotlylib](https://github.com/plotly/matplotlylib). The kit leaves as much as possible to it and adds only what its own charts need and the converter does not do yet, such as small charts at places, the start of stacked bars, or colorbars. Each addition goes away once matplotlylib does the same. The [plotly gallery](https://saemeon.github.io/mplchartkit/plotly.html) shows every chart beside its export, with the faults that remain.

## What it does, and what matplotlib does

matplotlib and seaborn draw a histogram, a line or the violins of one table well. The kit is for charts that compare many things at once and that would need many calls. So it has no function for what one call does:

- **Titles, tick formats and a line at zero** stay with you: `ax.set_title`, `ax.xaxis.set_major_formatter`, `ax.axvline(0)`.
- **Maps** come from elsewhere, e.g. from geopandas. The kit only puts charts on them.
- **Statistics** stay with you too. The charts over time take quantiles, shares or densities that you have computed, for example from binned data. Only the elements of a row take a sample.
- **The artists are simple:** areas, bars, lines, dots and one mesh. So programs that convert a figure, for example into an interactive chart, can read them.

## Works with

- **[mplfigurekit](https://github.com/saemeon/mplfigurekit):** titles, notes and logos around the chart, and the labels at the edges of `fan` and `shares`.
- **[mpltablekit](https://github.com/saemeon/mpltablekit):** a table beside the rows, or the charts inside its cells: `table.plot_column(name, draw)`.
- **[mplbrandkit](https://github.com/saemeon/mplbrandkit):** a whole house style, with colours, fonts and pyplot functions, in one file.

## Documentation

- Docs: [saemeon.github.io/mplchartkit](https://saemeon.github.io/mplchartkit/)
- Gallery, which chart for which question: [saemeon.github.io/mplchartkit/auto_examples](https://saemeon.github.io/mplchartkit/auto_examples/index.html)
- For agents: [llms.txt](https://saemeon.github.io/mplchartkit/llms.txt)
- Changes: [CHANGELOG.md](https://github.com/saemeon/mplchartkit/blob/main/CHANGELOG.md)

## Licence

MIT
