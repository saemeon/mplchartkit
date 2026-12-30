"""
Contributions over time
=======================

What each part adds to a total, up from zero or down. The line is the sum of the parts.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(8)
months = np.arange("2024-01", "2026-01", dtype="datetime64[M]").astype("datetime64[D]")
season = np.cos(np.arange(24) / 12 * 2 * np.pi)
water = {
    "Rain": 6 + 2 * season + rng.normal(0, 1.5, 24),
    "Melting snow": np.clip(-6 * np.cos(np.arange(24) / 12 * 2 * np.pi + 1), 0, None),
    "Evaporation": -3.5 + 3 * season,
    "Drinking water": np.full(24, -4.0),
}

fig, ax = plt.subplots(layout="constrained")
colors = ["C0", "C9", "C1", "C3"]
mck.contributions(
    ax, months, np.transpose(list(water.values())), labels=list(water), colors=colors
)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Change of the water in a lake, in cm a month")
fig.legend(loc="outside lower center", ncols=3)
plt.show()
