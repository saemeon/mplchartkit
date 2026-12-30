"""
Rows with markers
=================

`Rows` keeps the rows of a chart together: it finds the limits, with room for the numbers,
and draws the markers and one legend for all.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(5)
styles = {
    "Today": {"color": "C3", "number": "right"},
    "A year ago": {"color": "0.4", "marker": "D"},
}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.8))
rows = mck.Rows(ax, marker_styles=styles, number_format="{:.0f}°")
for name, middle in {"Oslo": 6, "Bern": 9, "Rome": 16}.items():
    past = rng.normal(middle, 3, 200)
    today = {"Today": past[-1], "A year ago": past[0]}
    rows.add(name, violin=past, markers=today, labels={"violin": "Last 200 days"})
ax.set_xlabel("Temperature")
fig.legend(loc="outside upper center", ncols=3)
plt.show()
