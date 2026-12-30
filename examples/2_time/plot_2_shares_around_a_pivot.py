"""
Shares around a pivot
=====================

The bins below the *pivot* go down from zero, the others up. With *edge_labels*, each edge
is written where two areas meet, and the chart needs no colorbar.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

import mplchartkit as mck

rng = np.random.default_rng(3)
months = np.arange("2023-01", "2026-01", dtype="datetime64[M]")
middle = 2 + 0.4 * rng.normal(size=(len(months), 1)).cumsum(axis=0)
samples = middle + 1.5 * rng.normal(size=(len(months), 2000))
edges = [-np.inf, -1, 0, 1, 2, 3, 4, np.inf]
counts = np.array([np.histogram(sample, edges)[0] for sample in samples])
part = counts / counts.sum(axis=1, keepdims=True)

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
mck.shares(ax, months, edges, part, pivot=2, edge_labels=True)
ax.margins(x=0)
ax.axhline(0, color="black", linewidth=0.8)
ax.yaxis.set_major_formatter(PercentFormatter(1))
locator = mdates.AutoDateLocator()
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
plt.show()
