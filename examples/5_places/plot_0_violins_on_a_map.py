"""
Violins on a map
================

`axes_at` returns a small axes at each place, all with the same limits. The numbers are made
up. The borders come from `Natural Earth <https://www.naturalearthdata.com>`_ and are in
:download:`europe.json`, in kilometres. With geopandas, ``countries.plot(ax=ax)`` draws a map,
and ``countries.representative_point()`` gives the places.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())

rng = np.random.default_rng(4)
names = ["Iceland", "Norway", "Finland", "United Kingdom", "Germany", "Poland"]
names += [
    "Ukraine",
    "France",
    "Romania",
    "Portugal",
    "Spain",
    "Italy",
    "Greece",
]
places = {name: europe[name]["place"] for name in names}
borders = [border for country in europe.values() for border in country["borders"]]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7.5))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
for name, small in mck.axes_at(ax, places, size=(62, 28)).items():
    south = (5400 - places[name][1]) / 4000
    sun = 15 * rng.beta(1 + 3 * south, 3.5 - 2 * south, 200)
    mck.violin(small, 0, sun, part=(0, 15), color="C1", alpha=0.6)
    mck.box(small, 0, np.quantile(sun, [0.25, 0.5, 0.75]), height=0.2, color="C1")
    small.plot(sun[-1], 0, "o", color="black", markersize=5)
    small.set_title(name, fontsize="small", pad=0)
ax.set_title("Hours of sun today (dot), and in the last 200 days")
plt.show()
