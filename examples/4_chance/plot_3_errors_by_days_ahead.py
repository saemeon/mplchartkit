"""
Errors by days ahead
====================

How far predictions were off, by how many days they looked ahead: the boxes grow, and a
median away from zero shows a lean to one side.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(6)
ahead = np.arange(1, 11)
errors = rng.normal(0.08 * ahead, 0.6 * np.sqrt(ahead), (400, len(ahead)))
numbers = np.quantile(errors, [0.05, 0.25, 0.5, 0.75, 0.95], axis=0).T

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
mck.boxes(ax, ahead, numbers, color="C0")
ax.axhline(0, color="0.4", linewidth=0.8, zorder=0)
ax.set_xticks(ahead)
ax.set(xlabel="Days ahead", ylabel="Error in °C")
plt.show()
