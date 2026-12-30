"""
Rainclouds
==========

A raincloud shows a sample as a density, a box and its dots. `set_rows` names the rows and
returns their places, and one call draws each row.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(0)
delays = {
    "Bus": rng.gamma(3, 2, 60),
    "Tram": rng.gamma(2, 2, 60),
    "Train": rng.gamma(2, 1, 60),
}

fig, ax = plt.subplots(layout="constrained")
for y, sample in zip(mck.set_rows(ax, delays), delays.values(), strict=True):
    mck.raincloud(ax, y, sample)
ax.set_xlabel("Delay in minutes")
plt.show()
