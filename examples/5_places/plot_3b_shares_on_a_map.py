"""
Shares on a map
===============

Each bar holds all people of a country, split by how long they travel to work. Those above
half an hour go up from the line, the others down, so a high bar means long ways. The numbers
are made up.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import mplchartkit as mck

europe = json.loads(Path("europe.json").read_text())
rng = np.random.default_rng(4)
names = ["Iceland", "Ireland", "Norway", "Finland", "Germany", "Poland", "France"]
names += ["Portugal", "Spain", "Italy", "Romania", "Greece", "Ukraine"]
places = {name: europe[name]["place"] for name in names}
borders = [border for country in europe.values() for border in country["borders"]]
edges = [0, 15, 30, 45, np.inf]
labels = ["Below 15 minutes", "15 to 30", "30 to 45", "45 and more"]

fig, ax = plt.subplots(layout="constrained", figsize=(7, 7.5))
ax.add_collection(PolyCollection(borders, facecolors="0.93", edgecolors="white"))
ax.set(xlim=(2500, 5950), ylim=(1400, 5400), aspect="equal")
ax.axis("off")
for name, small in mck.axes_at(ax, places, size=(16, 52)).items():
    minutes = rng.gamma(4, rng.uniform(5, 11), 1000)
    part = np.histogram(minutes, edges)[0] / 1000
    look = {"kind": "bar", "width": 0.9, "labels": labels}
    parts = mck.shares(small, [0], edges, [part], pivot=30, **look)
    small.axhline(0, color="black", linewidth=0.8)
    small.set(ylim=(-1, 1))
    small.set_title(name, fontsize="small", pad=1)
handles, _ = small.get_legend_handles_labels()
fig.legend(handles=handles, loc="outside lower center", ncols=4)
ax.set_title("Time to work")
plt.show()
