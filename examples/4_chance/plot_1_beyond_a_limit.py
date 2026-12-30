"""
The chance beyond a limit
=========================

The darker *part* of a density is the chance that a value lies beyond the limit, here to
miss a train that leaves in 15 minutes.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(7)
ways = {
    "On foot": rng.normal(13.5, 0.8, 2000),
    "By bus": rng.gamma(9, 1.1, 2000) + 2,
    "By bike": rng.gamma(12, 0.55, 2000) + 3,
}
limit = 15

fig, ax = plt.subplots(layout="constrained")
look = {"side": "high", "height": 0.85, "color": "C0"}
for y, times in zip(mck.set_rows(ax, ways), ways.values(), strict=True):
    foot = y - 0.4
    mck.violin(ax, foot, times, alpha=0.35, **look)
    mck.violin(ax, foot, times, part=(limit, None), **look)
    late = np.mean(times > limit)
    ax.text(28, y, f"{late:.0%} too late", ha="right", va="center")
ax.axvline(limit, color="0.4", linewidth=1, linestyle="--")
ax.set(xlim=(4, 28.5), xlabel="Minutes to the station")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(left=False)
plt.show()
