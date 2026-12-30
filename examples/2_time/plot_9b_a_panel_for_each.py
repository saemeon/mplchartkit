"""
A panel for each
================

Many lines in one chart are hard to follow. Here each city has a panel of its own, with all
the others in grey behind it, so it can still be compared.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(8)
months = np.arange("2021-01", "2026-01", dtype="datetime64[M]")
cities = ["Oslo", "Bern", "Rome", "Cairo", "Paris", "Berlin"]
trend = np.array([0.5, 0.1, -0.2, 0.3, -0.4, 0.2])
visitors = 100 + np.cumsum(rng.normal(trend, 1.8, (len(months), 6)), axis=0)

fig, axes = plt.subplots(2, 3, sharex=True, sharey=True, layout="constrained")
for ax, city, line in zip(axes.flat, cities, visitors.T, strict=True):
    ax.plot(months, visitors, color="0.85", linewidth=0.8)
    ax.plot(months, line, color="C0")
    ax.set_title(city, loc="left")
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.spines[["top", "right"]].set_visible(False)
fig.supylabel("Visitors, 2021 = 100")
plt.show()
