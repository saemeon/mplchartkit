"""
A fan over time
===============

Quantiles as bands around the median, with a colorbar for the levels.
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
levels = [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
values = np.quantile(samples, levels, axis=1).T

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
fan = mck.fan(ax, months, levels, values)
fig.colorbar(fan.scale, ax=ax, format=PercentFormatter(1), label="Quantile")
locator = mdates.AutoDateLocator()
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
plt.show()
