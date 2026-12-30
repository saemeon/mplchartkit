"""
Bins of uneven width
====================

The area of a bar is the part of the people in its bin, so wide bins do not look too large.
The band behind holds the middle half, and the line is the median.
"""

import matplotlib.pyplot as plt
import numpy as np

rng = np.random.default_rng(1)
minutes = rng.gamma(2.2, 14, 2000)
edges = [0, 10, 20, 30, 45, 60, 90, 150]
low, middle, high = np.quantile(minutes, [0.25, 0.5, 0.75])

fig, ax = plt.subplots(layout="constrained")
ax.axvspan(low, high, color="0.5", alpha=0.2, linewidth=0)
ax.axvline(middle, color="0.3", linewidth=1)
ax.hist(minutes, edges, density=True, color="C0", alpha=0.8, edgecolor="white")
ax.text(middle + 1, ax.get_ylim()[1] * 0.96, f"Median {middle:.0f}", va="top")
ax.set(xlabel="Way to work in minutes", ylabel="Part of all people per minute")
ax.set_xticks(edges)
plt.show()
