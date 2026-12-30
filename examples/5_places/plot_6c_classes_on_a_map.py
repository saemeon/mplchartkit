"""
Classes on a map
================

Each class of numbers has one colour and a name in the legend, so the class of a country can
be read without comparing shades on a scale. The numbers are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

europe = json.loads(Path("europe.json").read_text())
rng = np.random.default_rng(2)
cups = {name: rng.uniform(0, c["place"][1] / 1000) for name, c in europe.items()}

classes = ["Less than 1", "1 to 2", "2 to 3", "3 and more"]
number = {name: np.digitize(n, [1, 2, 3]) for name, n in cups.items()}
colors = plt.get_cmap("Greens")(np.linspace(0.15, 0.85, len(classes)))

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7))
for i, (label, color) in enumerate(zip(classes, colors, strict=True)):
    borders = [
        b for name in europe if number[name] == i for b in europe[name]["borders"]
    ]
    look = {"facecolors": [color], "edgecolors": "white", "label": label}
    ax.add_collection(PolyCollection(borders, **look))
ax.legend(title="Cups of tea a day", loc="upper left", bbox_to_anchor=(0, 0.8))
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
plt.show()
