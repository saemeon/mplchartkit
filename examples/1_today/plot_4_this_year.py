"""
This year against earlier ones
==============================

The range of earlier years, with its median, and this year as a line. With few years,
show their whole range instead of quantiles: the levels 0 and 1.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(5)
season = 60 + 25 * np.cos(np.arange(12) / 12 * 2 * np.pi)
past = season + rng.normal(0, 5, (8, 1)) + rng.normal(0, 3, (8, 12))
this_year = season[:9] + np.linspace(2, -18, 9)
levels = [0, 0.5, 1]

fig, ax = plt.subplots(layout="constrained")
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
month_names += ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
spread = mck.fan(
    ax, np.arange(12), levels, np.quantile(past, levels, axis=0).T, color="0.8"
)
spread.median.set_color("0.5")
ax.plot(this_year, color="C3", linewidth=2)
ax.annotate("2026", (8, this_year[-1]), xytext=(5, 0), textcoords="offset points")
ax.set_xticks(range(12), month_names)
ax.set_title("Water in a lake in % of its capacity, and the range of 2018 to 2025")
plt.show()
