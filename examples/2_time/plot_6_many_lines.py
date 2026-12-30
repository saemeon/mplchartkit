"""
Many lines as a heatmap
=======================

Two thousand lines on top of each other show only their outline. Counted in cells, they
show where most of them run, and one line can stand out.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)
hours = np.arange(7, 24, 0.25)
use = rng.gamma(0.5, rng.gamma(8, 0.35, (2000, 1)), (2000, len(hours)))
charge = np.maximum(100 - use.cumsum(axis=1), 0)
bins = np.linspace(0, 100, 41)
counts = np.array([np.histogram(moment, bins)[0] for moment in charge.T])

fig, ax = plt.subplots(layout="constrained")
mck.heatmap(ax, hours, bins, counts / len(charge), color="C4", vmax=0.05)
ax.plot(hours, charge[3], color="black", linewidth=1.5)
ax.set(xlabel="Hour of the day", ylabel="Charge of a phone in %")
plt.show()
