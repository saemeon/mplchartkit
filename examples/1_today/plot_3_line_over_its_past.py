"""
A line over its own past
========================

A line over the bands of its own past shows whether a value is unusual. With limits of
its own, each row can have another unit; the last value stands at the end.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(2)
months = np.arange("2021-01", "2026-01", dtype="datetime64[M]").astype("datetime64[D]")
names = ["Oslo", "Bern", "Rome", "Cairo"]
past = np.cumsum(rng.normal(0, [[1], [0.2], [5], [30]], (4, 240)), axis=1)

fig, ax = plt.subplots(layout="constrained")
for y, series in zip(mck.set_rows(ax, names), past, strict=True):
    row = {"y": y, "limits": (series.min(), series.max())}
    bands = np.tile(np.quantile(series, [0.05, 0.25, 0.75, 0.95]), (60, 1))
    look = {"color": "0.6", "alpha": 0.35}
    parts = mck.fan(
        ax, months, [0.05, 0.25, 0.75, 0.95], mck.to_row(bands, **row), **look
    )
    (line,) = ax.plot(
        months, mck.to_row(series[-60:], **row), color="C3", label="Value"
    )
    end = months[-1], mck.to_row(series[-1], **row)
    ax.plot(*end, "o", color="C3", markersize=4)
    at = {"xytext": (6, 0), "textcoords": "offset points", "va": "center"}
    ax.annotate(f"{series[-1]:.1f}", end, **at)
ax.spines[["top", "right"]].set_visible(False)
handles = [*parts.handles, line]
fig.legend(handles=handles, loc="outside upper center", ncols=3, title="Of 20 years")
plt.show()
