"""
Cumulative curves
=================

Each curve shows the part of all rides that are at most as late as the value below. No bins
or smoothing are needed, and the median is where a curve crosses one half.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

rng = np.random.default_rng(3)
delays = {"Train": rng.gamma(2, 1, 300), "Tram": rng.gamma(2, 1.8, 300)}
delays["Bus"] = rng.gamma(3, 2, 300)

fig, ax = plt.subplots(layout="constrained")
for name, delay in delays.items():
    ax.ecdf(delay, label=name)
ax.axhline(0.5, color="0.7", linewidth=0.8, zorder=0)
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set(xlim=(0, 15), xlabel="Delay in minutes", ylabel="Rides with at most this delay")
ax.legend(loc="lower right")
plt.show()
