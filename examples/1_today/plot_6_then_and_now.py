"""
Then and now
============

Two markers in each row and a band between them show the change; the order of the rows
shows the ranking.
"""

import matplotlib.pyplot as plt

import mplchartkit as mck

speeds = {"Train": (74, 88), "Car": (62, 58), "Bike": (15, 19), "Bus": (24, 21)}
styles = {
    "2025": {"color": "C0", "number": None},
    "2015": {"color": "0.6", "number": None},
}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.2))
rows = mck.Rows(ax, marker_styles=styles)
for name, (then, now) in sorted(speeds.items(), key=lambda item: -item[1][1]):
    rows.add(name, band=(then, now), markers={"2025": now, "2015": then}, color="0.5")
ax.set_xlabel("Speed in km/h")
fig.legend(loc="outside upper center", ncols=2)
plt.show()
