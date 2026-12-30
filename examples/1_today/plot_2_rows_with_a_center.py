"""
A scale for each row
====================

With a *center*, rows of different units can stand in one chart. The rain is in % of a
normal month, around 100; the others are differences from it, around 0. The numbers are
the true ones, so the x axis has none.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(18)
styles = {
    "Today": {"color": "C3", "number": "right"},
    "A year ago": {"color": "0.4", "marker": "D"},
}

fig, ax = plt.subplots(layout="constrained", figsize=(6.4, 3.8))
rows = mck.Rows(ax, center=0, marker_styles=styles, number_format="{:.1f}")
for name, center, width in [
    ("Temperature", 0, 2),
    ("Hours of sun", 0, 1),
    ("Rain", 100, 12),
]:
    past = rng.normal(center, width, 80)
    box = np.quantile(past, [0.05, 0.25, 0.5, 0.75, 0.95])
    today = {"Today": past[-1], "A year ago": past[-13]}
    own = {"center": center} if center else {}
    rows.add(
        name,
        box=box,
        markers=today,
        labels={"box": "Last 80 months"},
        color="0.8",
        **own,
    )
fig.legend(loc="outside upper center", ncols=3)
plt.show()
