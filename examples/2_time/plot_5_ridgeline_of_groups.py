"""
Two groups in a ridgeline
=========================

With an array of the shape (rows, groups, x), the hills of the groups share a foot.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

x = np.linspace(-6, 9, 200)
middle = np.array([[0, 0.3], [0.5, 1.2], [1, 2.6], [1.2, 4]])
hills = np.exp(-((x - middle[..., np.newaxis]) ** 2) / 2)

fig, ax = plt.subplots(layout="constrained")
mck.ridge(
    ax, x, hills, labels=["2020", "2021", "2022", "2023"], groups=["Morning", "Noon"]
)
ax.legend()
plt.show()
