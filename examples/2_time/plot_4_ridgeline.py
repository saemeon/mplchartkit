"""
A ridgeline over time
=====================

Densities as hills, the first one at the top.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(3)
months = np.arange("2023-01", "2026-01", dtype="datetime64[M]")
middle = 2 + 0.4 * rng.normal(size=(len(months), 1)).cumsum(axis=0)
samples = middle + 1.5 * rng.normal(size=(len(months), 2000))

bins = np.linspace(-6, 9, 46)
counts = np.array([np.histogram(sample, bins)[0] for sample in samples])
part = counts / counts.sum(axis=1, keepdims=True)
quarters = months[::3]
centres = (bins[1:] + bins[:-1]) / 2

fig, ax = plt.subplots(layout="constrained")
mck.ridge(ax, centres, part[::3], labels=np.datetime_as_string(quarters), height=2)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(left=False)
plt.show()
