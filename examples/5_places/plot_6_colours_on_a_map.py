"""
Colours on a map
================

One ``PolyCollection`` holds all countries, with a number for each border. Few steps of colour
are easier to read than many. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.colors import BoundaryNorm

europe = json.loads(Path("europe.json").read_text())
borders, holidays = [], []
for country in europe.values():
    days = 9 + 5 * (country["place"][1] < 3300) + len(country["borders"]) % 3
    borders += country["borders"]
    holidays += [days] * len(country["borders"])

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
steps = [8, 10, 12, 14, 16, 18]
look = {"cmap": plt.get_cmap("Blues", 7), "norm": BoundaryNorm(steps, 7)}
countries = PolyCollection(
    borders, array=np.array(holidays), edgecolors="white", **look
)
ax.add_collection(countries)
fig.colorbar(countries, shrink=0.5, label="Public holidays in a year")
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
plt.show()
