"""
Two groups in a row
===================

Each half of a violin shows one group. With the same *peak*, their areas can be compared.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(1)

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.2))
for i, y in enumerate(mck.set_rows(ax, ["2020", "2015", "2010"])):
    women, men = rng.normal(-i, 1, 200), rng.normal(0.7 - i, 1.4, 200)
    look = {"height": 0.4, "peak": 0.5}
    mck.violin(
        ax, y, women, side="high", color="C0", quantiles=[0.5], **look, label="Women"
    )
    mck.violin(ax, y, men, side="low", color="C1", quantiles=[0.5], **look, label="Men")
ax.legend(*(entries[:2] for entries in ax.get_legend_handles_labels()))
plt.show()
