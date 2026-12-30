"""
Boxes over time
===============

An upright box per month, from finished numbers.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(3)
months = np.arange("2023-01", "2026-01", dtype="datetime64[M]")
middle = 2 + 0.4 * rng.normal(size=(len(months), 1)).cumsum(axis=0)
samples = middle + 1.5 * rng.normal(size=(len(months), 2000))
numbers = np.quantile(samples, [0.05, 0.25, 0.5, 0.75, 0.95], axis=1).T

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
mck.boxes(ax, months, numbers)
locator = mdates.AutoDateLocator()
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
plt.show()
