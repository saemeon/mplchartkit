"""
Flows from parts to parts
=========================

A Sankey diagram from smooth bands: how people came to work ten years ago, and how the same
people come today. The bands are ``fill_between`` with a curve in the shape of an S.
"""

import matplotlib.pyplot as plt
import numpy as np

ways = ["Car", "Train", "Bike", "Foot"]
people = np.array([[34, 9, 7, 2], [3, 19, 3, 1], [1, 1, 10, 1], [1, 1, 3, 4]])
gap = 4
left = np.cumsum(people.sum(axis=1) + gap) - people.sum(axis=1)
right = np.cumsum(people.sum(axis=0) + gap) - people.sum(axis=0)
x = np.linspace(0, 1, 60)
rise = (1 - np.cos(np.pi * x)) / 2

fig, ax = plt.subplots(layout="constrained")
for i, start in enumerate(left):
    for j, end in enumerate(right):
        low = start + people[i, :j].sum()
        high = end + people[:i, j].sum()
        middle = low + (high - low) * rise
        ax.fill_between(
            x, middle, middle + people[i, j], color=f"C{i}", alpha=0.5, lw=0
        )
for starts, sizes, at, side in [
    (left, people.sum(1), 0, "right"),
    (right, people.sum(0), 1, "left"),
]:
    ax.bar(at, sizes, 0.03, starts, color="0.3")
    for way, start, size in zip(ways, starts, sizes, strict=True):
        words = f"{way} {size}"
        ax.text(
            at - 0.04 if at == 0 else at + 0.04,
            start + size / 2,
            words,
            ha=side,
            va="center",
        )
ax.invert_yaxis()
ax.set_xlim(-0.25, 1.25)
ax.axis("off")
ax.set_title("The way to work of 100 people, in 2015 and in 2025")
plt.show()
