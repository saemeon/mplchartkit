"""
Change along the distribution
=============================

How much longer the ways to work became, from the shortest to the longest: the short ones
stayed the same, the long ones grew.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

rng = np.random.default_rng(6)
then = rng.gamma(2.5, 10, 3000)
now = rng.gamma(2.2, 13, 3000)
levels = np.linspace(0.05, 0.95, 37)
change = np.quantile(now, levels) - np.quantile(then, levels)

fig, ax = plt.subplots(layout="constrained")
ax.plot(levels, change, color="C0")
ax.axhline(now.mean() - then.mean(), color="0.5", linestyle="--", linewidth=1)
ax.text(0.05, now.mean() - then.mean() + 0.2, "Change of the mean", color="0.4")
ax.axhline(0, color="black", linewidth=0.8)
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.set(xlabel="Quantile of the way to work", ylabel="Change in minutes")
plt.show()
