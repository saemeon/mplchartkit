"""Small charts at places of another one, e.g. on a map."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np
from matplotlib.axes import Axes
from matplotlib.transforms import Affine2D, ScaledTranslation

if TYPE_CHECKING:
    from collections.abc import Hashable, Mapping

    from matplotlib.backend_bases import RendererBase
    from matplotlib.transforms import Bbox


class _AxesAt(Axes):
    """Axes at a place of another one, which is only there while its place is in view."""

    _parent: Axes | None = None
    _place: tuple[float, float] | None = None

    def _is_in_view(self) -> bool:
        parent: Any = self._parent
        if parent is None or self._place is None:
            return True
        to_axes = parent.transData + parent.transAxes.inverted()
        with np.errstate(all="ignore"):
            at = to_axes.transform(self._place)
        return bool(np.all((at >= -1e-6) & (at <= 1 + 1e-6)))

    def draw(self, renderer: RendererBase) -> None:
        if self._is_in_view():
            super().draw(renderer)

    def get_tightbbox(self, renderer: Any = None, **kwargs: Any) -> Bbox | None:
        return super().get_tightbbox(renderer, **kwargs) if self._is_in_view() else None


def axes_at(
    ax: Axes,
    places: Mapping[Hashable, tuple[Any, Any]],
    *,
    size: tuple[float, float] = (60, 30),
    sharex: bool = True,
    sharey: bool = True,
    axis_off: bool = True,
    **kwargs: Any,
) -> dict[Hashable, Axes]:
    """Return a small axes at each place, e.g. to draw a chart on each region of a map.

    The axes stay at their places when the limits or the size of the figure change, and
    keep their size. One whose place is out of view is not drawn.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes with the places, e.g. a map, a grid of tiles or the points of a scatter
        plot. Its limits grow to hold the places, unless they are set.
    places : dict
        Middle of each small axes by its name, as x and y in the data of *ax*.
    size : tuple of float
        Width and height of each axes in points.
    sharex, sharey : bool
        If True, all small axes have the same limits, so that they can be compared. What
        sets limits, as `Rows` and `set_rows` do, sets them for all: the last one counts.
    axis_off : bool
        If True, the axes have no lines and ticks, and a background only with a
        *facecolor*.
    **kwargs
        Passed to `~matplotlib.axes.Axes.inset_axes`, e.g. *facecolor*.
    """
    width, height = size
    if width <= 0 or height <= 0:
        raise ValueError(f"size must be positive, not {size}")
    points = {}
    for name, (x, y) in places.items():
        ax.xaxis.update_units([x])
        ax.yaxis.update_units([y])
        points[name] = float(ax.convert_xunits(x)), float(ax.convert_yunits(y))
        if not np.all(np.isfinite(points[name])):
            raise ValueError(f"the place of {name!r} is missing")
    if points:
        ax.update_datalim(list(points.values()))
        ax.autoscale_view()

    figure = ax.get_figure(root=True)
    inches = Affine2D().scale(1 / 72) + figure.dpi_scale_trans  # ty: ignore
    bounds = (-width / 2, -height / 2, width, height)
    found: dict[Hashable, Axes] = {}
    if not {"projection", "polar", "axes_class"} & kwargs.keys():
        kwargs["axes_class"] = _AxesAt
    first = None
    for name, point in points.items():
        small = ax.inset_axes(
            bounds,
            transform=inches + ScaledTranslation(*point, ax.transData),  # ty: ignore
            sharex=first if sharex else None,
            sharey=first if sharey else None,
            **kwargs,
        )
        if isinstance(small, _AxesAt):
            small._parent, small._place = ax, point
        if axis_off and {"facecolor", "fc"} & kwargs.keys():
            small.set(xticks=[], yticks=[])
            small.spines[:].set_visible(False)
        elif axis_off:
            small.set_axis_off()
        first = first or small
        found[name] = small
    return found
