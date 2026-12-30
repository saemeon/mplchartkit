"""
Predictions and what happened
=============================

Each fan starts at the day of its prediction and widens with the days ahead. The line is
what really happened.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)
days = np.arange(41)
temperature = 15 + rng.normal(0, 1.3, len(days)).cumsum()
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
distance = np.array([-1.64, -0.67, 0, 0.67, 1.64])

fig, ax = plt.subplots(layout="constrained")
for start in range(0, 40, 8):
    ahead = np.arange(8)
    spread = 1.3 * np.sqrt(ahead)[:, np.newaxis] * distance
    mck.fan(ax, start + ahead, levels, temperature[start] + spread, color="C0")
ax.plot(days, temperature, color="black")
ax.set(xlabel="Day", ylabel="Temperature in °C")
plt.show()
