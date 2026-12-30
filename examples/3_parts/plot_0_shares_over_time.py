"""
Many late, or a few?
====================

The shares of the trains that are less than 1 minute late, 1 to 3 minutes and more. An
average hides whether all trains are late or a few.
"""

import matplotlib.pyplot as plt
import numpy as np

import mplchartkit as mck

rng = np.random.default_rng(5)
months = np.arange("2019-01", "2026-01", dtype="datetime64[M]").astype("datetime64[D]")
time = np.arange(len(months))
wave = 2 + 4 * np.exp(-(((time - 44) / 12) ** 2))
delays = rng.normal(0, 1.5, (len(months), 200)) + rng.gamma(
    2, wave[:, np.newaxis] / 2, (len(months), 200)
)

edges = [-np.inf, 1, 3, np.inf]
counts = np.array([np.histogram(month, edges)[0] for month in delays])

fig, ax = plt.subplots(layout="constrained")
names = ["Below 1 minute", "1 to 3 minutes", "Above 3 minutes"]
colors = ["C0", "0.85", "C3"]
mck.shares(ax, months, edges, counts / counts.sum(axis=1, keepdims=True), colors=colors)
ax.set(ylim=(0, 1), title="Share of trains by their delay")
handles = [plt.Rectangle((0, 0), 1, 1, color=color) for color in colors]
ax.legend(handles[::-1], names[::-1], loc="upper left")
ax.margins(x=0)
plt.show()
