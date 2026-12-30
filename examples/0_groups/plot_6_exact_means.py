"""
How exact is a mean?
====================

The dots are the sample. The band holds 95% of the means of samples drawn from it again
(a bootstrap), so few dots give a wide band.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(4)
plants = {
    "No water": rng.normal(12, 4, 40),
    "Some water": rng.normal(17, 5, 80),
    "Much water": rng.normal(19, 5, 12),
}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.6))
for y, sample in zip(mck.set_rows(ax, plants), plants.values(), strict=True):
    means = rng.choice(sample, (5000, len(sample))).mean(axis=1)
    mck.dots(ax, y, sample, spread="swarm", color="0.7", s=16)
    mck.band(
        ax, y, *np.quantile(means, [0.025, 0.975]), height=0.5, color="C3", alpha=0.3
    )
    ax.plot([sample.mean()] * 2, [y - 0.25, y + 0.25], color="C3", linewidth=2)
ax.set_xlabel("Height of a plant in cm")
plt.show()
