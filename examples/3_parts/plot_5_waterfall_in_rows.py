"""
A waterfall in rows
===================

With `set_rows`, the bars run to the side and long names have room.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

steps = {
    "Walk to the stop": 6,
    "Wait": 4,
    "Bus": 18,
    "Change to the train": 5,
    "Train": 22,
    "Shortcut through the park": -3,
    "Door to door": np.nan,
}

fig, ax = plt.subplots(layout="constrained")
y = mck.set_rows(ax, steps)
look = {"totals": [-1], "number_format": "{:+g}", "colors": ("C0", "C2", "0.4")}
mck.waterfall(ax, y, list(steps.values()), orientation="horizontal", **look)
ax.set_xlabel("Minutes")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
