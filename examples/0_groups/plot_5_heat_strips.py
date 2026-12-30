"""
The hours of a week
===================

A heat strip for each day shows when bikes are rented: at two peaks on a working day, and
around the afternoon at the weekend.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)
week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.8))
for i, y in enumerate(mck.set_rows(ax, week)):
    if i < 5:
        rides = [rng.normal(8, 1, 400), rng.normal(17.5, 1.5, 500)]
        rides = np.concatenate([*rides, rng.uniform(6, 23, 300)])
    else:
        rides = rng.normal(15, 3, 900)
    mck.heat_strip(ax, y, rides, bins=np.arange(25), height=0.9, color="C1")
ax.set_xticks(range(0, 25, 4), [f"{hour}:00" for hour in range(0, 25, 4)])
ax.set_xlim(0, 24)
ax.spines[:].set_visible(False)
ax.tick_params(length=0)
plt.show()
