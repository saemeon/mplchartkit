"""
How evenly something is shared
==============================

The people are sorted by how many books they read. Each curve shows which part of all books
the lower part of them reads; on the straight line, everyone reads the same number.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

rng = np.random.default_rng(5)
books = {"Retired": rng.gamma(3, 5, 500), "Working": rng.gamma(0.9, 7, 500)}

fig, ax = plt.subplots(layout="constrained", figsize=(5, 5))
ax.plot([0, 1], [0, 1], color="0.6", linewidth=1)
for name, count in books.items():
    part = np.insert(np.cumsum(np.sort(count)), 0, 0) / count.sum()
    ax.plot(np.linspace(0, 1, len(part)), part, label=name)
for axis in (ax.xaxis, ax.yaxis):
    axis.set_major_formatter(PercentFormatter(1))
ax.set(
    xlim=(0, 1), ylim=(0, 1), xlabel="Part of the people", ylabel="Part of the books"
)
ax.legend(loc="upper left")
plt.show()
