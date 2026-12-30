# Charts for dashboards

The main charts also exist for [plotly](https://plotly.com/python/), so that a web page or a Dash app draws them itself. They have the names and the main arguments of the matplotlib ones, but take a figure of plotly instead of the axes:

```python
import numpy as np
import plotly.graph_objects as go

import mplchartkit.plotly as mcp

rng = np.random.default_rng(4)
months = np.arange("2023-01", "2026-01", dtype="datetime64[M]")
```

They need `pip install "mplchartkit[plotly]"`. Move the mouse over the charts to read the numbers.

## Fan

```python
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
middle = 20 + np.cumsum(rng.normal(0, 0.5, 36))
waits = middle[:, np.newaxis] + [-6, -2, 0, 3, 9]  # minutes, at each level

fig = go.Figure(layout={"hovermode": "x unified"})
mcp.fan(fig, months, levels, waits, number_format=".1f")
```

## Shares

```python
edges = [-np.inf, 5, 10, 20, np.inf]
parts = np.cumsum(rng.normal(0, 0.15, (36, 4)), axis=0)
parts = np.exp(parts) / np.exp(parts).sum(axis=1, keepdims=True)

fig = go.Figure()
mcp.shares(fig, months, edges, parts, pivot=10, kind="bar")
```

## Heatmap

```python
minutes = np.arange(0, 42, 2)
trips = rng.normal(middle, 5, (2000, 36))
counts = np.array([np.histogram(trip, minutes)[0] for trip in trips.T])

fig = go.Figure()
mcp.heatmap(fig, months, minutes, counts / 2000, levels=5)
```

## Ridge

```python
x = np.linspace(0, 40, 161)
hills = np.exp(-((x - middle[::6, np.newaxis]) ** 2) / 50) / 12.5

fig = go.Figure()
mcp.ridge(fig, x, hills, labels=months[::6].astype(str).tolist(), height=1.6)
```

## Contributions

```python
sources = ["Rain", "Rivers", "Use", "Evaporation"]
water = rng.normal([3, 1, -2, -1], 1, (36, 4))

fig = go.Figure(layout={"hovermode": "x unified"})
mcp.contributions(fig, months, water, labels=sources, number_format="+.1f")
```

## Waterfall

```python
names = ["Monday", "Returned", "New", "Borrowed", "Lost", "Friday"]
books = [420, 130, 60, -210, -30, np.nan]

fig = go.Figure()
mcp.waterfall(fig, names, books, totals=[0, -1], number_format="+.0f")
```

## Boxes

```python
fig = go.Figure()
mcp.boxes(fig, months[::3], waits[::3], number_format=".1f")
```

## Good to know

- **Layout:** set titles, size and the template with `fig.update_layout`, as always in plotly. The colours are those of the template.
- **Several panels:** give *row* and *col* for a figure made by `make_subplots`. A part has the same colour in each panel, and one entry in the legend.
- **Clicks:** in Dash, *clickData* has the name of the part, row or bar as `customdata`. With *keys* you choose something else, for example an identifier.
- **x is the middle of a bar** or cell. In the matplotlib functions, a bar at a date or a number starts there.
- **Which way?** Take these functions for a dashboard: they are fast, and the texts under the mouse fit the chart. Take [`to_plotly`](plotly.md) for a figure that you already have in matplotlib.

```{raw} html
<script src="_static/plotly.min.js"></script>
<script src="_static/dashboard_charts.js"></script>
<script>
// a chart stands after the code that draws it, once the page has its final width
const codes = [...document.querySelectorAll("div.highlight-python")]
  .filter(code => code.textContent.includes("fig = "));
window.addEventListener("load", () => codes.forEach((code, i) => {
  const chart = document.createElement("div");
  code.after(chart);
  const {data, layout} = CHARTS[i];
  Object.assign(layout, {height: 340, margin: {l: 60, r: 20, t: 20, b: 40}});
  Plotly.newPlot(chart, data, layout, {displaylogo: false, responsive: true});
}));
</script>
```
