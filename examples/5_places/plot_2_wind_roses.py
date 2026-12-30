"""
Wind roses on a map
===================

Other arguments of `axes_at` go to the axes, so that they can also be polar. Here, each rose
shows how often the wind comes from each side. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())

rng = np.random.default_rng(1)
names = ["Iceland", "Ireland", "Norway", "Finland", "Germany", "Belarus", "France"]
names += ["Portugal", "Spain", "Italy", "Romania"]
places = {name: europe[name]["place"] for name in names}
sides = np.arange(12) / 12 * 2 * np.pi
borders = [border for country in europe.values() for border in country["borders"]]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7.5))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
roses = mck.axes_at(ax, places, size=(76, 76), projection="polar")
for name, rose in roses.items():
    rose.set(theta_zero_location="N", theta_direction=-1)
    main = np.radians(370 - places[name][0] / 27 + rng.normal(0, 30))
    often = np.exp(1.3 * np.cos(sides - main)) * rng.uniform(0.7, 1.3, 12)
    often /= often.sum()
    strong = often * rng.uniform(0.2, 0.5)
    rose.bar(sides, often - strong, width=0.45, bottom=strong, color="C0", alpha=0.5)
    rose.bar(sides, strong, width=0.45, color="C0")
    rose.plot(0, 0, "o", color="black", markersize=3)
ax.set_title("Where the wind comes from (dark: strong wind)")
plt.show()
