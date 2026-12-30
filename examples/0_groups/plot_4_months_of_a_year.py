"""
The months of a year
====================

Hills with a colour for each month, from a colormap, and a line at the median.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

x = np.linspace(-15, 40, 300)
middle = 11 - 10 * np.cos((np.arange(12) - 0.5) / 12 * 2 * np.pi)
width = 4 + 0.8 * np.cos(np.arange(12) / 12 * 2 * np.pi)
z = (x - middle[:, np.newaxis]) / width[:, np.newaxis]
hills = np.exp(-(z**2) / 2) / width[:, np.newaxis]
warmth = (middle - middle.min()) / np.ptp(middle)

fig, ax = plt.subplots(layout="constrained")
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
names += ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
colors = list(plt.get_cmap("coolwarm")(warmth))
mck.ridge(ax, x, hills, labels=names, height=1.8, colors=colors, quantiles=[0.5])
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(left=False)
ax.set_xlabel("Temperature in °C")
plt.show()
