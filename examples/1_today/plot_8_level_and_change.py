"""
Level and change
================

Where each group is today, and how far it came within a year. Dots on the upper right are high
and still rise.
"""

import matplotlib.pyplot as plt

visits = {
    "Library": (52, 6),
    "Pool": (38, -4),
    "Museum": (21, 3),
    "Zoo": (64, -2),
    "Cinema": (45, -9),
    "Theatre": (17, -1),
}

fig, ax = plt.subplots(layout="constrained")
for name, (level, change) in visits.items():
    ax.plot(level, change, "o", color="C2" if change > 0 else "C3")
    ax.annotate(name, (level, change), (6, 4), textcoords="offset points")
ax.axhline(0, color="black", linewidth=0.8)
ax.margins(0.15)
ax.set(xlabel="Visits today, in thousands", ylabel="Change within a year, in thousands")
plt.show()
