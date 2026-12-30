"""
Who gains from the flows
========================

The curves show who goes where, and the colour of a country what remains: blue countries
receive more people than they send, red ones send more. Grey countries have no flows. The
numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

europe = json.loads(Path("europe.json").read_text())
moves = [
    ("Poland", "Germany", 9), ("Romania", "Italy", 8), ("Italy", "Germany", 5),
    ("Portugal", "France", 5), ("Spain", "France", 3), ("Finland", "Sweden", 4),
    ("Ireland", "United Kingdom", 4), ("Greece", "Germany", 3), ("Germany", "Spain", 2),
]  # fmt: skip
net = {}
for start, end, people in moves:
    net[start] = net.get(start, 0) - people
    net[end] = net.get(end, 0) + people
borders, gains = [], []
for name, country in europe.items():
    borders += country["borders"]
    gains += [net.get(name, np.nan)] * len(country["borders"])
limit = max(map(abs, net.values()))
t = np.linspace(0, 1, 40)[:, np.newaxis]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
colors = plt.get_cmap("RdBu").with_extremes(bad="0.93")
gains = np.ma.masked_invalid(gains)
countries = PolyCollection(borders, array=gains, cmap=colors, edgecolors="white")
countries.set_clim(-1.5 * limit, 1.5 * limit)  # keeps the colours pale under the curves
ax.add_collection(countries)
for start, end, people in moves:
    a, b = (np.array(europe[name]["place"]) for name in (start, end))
    bend = (a + b) / 2 + 0.2 * np.array([a[1] - b[1], b[0] - a[0]])
    curve = (1 - t) ** 2 * a + 2 * t * (1 - t) * bend + t**2 * b
    ax.plot(*curve.T, color="0.25", alpha=0.7, linewidth=people / 2)
    ax.plot(*b, "o", color="0.25", markersize=4 + people / 2)
fig.colorbar(countries, shrink=0.5, label="Arrivals less departures, in thousands")
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
plt.show()
