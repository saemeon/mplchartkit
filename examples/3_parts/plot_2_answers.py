"""
Answers from no to yes
======================

Answers on a scale of five steps. With *pivot_side* "both", the neutral ones lie half
below zero and half above, so the bars show to which side a group leans.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

import mplchartkit as mck

groups = ["Pupils", "Students", "Parents", "Teachers"]
steps = np.arange(0.5, 6)  # the answers 1 to 5 as bins
parts = [
    [0.05, 0.1, 0.2, 0.35, 0.3],
    [0.1, 0.15, 0.3, 0.3, 0.15],
    [0.2, 0.3, 0.2, 0.2, 0.1],
    [0.3, 0.3, 0.25, 0.1, 0.05],
]
names = ["No", "Rather no", "Neutral", "Rather yes", "Yes"]
colors = ["C3", "#e99a9a", "0.85", "#9cc3e0", "C0"]

fig, ax = plt.subplots(layout="constrained")
look = {"kind": "bar", "pivot": 3, "pivot_side": "both", "colors": colors}
mck.shares(ax, groups, steps, parts, labels=names, **look)
ax.axhline(0, color="black", linewidth=0.8)
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set_title("Should school start later?")
fig.legend(loc="outside upper center", ncols=5)
plt.show()
