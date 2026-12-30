"""
A group against all
===================

The grey density of all trips stands behind that of each group, and the darker part shows
the trips that arrive early. The number of trips belongs in the name.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(5)
groups = {"Bus": (3, 2, 320), "Tram": (1, 3, 140), "Train": (-1, 2.5, 60)}
trips = {name: rng.normal(*numbers) for name, numbers in groups.items()}
everyone = np.concatenate(list(trips.values()))

fig, ax = plt.subplots(layout="constrained")
labels = [f"{name}\nn = {len(sample)}" for name, sample in trips.items()]
look = {"side": "high", "peak": 0.22, "height": 0.85}
for y, sample in zip(mck.set_rows(ax, labels), trips.values(), strict=True):
    foot = y - 0.45
    mck.violin(ax, foot, everyone, color="0.85", **look)
    mck.violin(ax, foot, sample, color="C0", alpha=0.4, **look)
    mck.violin(ax, foot, sample, color="C0", part=(None, 0), **look)
ax.set_xlabel("Delay in minutes")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(left=False)
plt.show()
