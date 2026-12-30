"""
Contributions on a map
======================

What makes a day in one country different from the average day: more of some things to the
right of the line, less of others to the left. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())

rng = np.random.default_rng(6)
names = ["Iceland", "Ireland", "Norway", "Finland", "Germany", "Poland", "France"]
names += ["Portugal", "Spain", "Italy", "Romania", "Greece", "Ukraine"]
places = {name: europe[name]["place"] for name in names}
things = ["Meals", "Friends", "Sport", "Reading"]
borders = [border for country in europe.values() for border in country["borders"]]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7.5))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
for name, small in mck.axes_at(ax, places, size=(66, 16)).items():
    south = (3400 - places[name][1]) / 2000
    typical = np.array([25, 15, -12, -18]) * south
    minutes = typical + rng.normal(0, 6, 4)
    parts = mck.contributions(
        small, [0], [minutes], labels=things, orientation="horizontal"
    )
    small.axvline(0, color="black", linewidth=0.8)
    small.set_title(name, fontsize="small", pad=1)
fig.legend(handles=[*parts.bars, parts.total], loc="outside lower center", ncols=5)
ax.set_title("Free time against the average of all, in minutes a day")
plt.show()
