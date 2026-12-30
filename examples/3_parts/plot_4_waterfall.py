"""
A waterfall
===========

Each change starts where the last one ended. *totals* are the bars that stand on zero: the
first one gives the level, and NaN stands for the sum so far.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

steps = {
    "Monday": 42.0,
    "Books\nreturned": 13,
    "New\nbooks": 6,
    "Books\nborrowed": -21,
    "Lost": -3,
    "Friday": np.nan,
}

fig, ax = plt.subplots(layout="constrained")
mck.waterfall(
    ax, list(steps), list(steps.values()), totals=[0, -1], number_format="{:g}"
)
ax.set_title("Books on the shelf")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
