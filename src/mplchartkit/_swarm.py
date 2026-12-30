"""The dots of a swarm, which find their places from the size of the axes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

import numpy as np
from matplotlib.collections import PathCollection
from matplotlib.markers import MarkerStyle
from matplotlib.transforms import IdentityTransform

if TYPE_CHECKING:
    from numpy.typing import NDArray


class Swarm(PathCollection):
    """Dots in a row, side by side where they would overlap.

    The places depend on the size of the axes and on its limits, so they are worked out
    anew whenever the dots are drawn or `get_offsets` is called.

    The class is made as a `~matplotlib.collections.PathCollection`, as matplotlib does for
    an entry of a legend; `from_values` makes one that finds its places.
    """

    _x: NDArray[np.float64] = np.empty(0)
    _y: float = 0
    _height: float = 0
    _side: Literal["both", "low", "high"] = "both"
    _placed: tuple[NDArray[np.float64], NDArray[np.float64]] | None = None
    _placing: bool = False

    @classmethod
    def from_values(
        cls,
        x: NDArray[np.float64],
        y: float,
        height: float,
        s: float,
        side: Literal["both", "low", "high"] = "both",
        marker: Any = "o",
        **kwargs: Any,
    ) -> Swarm:
        """Make a swarm of values.

        Parameters
        ----------
        x : numpy.ndarray
            Values of the dots, as numbers of the x axis.
        y : float
            Middle of the row.
        height : float
            Most thickness of the swarm, in units of the y axis. One that needs more is
            pressed together, so that its dots overlap.
        s : float
            Area of a dot in points squared.
        side : {"both", "low", "high"}
            Whether the swarm lies around *y*, hangs from it or stands on it.
        marker : marker style
            Shape of the dots, which are packed as circles.
        **kwargs
            `~matplotlib.collections.PathCollection` properties.
        """
        style = MarkerStyle(marker)
        shape = style.get_path().transformed(style.get_transform())
        offsets = np.column_stack([x, np.full(len(x), y)])
        swarm = cls((shape,), sizes=(s,), offsets=offsets, **kwargs)
        swarm.set_transform(IdentityTransform())
        swarm._x, swarm._y, swarm._height, swarm._side = x, y, height, side
        return swarm

    def get_offsets(self) -> Any:
        """Return the places of the dots for the current size and limits of the axes."""
        # reading the limits can make matplotlib ask for the places again
        if self.axes is not None and len(self._x) and not self._placing:
            self._placing = True
            try:
                self._place()
            finally:
                self._placing = False
        return super().get_offsets()

    def _place(self) -> None:
        ax: Any = self.axes
        _ = ax.viewLim  # bring limits that autoscale up to date
        middle = np.column_stack([self._x, np.full(len(self._x), self._y)])
        pixels = ax.transData.transform(middle)
        unit = abs(
            ax.transData.transform([[self._x[0], self._y + 1]])[0, 1] - pixels[0, 1]
        )
        dot = np.sqrt(self.get_sizes()[0]) * ax.get_figure(root=True).dpi / 72
        given = np.append(pixels[:, 0], [unit, dot])
        if self._placed is None or not np.array_equal(self._placed[0], given):
            one_side = self._side != "both"
            moved = pack(pixels[:, 0], dot, one_side) / unit
            if one_side:  # the lowest dots touch the line
                moved = (moved + dot / 2 / unit) * (1 if self._side == "high" else -1)
            room = self._height if one_side else self._height / 2
            widest = np.abs(moved).max()
            if widest > room:
                moved *= room / widest
            self._placed = given, moved
        self.set_offsets(
            middle + np.column_stack([np.zeros(len(middle)), self._placed[1]])
        )


def pack(
    along: NDArray[np.float64], dot: float, one_side: bool = False
) -> NDArray[np.float64]:
    """Return how far each dot moves across the row so that none overlap.

    From the lowest value to the highest, each dot takes the free place nearest to the
    middle: the middle itself, or a place where it touches an earlier dot. On *one_side*,
    no dot goes below the middle.
    """
    moved = np.zeros(len(along))
    order = np.argsort(along, kind="stable")
    values = along[order]
    placed = np.zeros(len(along))
    first = np.searchsorted(values, values - dot, side="right")
    for i, start in enumerate(first):
        others = placed[start:i]
        # a dot touches another one if their centres are one diameter apart
        reach = np.sqrt(np.maximum(dot**2 - (values[start:i] - values[i]) ** 2, 0))
        places = np.concatenate([[0.0], others + reach, others - reach])
        if one_side:
            places = places[places >= 0]
        overlaps = np.abs(places[:, np.newaxis] - others) < reach - 1e-9 * dot
        free = places[~overlaps.any(axis=1)]
        placed[i] = free[np.argmin(np.abs(free))]
    moved[order] = placed
    return moved
