"""
Contributions in rows
=====================

Why one group is above the average and another below: the parts to the left and to the
right of zero, and a dot for their sum.
"""

import matplotlib.pyplot as plt

import mplchartkit as mck

parts = ["Sleep", "Way to work", "Sport", "Screens"]
values = {
    "Mia": [0.6, -0.2, 0.5, -0.1],
    "Ben": [-0.4, 0.3, 0.4, -0.2],
    "Lea": [0.2, -0.5, -0.1, 0.1],
    "Tom": [-0.7, -0.1, -0.3, -0.4],
}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.4))
y = mck.set_rows(ax, values)
mck.contributions(
    ax, y, list(values.values()), labels=parts, orientation="horizontal", width=0.5
)
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("Mood against the average of all, in points")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(left=False)
fig.legend(loc="outside upper center", ncols=5)
plt.show()
