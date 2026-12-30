"""
A fan in each row
=================

A named row can hold a small chart over time. `to_row` finds the places of the values, so
any chart fits in. The same *limits* in all rows make them comparable.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(2)
months = np.arange("2021-01", "2026-01", dtype="datetime64[M]").astype("datetime64[D]")
names = ["Oslo", "Bern", "Rome", "Cairo"]
wave = np.sin(np.arange(len(months)) / 7 + np.arange(4)[:, np.newaxis])
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
spread = 1 + 0.5 * np.cos(np.arange(len(months)) / 11)
cities = rng.normal(2 * wave[..., np.newaxis], spread[:, np.newaxis], (4, 60, 400))

fig, ax = plt.subplots(layout="constrained")
for y, city in zip(mck.set_rows(ax, names), cities, strict=True):
    quantiles = np.quantile(city, levels, axis=1).T
    parts = mck.fan(
        ax, months, levels, mck.to_row(quantiles, y, limits=(-5, 5)), color="C0"
    )
fig.legend(handles=parts.handles, loc="outside upper center", ncols=3)
plt.show()
