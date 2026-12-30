"""
Violins with a box
==================

The shape of each sample, with its middle half and median. All violins have the same
area, since they share a *peak*.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(2)
nights = {
    "Baby": rng.normal(14, 1.2, 200),
    "Child": rng.normal(10, 0.8, 200),
    "Teenager": rng.normal(8, 1.3, 200),
    "Adult": np.append(rng.normal(7.3, 0.9, 170), rng.normal(5, 0.5, 30)),
}

fig, ax = plt.subplots(layout="constrained")
for y, sample in zip(mck.set_rows(ax, nights), nights.values(), strict=True):
    mck.violin(ax, y, sample, color="C0", alpha=0.4, peak=0.5)
    mck.box(ax, y, np.quantile(sample, [0.25, 0.5, 0.75]), height=0.12, color="C0")
ax.set_xlabel("Hours of sleep")
plt.show()
