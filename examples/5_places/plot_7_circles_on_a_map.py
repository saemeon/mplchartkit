"""
Circles on a map
================

The area of a circle shows how many, the colour how much. Large circles are drawn first, so
that small ones stay in sight. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

europe = json.loads(Path("europe.json").read_text())
borders = [border for country in europe.values() for border in country["borders"]]
trains = {
    "Germany": (900, 71), "France": (700, 78), "Italy": (520, 69), "Spain": (430, 84),
    "Poland": (330, 74), "Sweden": (190, 81), "Austria": (260, 92), "Norway": (80, 86),
    "Finland": (90, 83), "Portugal": (110, 75), "Greece": (30, 62), "Ireland": (50, 88),
    "Romania": (140, 58),
}  # fmt: skip
names = sorted(trains, key=lambda name: -trains[name][0])
x, y = zip(*(europe[name]["place"] for name in names), strict=True)
number, on_time = zip(*(trains[name] for name in names), strict=True)

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
dots = ax.scatter(x, y, number, on_time, cmap="viridis", alpha=0.85, edgecolor="white")
fig.colorbar(dots, shrink=0.5, label="Trains on time in %")
ax.legend(
    *dots.legend_elements("sizes", num=3),
    title="Trains a day",
    labelspacing=1.9,
    handletextpad=1.5,
    loc="upper right",
)
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
plt.show()
