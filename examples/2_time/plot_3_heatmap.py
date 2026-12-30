"""
A heatmap over time
===================

The density of bins as cells, in classes.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(3)
months = np.arange("2023-01", "2026-01", dtype="datetime64[M]")
middle = 2 + 0.4 * rng.normal(size=(len(months), 1)).cumsum(axis=0)
samples = middle + 1.5 * rng.normal(size=(len(months), 2000))
bins = np.linspace(-6, 9, 46)
counts = np.array([np.histogram(sample, bins)[0] for sample in samples])
part = counts / counts.sum(axis=1, keepdims=True)

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
mesh = mck.heatmap(ax, months, bins, part, levels=6)
fig.colorbar(mesh, ax=ax, format="%.2f", label="Density")
locator = mdates.AutoDateLocator()
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
plt.show()
