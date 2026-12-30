"""
Change in each bin
==================

The upper chart shows the parts then and now, the lower one the difference: people moved from
the short nights to the longer ones.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

bins = ["Below 5", "5 to 6", "6 to 7", "7 to 8", "8 to 9", "Above 9"]
then = np.array([0.08, 0.17, 0.32, 0.27, 0.12, 0.04])
now = np.array([0.05, 0.12, 0.29, 0.32, 0.16, 0.06])
place = np.arange(len(bins))

fig, (ax, below) = plt.subplots(
    2, sharex=True, layout="constrained", height_ratios=[2, 1]
)
ax.bar(place - 0.2, then, 0.4, color="0.75", label="2015")
ax.bar(place + 0.2, now, 0.4, color="C0", label="2025")
ax.set_title("Hours of sleep per night")
ax.legend()
change = 100 * (now - then)
below.bar(place, change, color=np.where(change < 0, "C3", "C2"))
below.axhline(0, color="black", linewidth=0.8)
below.set_ylabel("Change in points")
below.set_xticks(place, bins)
ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
plt.show()
