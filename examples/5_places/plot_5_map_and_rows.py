"""
A map next to rows
==================

Rows compare better than a map, and a map shows better where. Side by side, the colour links
them. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())

rng = np.random.default_rng(2)
regions = {
    "North": ["Iceland", "Norway", "Sweden", "Finland"],
    "Middle": ["Ireland", "Germany", "Poland", "Austria"],
    "South": ["Portugal", "Spain", "Italy", "Greece"],
}
colors = {"North": "C0", "Middle": "C2", "South": "C1"}
color_of = {name: colors[region] for region in regions for name in regions[region]}
sizes = {"width_ratios": [1.2, 1]}

fig, (left, right) = plt.subplots(
    ncols=2, layout="constrained", figsize=(9, 5), gridspec_kw=sizes
)
y = mck.set_rows(left, color_of)
for at, (name, color) in zip(y, color_of.items(), strict=True):
    dinner = 18.2 + 2.8 * (5000 - europe[name]["place"][1]) / 3000
    times = dinner + rng.gamma(4, 0.3, 300) - 1.2
    mck.violin(left, at, times, color=color, alpha=0.5)
    mck.box(left, at, np.quantile(times, [0.25, 0.5, 0.75]), height=0.2, color=color)
left.xaxis.set_major_formatter("{x:.0f}:00")
left.spines[["top", "right"]].set_visible(False)
left.set_title("When people have dinner")

for name, country in europe.items():
    face = color_of.get(name, "0.9")
    alpha = 0.6 if name in color_of else 1
    right.add_collection(
        PolyCollection(country["borders"], facecolors=face, edgecolors="w", alpha=alpha)
    )
right.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
right.axis("off")
plt.show()
