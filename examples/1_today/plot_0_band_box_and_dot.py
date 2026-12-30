"""
Today in its range
==================

A band shows the whole range, a box the middle half, and a dot the value of today.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)
names = ["Oslo", "Bern", "Rome", "Cairo"]
history = {name: rng.normal(5 + 6 * i, 4, 300) for i, name in enumerate(names)}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
for y, sample in zip(mck.set_rows(ax, names), history.values(), strict=True):
    mck.band(ax, y, sample.min(), sample.max(), height=0.3, color="0.9")
    mck.box(ax, y, np.quantile(sample, [0.25, 0.5, 0.75]), height=0.3, color="0.6")
    mck.dots(ax, y, sample[-1:], s=60, color="C3", zorder=4)
ax.set_title("Temperature today, and in the last 300 days")
plt.show()
