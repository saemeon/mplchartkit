"""
Shares in each row
==================

`shares` takes the middle of the row itself. Around a *pivot*, the balance of high and low
values shows.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(2)
months = np.arange("2021-01", "2026-01", dtype="datetime64[M]").astype("datetime64[D]")
names = ["Oslo", "Bern", "Rome", "Cairo"]
wave = np.sin(np.arange(len(months)) / 7 + np.arange(4)[:, np.newaxis])
spread = 1 + 0.5 * np.cos(np.arange(len(months)) / 11)
cities = rng.normal(2 * wave[..., np.newaxis], spread[:, np.newaxis], (4, 60, 400))

edges = [-np.inf, -2, 0, 2, np.inf]

fig, ax = plt.subplots(layout="constrained")
for y, city in zip(mck.set_rows(ax, names), cities, strict=True):
    part = np.array([np.histogram(month, edges)[0] / 400 for month in city])
    parts = mck.shares(ax, months, edges, part, pivot=0, y=y, height=0.45)
    ax.axhline(y, color="0.3", linewidth=0.6)
fig.legend(handles=parts.bins, loc="outside upper center", ncols=4)
plt.show()
