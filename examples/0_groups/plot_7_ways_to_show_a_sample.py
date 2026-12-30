"""
Ways to show a sample
=====================

The same sample, once per row. Each function draws at a height *y*, so a row can hold any
of them, also several.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)
sample = np.concatenate([rng.normal(0, 1, 90), rng.normal(5, 0.7, 50)])
rows = {
    "dots": lambda y: mck.dots(ax, y, sample, alpha=0.4),
    "jitter": lambda y: mck.dots(ax, y, sample, spread="jitter"),
    "swarm": lambda y: mck.dots(ax, y, sample, spread="swarm"),
    "heat strip": lambda y: mck.heat_strip(ax, y, sample),
    "violin": lambda y: mck.violin(ax, y, sample),
    "half a violin": lambda y: mck.violin(ax, y - 0.4, sample, side="high"),
}
fig, ax = plt.subplots(layout="constrained")
for y, draw in zip(mck.set_rows(ax, rows), rows.values(), strict=True):
    draw(y)
plt.show()
