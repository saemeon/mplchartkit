# Reports for matplotlylib (drafts, not posted)

Checked on 2026-12-30 with matplotlylib 0.2.0 and its main branch, plotly 7.3.0 and matplotlib 3.11.2: both give the same result. The list of issues and pull requests there has none for these.

## 1. Bars lose *bottom* and *left*, and negative bars become positive

```python
fig, ax = plt.subplots()
ax.bar([0, 1, 2], [2, 1, 3], bottom=[1, 3, 0])
print(mpl_to_plotly(fig).data[0].base)  # None, expected (1, 3, 0)

fig, ax = plt.subplots()
ax.bar([0, 1], [-1, -2])
print(mpl_to_plotly(fig).data[0].y)  # (1.0, 2.0), expected (-1, -2)
```

The same with `barh(left=...)`. Stacks with negative parts and floating bars (waterfall, Gantt) are wrong without a warning. Expected: *base* and *width* from the rectangles, with `barmode="overlay"`.

## 2. A colorbar with a `BoundaryNorm` stops the whole conversion

```python
fig, ax = plt.subplots()
fig.colorbar(
    ScalarMappable(BoundaryNorm([0, 1, 3], 2), plt.get_cmap("Blues", 2)), ax=ax
)
mpl_to_plotly(fig)  # ValueError: Unknown axis scale: function
```

Expected: a warning, and the rest of the figure.

## 3. Labels of `fill_between` and `scatter` do not reach the legend

```python
fig, ax = plt.subplots()
ax.fill_between([0, 1], [0, 1], label="area")
ax.scatter([0], [1], label="dot")
ax.legend()
print([trace.name for trace in mpl_to_plotly(fig).data])  # [None, None]
```

Also `fig.legend` is ignored.

## 4. Bars at names, and formatted ticks, show plain numbers

```python
fig, ax = plt.subplots()
ax.bar(["a", "b", "c"], [1, 2, 3])
print(mpl_to_plotly(fig).layout.xaxis.ticktext)  # None, expected ("a", "b", "c")
```

The same for a `PercentFormatter`.

## Already open there
Order of artists (#23, #28), axes in axes and hidden axes (#26), texts of the figure (#17), polar bars (#25). Polygons are repaired on main (#5), not in 0.2.0.
