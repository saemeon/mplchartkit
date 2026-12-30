"""
Charts beside a map
===================

Places can also lie beside the map, where a chart has more room. A line leads from each chart
to its city. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())

cities = {
    "Reykjavik": (2825, 4902), "Dublin": (3240, 3473),
    "Lisbon": (2670, 1950), "Oslo": (4363, 4090),
    "Helsinki": (5140, 4210), "Warsaw": (5070, 3290), "Athens": (5530, 1770),
}  # fmt: skip
beside = {
    "Reykjavik": (1500, 4850), "Dublin": (1500, 3650), "Lisbon": (1500, 2450),
    "Oslo": (7000, 5000), "Helsinki": (7000, 4000),
    "Warsaw": (7000, 3000), "Athens": (7000, 2000),
}  # fmt: skip
mildest = {
    "Reykjavik": 6, "Dublin": 10, "Lisbon": 17, "Oslo": 6,
    "Helsinki": 6, "Warsaw": 9, "Athens": 19,
}  # fmt: skip
swing = {
    "Reykjavik": 6, "Dublin": 5, "Lisbon": 6, "Oslo": 11,
    "Helsinki": 12, "Warsaw": 11, "Athens": 9,
}  # fmt: skip
months = np.arange(1, 13)
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
spread = 2.5 * np.array([-1.64, -0.67, 0, 0.67, 1.64])
borders = [border for country in europe.values() for border in country["borders"]]

fig, ax = plt.subplots(layout="constrained", figsize=(9, 6))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
ax.set(xlim=(700, 7800), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
charts = mck.axes_at(ax, beside, size=(100, 58), axis_off=False)
for name, small in charts.items():
    ax.plot(*zip(cities[name], beside[name], strict=True), color="0.5", linewidth=0.8)
    ax.plot(*cities[name], "o", color="C3", markersize=4)
    middle = mildest[name] - swing[name] * np.cos((months - 1.5) / 12 * 2 * np.pi)
    mck.fan(small, months, levels, middle[:, np.newaxis] + spread, color="C3")
    small.set_title(name, fontsize="small", loc="left", pad=2)
    small.set_xticks([1, 4, 7, 10], ["Jan", "Apr", "Jul", "Oct"])
    small.tick_params(labelsize="x-small", length=2)
    small.spines[["top", "right"]].set_visible(False)
ax.set_title("Temperature over the year, in °C")
plt.show()
