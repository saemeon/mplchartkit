"""
Bars by group
=============

One number for each group, sorted, with the number at its bar. This is enough where the
spread within the groups does not matter; the line shows the mean of all.
"""

import matplotlib.pyplot as plt

hours = {"Reading": 0.6, "Sport": 0.9, "Cooking": 1.1, "Screens": 2.8, "Friends": 1.4}
hours = dict(sorted(hours.items(), key=lambda item: item[1]))
mean = sum(hours.values()) / len(hours)

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.2))
bars = ax.barh(list(hours), list(hours.values()), color="C0")
ax.bar_label(bars, fmt="%.1f", padding=4)
ax.axvline(mean, color="0.4", linewidth=1)
ax.set_xlabel("Hours a day")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
