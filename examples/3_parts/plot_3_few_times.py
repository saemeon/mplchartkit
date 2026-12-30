"""
Few times as bars
=================

With few times, bars are more honest than areas, which draw values between the times.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

import mplchartkit as mck

years = ["2010", "2015", "2020", "2025"]
edges = [0, 1, 2, 3, np.inf]
parts = [[0.3, 0.5, 0.15, 0.05], [0.25, 0.45, 0.2, 0.1], [0.3, 0.35, 0.2, 0.15]]
parts += [[0.2, 0.3, 0.3, 0.2]]
names = ["None", "One", "Two", "More"]

fig, ax = plt.subplots(layout="constrained")
mck.shares(ax, years, edges, parts, kind="bar", labels=names, colors="viridis")
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set_title("Bikes per household")
fig.legend(loc="outside upper center", ncols=4)
plt.show()
