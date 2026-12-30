"""
Height by age
=============

A fan over a second variable instead of time, with one child as a line. The levels at the
right end replace a legend.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

ages = np.arange(2, 19)
median = 86 + 90 * (1 - np.exp(-(((ages - 2) / 9) ** 1.2)))
levels = [0.03, 0.15, 0.5, 0.85, 0.97]
distance = np.array([-1.88, -1.04, 0, 1.04, 1.88])  # in standard deviations
heights = median[:, np.newaxis] + distance * (3 + 0.25 * ages[:, np.newaxis])

fig, ax = plt.subplots(layout="constrained")
mck.fan(ax, ages, levels, heights, color="C2", edge_labels=True)
child = median[:9] + np.linspace(-5, 4, 9)
ax.plot(ages[:9], child, "o-", color="black", markersize=4)
ax.annotate("Mia", (ages[8], child[-1]), xytext=(6, -10), textcoords="offset points")
ax.margins(x=0)
ax.set(xlabel="Age in years", ylabel="Height in cm")
plt.show()
