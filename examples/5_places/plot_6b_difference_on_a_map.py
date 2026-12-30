"""
Difference from one place
=========================

Each country has the colour of its difference from one of them, here Germany: blue has more,
red has less, and pale is alike. The country itself has a black border. The numbers are made
up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

europe = json.loads(Path("europe.json").read_text())
hours = {name: 1500 + (5000 - c["place"][1]) / 4 for name, c in europe.items()}
reference = "Germany"

borders, difference = [], []
for name, country in europe.items():
    borders += country["borders"]
    difference += [hours[name] - hours[reference]] * len(country["borders"])
limit = max(map(abs, difference))

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
countries = PolyCollection(borders, array=difference, cmap="RdBu", edgecolors="white")
countries.set_clim(-limit, limit)
ax.add_collection(countries)
own = europe[reference]["borders"]
ax.add_collection(PolyCollection(own, facecolors="none", edgecolors="black"))
fig.colorbar(countries, shrink=0.5, label=f"Hours of sun a year against {reference}")
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
plt.show()
