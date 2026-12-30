"""
From where to where
===================

A matrix shows every pair of places, where curves on a map would cover each other. Rows are
the start, columns the end. The numbers are made up.
"""

import matplotlib.pyplot as plt
import numpy as np

towns = ["Airport", "Centre", "Harbour", "Park", "School", "Station"]
rng = np.random.default_rng(2)
rides = rng.poisson(np.outer([2, 9, 4, 3, 5, 10], [1.5, 8, 3, 4, 5, 9])).astype(float)
np.fill_diagonal(rides, np.nan)

fig, ax = plt.subplots(layout="constrained")
cells = ax.pcolormesh(rides, cmap="Blues", edgecolor="white", linewidth=2)
for (row, column), number in np.ndenumerate(rides):
    if np.isfinite(number):
        color = "white" if number > 50 else "black"
        place = {"ha": "center", "va": "center", "color": color}
        ax.text(column + 0.5, row + 0.5, f"{number:.0f}", **place)
ax.set_xticks(np.arange(len(towns)) + 0.5, towns)
ax.set_yticks(np.arange(len(towns)) + 0.5, towns)
ax.invert_yaxis()
ax.xaxis.tick_top()
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
fig.colorbar(cells, label="Bike rides in a day")
plt.show()
