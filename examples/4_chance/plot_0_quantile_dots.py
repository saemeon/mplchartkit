"""
Chances as dots
===============

Twenty quantiles of a prediction as dots: each one stands for a chance of 5%, so four red
dots are a chance of 20%. The values are rounded, so that the dots pile up.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(5)
prediction = rng.gamma(9, 0.25, 5000)
twenty = np.quantile(prediction, (np.arange(20) + 0.5) / 20)
places = np.round(twenty * 4) / 4

fig, ax = plt.subplots(figsize=(5, 2.6), layout="constrained")
colors = np.where(twenty > np.quantile(prediction, 0.8), "C3", "0.7")
mck.dots(ax, 0, places, spread="swarm", side="high", height=1, s=350, color=colors)
ax.set(ylim=(0, 1), yticks=[], xlabel="Minutes until the next bus")
ax.spines[["top", "right", "left"]].set_visible(False)
plt.show()
