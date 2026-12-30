"""
Beside a table
==============

A table of `mpltablekit <https://github.com/saemeon/mpltablekit>`_
stands beside the rows, and
`mplfigurekit <https://github.com/saemeon/mplfigurekit>`_ writes the title and
the source around both.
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
numbers = pd.DataFrame(
    {
        "Median": [np.median(sample) for sample in samples.values()],
        "Over 10": [np.mean(sample > 10) * 100 for sample in samples.values()],
    },
    index=list(samples),
)

fig, ax = plt.subplots(FigureClass=mfk.Figure, figsize=(7, 3.6))
fig.subplots_adjust(left=0.32, right=0.97, bottom=0.16, top=0.78)
y = mck.set_rows(ax, samples)
for place, sample in zip(y, samples.values(), strict=True):
    mck.violin(ax, place, sample, color="C0", alpha=0.4, peak=0.25, height=0.9)
    mck.box(ax, place, np.quantile(sample, [0.25, 0.5, 0.75]), height=0.2, color="C0")
ax.tick_params(labelleft=False)
ax.set_xlabel("Minutes")
ax.spines[["top", "right", "left"]].set_visible(False)

formats = {"Median": "{:.1f}", "Over 10": "{:.0f} %"}
table = mtk.table(numbers, ax=ax, formats=formats, fontsize=10, edges="open")
table.cells[:, :].set(height=1.6)
table.header[0].rule("below")
table.artist.auto_set_column_width(range(3))
mtk.align_beside(table, ax, y, pad=6)

fig.set_title("Cairo waits longest")
fig.set_subtitle("Waiting time for a bus, with the middle half as a box")
fig.set_source("Made-up data")
plt.show()
