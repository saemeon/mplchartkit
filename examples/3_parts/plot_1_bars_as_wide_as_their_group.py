"""
Bars as wide as their group
===========================

How far people travel to work. The width of a bar is the part of all people who live
there, so each area is a part of all people, too.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

import mplchartkit as mck

places = {"City": 0.45, "Suburb": 0.35, "Village": 0.2}
edges = [0, 2, 10, 30, np.inf]
parts = [[0.4, 0.4, 0.15, 0.05], [0.15, 0.4, 0.35, 0.1], [0.1, 0.2, 0.4, 0.3]]
widths = np.array(list(places.values()))
starts = np.cumsum(widths) - widths

fig, ax = plt.subplots(layout="constrained")
names = ["Below 2 km", "2 to 10 km", "10 to 30 km", "Above 30 km"]
look = {"kind": "bar", "width": widths, "edgecolor": "white", "linewidth": 1.5}
mck.shares(ax, starts, edges, parts, labels=names, **look)
ax.set_xticks(starts + widths / 2, [f"{k}\n{v:.0%}" for k, v in places.items()])
ax.tick_params(length=0)
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.spines[:].set_visible(False)
fig.legend(loc="outside upper center", ncols=4)
plt.show()
