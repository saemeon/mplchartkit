"""
Inside a table
==============

``plot_column`` of `mpltablekit <https://github.com/saemeon/mpltablekit>`_
gives each cell an axes of its own, all with the same limits. The kit draws into them, as
into any axes: today's value over the past, or a fan over the year.
"""

import matplotlib.pyplot as plt
import mplfigurekit as mfk
import mpltablekit as mtk
import numpy as np
import pandas as pd

import mplchartkit as mck

rng = np.random.default_rng(3)
waits = {"Bern": 4, "Oslo": 6, "Rome": 9, "Cairo": 11}
samples = {city: rng.gamma(mean / 2, 2, 150) for city, mean in waits.items()}
weeks = np.arange(52)
levels = [0.05, 0.25, 0.5, 0.75, 0.95]
season = {city: mean + np.sin(weeks / 8 + mean) for city, mean in waits.items()}
cells = pd.DataFrame(
    {
        "Today": [sample[-1] for sample in samples.values()],
        "Within the last 150 days": list(samples.values()),
        "Over the year": list(season.values()),
    },
    index=list(samples),
)


def draw_past(ax, sample):
    """Draw a sample, its middle half and its last value."""
    mck.violin(ax, 0, sample, color="C0", alpha=0.4, peak=0.25, height=0.9)
    mck.box(ax, 0, np.quantile(sample, [0.25, 0.5, 0.75]), height=0.2, color="C0")
    ax.plot(sample[-1], 0, "o", color="C3", markersize=5)


def draw_year(ax, middle):
    """Draw a fan around the weekly median."""
    spread = np.array([-2.5, -1, 0, 1.2, 3.5])
    mck.fan(ax, weeks, levels, middle[:, np.newaxis] + spread, color="C0")


fig, ax = plt.subplots(FigureClass=mfk.Figure, figsize=(7, 3.6), layout="constrained")
ax.axis("off")
table = mtk.table(
    cells, ax=ax, formats={"Today": "{:.1f}"}, theme="minimal", bbox=(0, 0, 1, 1)
)
table.plot_column("Within the last 150 days", draw_past, pad=3)
table.plot_column("Over the year", draw_year, pad=3)

fig.set_title("Waiting time for a bus, in minutes")
fig.set_source("Made-up data")
plt.show()
