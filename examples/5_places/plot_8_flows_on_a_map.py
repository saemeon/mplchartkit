"""
Flows on a map
==============

Each curve leads from a country to where its people travel, to the dot at its end. The wider
the curve, the more of them; it bends to its left, so both directions stay apart. The numbers
are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

europe = json.loads(Path("europe.json").read_text())
borders = [border for country in europe.values() for border in country["borders"]]
travels = [
    ("Germany", "Spain", 11), ("Germany", "Italy", 9), ("France", "Spain", 7),
    ("United Kingdom", "Spain", 12), ("United Kingdom", "Greece", 4), ("Sweden", "Greece", 2),
    ("Poland", "Italy", 3), ("Italy", "France", 5), ("Spain", "France", 4),
    ("Finland", "Norway", 1), ("Romania", "Italy", 3), ("Ireland", "Portugal", 3),
]  # fmt: skip
t = np.linspace(0, 1, 40)[:, np.newaxis]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
for start, end, people in sorted(travels, key=lambda travel: -travel[2]):
    a, b = (np.array(europe[name]["place"]) for name in (start, end))
    bend = (a + b) / 2 + 0.2 * np.array([a[1] - b[1], b[0] - a[0]])
    curve = (1 - t) ** 2 * a + 2 * t * (1 - t) * bend + t**2 * b
    ax.plot(*curve.T, color="C0", alpha=0.6, linewidth=people / 2)
    ax.plot(*b, "o", color="C0", markersize=4 + people / 2)
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
ax.set_title("Where people spend their holidays")
plt.show()
