"""
A map of hexagons
=================

On a real map, small regions have no room. Hexagons of one size give each region the same
room, roughly at its place. Here, the colour is the mean, and the fan the year.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import RegularPolygon

import mplchartkit as mck

rng = np.random.default_rng(3)
# column and row of each country
tiles = {
    "IS": (0, 5), "NO": (3, 5), "SE": (4, 5), "FI": (5, 5),
    "IE": (0, 3), "GB": (1, 3), "DK": (3, 4), "EE": (5, 4),
    "NL": (2, 3), "DE": (3, 3), "PL": (4, 3), "LT": (5, 3),
    "FR": (2, 2), "CH": (3, 2), "AT": (4, 2), "HU": (5, 2),
    "PT": (0, 1), "ES": (1, 1), "IT": (3, 1), "HR": (4, 1), "GR": (5, 0),
}  # fmt: skip
places = {
    name: (column + row % 2 / 2, row * 0.87) for name, (column, row) in tiles.items()
}
months = np.arange(12)
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
spread = 4 * np.array([-1.64, -0.67, 0, 0.67, 1.64])

fig, ax = plt.subplots(layout="constrained", figsize=(7, 6))
colormap = plt.get_cmap("coolwarm")
for name, small in mck.axes_at(ax, places, size=(44, 26)).items():
    column, row = tiles[name]
    mean = 18 - 2.6 * row
    season = mean - (4 + column) * np.cos((months - 0.5) / 12 * 2 * np.pi)
    face = colormap((mean - 2) / 20, alpha=0.35)
    hexagon = RegularPolygon(places[name], 6, radius=0.56, color=face)
    ax.add_patch(hexagon)
    ax.annotate(name, places[name], (0, 18), textcoords="offset points", ha="center")
    mck.fan(small, months, levels, season[:, np.newaxis] + spread, color="0.2")
ax.set_aspect("equal")
ax.margins(0.12)
ax.axis("off")
ax.set_title("Temperature over the year")
plt.show()
