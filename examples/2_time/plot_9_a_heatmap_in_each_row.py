"""
A heatmap in each row
=====================

One call draws all rows, which share one scale.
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

bins = np.linspace(-5, 5, 17)
part = [[np.histogram(month, bins)[0] / 400 for month in city] for city in cities]

fig, ax = plt.subplots(layout="constrained")
y = mck.set_rows(ax, names)
mesh = mck.heatmap(ax, months, bins, part, y=y, height=0.9, levels=5, color="C0")
fig.colorbar(mesh, ax=ax, format="%.2f", label="Density")
plt.show()
