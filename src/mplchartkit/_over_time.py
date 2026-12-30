"""Charts of a distribution over time: boxes, fan, shares, heatmap, ridgeline.

Each one takes finished numbers as arrays, with one row per time, and draws them on an
axes. The titles, the zero line and the format of the ticks stay with the caller.
"""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

import matplotlib as mpl
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import (
    BoundaryNorm,
    LinearSegmentedColormap,
    ListedColormap,
    Normalize,
    to_rgb,
    to_rgba,
)
from matplotlib.container import BarContainer
from matplotlib.patches import Patch

from mplchartkit import _calc
from mplchartkit._edge_labels import label_edges
from mplchartkit._marks import as_numbers, color_of, violin, without_edge

if TYPE_CHECKING:
    from collections.abc import Sequence

    from matplotlib.artist import Artist
    from matplotlib.axes import Axes
    from matplotlib.collections import LineCollection, PolyCollection, QuadMesh
    from matplotlib.lines import Line2D
    from mplfigurekit._line_labels import LineLabels
    from numpy.typing import ArrayLike, NDArray


class BoxesParts(NamedTuple):
    """Artists of `boxes`; *whiskers* is None for boxes of three numbers."""

    boxes: list[PolyCollection]
    medians: LineCollection
    whiskers: LineCollection | None


class FanParts(NamedTuple):
    """Artists of a `fan`, the widest band first, and its *scale* for a colorbar.

    The *handles* are for a legend: ``ax.legend(handles=parts.handles)`` shows each band
    as dark as it looks above the wider ones. A legend without them shows all bands alike.
    """

    bands: list[PolyCollection]
    median: Line2D | None
    scale: ScalarMappable
    labels: LineLabels | None
    handles: list[Artist]


class SharesParts(NamedTuple):
    """Artists of `shares`, one per bin, and their *scale* for a colorbar.

    The *scale* is None if the bins have gaps or fewer than two finite edges.
    """

    bins: list[PolyCollection] | list[BarContainer]
    scale: ScalarMappable | None
    labels: LineLabels | None


class RidgeParts(NamedTuple):
    """Artists of a `ridge`, row by row and group by group, and the feet of the rows.

    *quantiles* is empty without them.
    """

    areas: list[PolyCollection]
    lines: list[Line2D]
    y: NDArray[np.float64]
    quantiles: list[LineCollection]


def boxes(
    ax: Axes,
    x: ArrayLike,
    numbers: ArrayLike,
    *,
    width: ArrayLike | None = None,
    color: Any = None,
    median_color: Any = "white",
    **kwargs: Any,
) -> BoxesParts:
    """Draw upright boxes side by side from finished numbers.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Middle of each box: times, or numbers or names.
    numbers : array-like
        One row per *x* with the lower quartile, the median and the upper quartile; or
        five numbers, with the ends of the whiskers around them. Where one is missing,
        there is no box.
    width : float or array-like, optional
        Width of the boxes in units of the x axis, i.e. days for dates. If None, 0.6 of
        the smallest distance between two *x*.
    color : color, optional
        Colour of the boxes and the whiskers. If None, the next one of the colour cycle.
    median_color : color
        Colour of the lines at the medians.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties of the boxes, e.g. *label*.

    Returns
    -------
    BoxesParts
        The boxes, the lines at the medians and the whiskers.
    """
    at = as_numbers(ax, x)
    ends = _calc.get_ends(numbers, len(at))
    columns = ends.shape[1]
    lower, median, upper = ends.T if columns == 3 else ends.T[1:4]
    wide: Any = 0.6 * np.min(_calc.get_gaps(at)) if width is None else np.asarray(width)
    low, high = at - wide / 2, at + wide / 2
    drawn = []
    for i in range(len(at)):
        look: dict[str, Any] = without_edge(kwargs)
        if color is not None and "facecolor" not in kwargs:
            look["color"] = color
        if i:  # one entry in the legend for all
            look.pop("label", None)
        across = [low[i], high[i]]
        drawn.append(ax.fill_between(across, lower[i], upper[i], **look))
        color = color_of(drawn[0])
    order = drawn[0].get_zorder()
    whiskers = None
    if columns == 5:
        tails = np.append(ends[:, 0], upper), np.append(lower, ends[:, 4])
        look = {"color": color, "linewidth": 1, "zorder": order}
        whiskers = ax.vlines(np.tile(at, 2), *tails, **look)
    look = {"color": median_color, "linewidth": 1.5, "zorder": order + 0.1}
    return BoxesParts(drawn, ax.hlines(median, low, high, **look), whiskers)


def fan(
    ax: Axes,
    x: ArrayLike,
    levels: ArrayLike,
    values: ArrayLike,
    *,
    color: Any = None,
    alpha: float | None = None,
    edge_labels: bool | Sequence[str] = False,
    **kwargs: Any,
) -> FanParts:
    """Draw quantiles as bands around the median that darken towards it.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Times, or numbers or names.
    levels : array-like
        Levels of the quantiles, between 0 and 1. Each one below 0.5 needs its partner
        above, e.g. 0.1 and 0.9. The median, 0.5, is drawn if it is among them.
    values : array-like
        Quantiles, with one row per *x* and one column per level.
    color : color, optional
        Colour of the bands and the median. If None, the next one of the colour cycle.
    alpha : float, optional
        Opacity of each band. If None, chosen so that the middle is equally dark for
        any number of bands.
    edge_labels : bool or sequence of str
        If True, the levels at the right end of the bands, instead of a legend or a
        colorbar; a sequence gives other texts, from the lowest level. Labels that would
        overlap move apart. Needs mplfigurekit.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties of the bands.

    Returns
    -------
    FanParts
        The bands and the median, a scale for ``fig.colorbar``, and *handles* for a legend.
    """
    at = as_numbers(ax, x)
    levels, values = _calc.get_quantiles(levels, values, len(at))
    pairs = len(levels) // 2
    alpha = _calc.get_opacity(pairs, _calc.DARKEST) if alpha is None else alpha
    bands = []
    for i in range(pairs):
        name = f"Middle {100 * (levels[-1 - i] - levels[i]):.4g}%"
        look: dict[str, Any] = {"label": name, "alpha": alpha, **without_edge(kwargs)}
        if color is not None:
            look["color"] = color
        bands.append(ax.fill_between(at, values[:, i], values[:, -1 - i], **look))
        color = color_of(bands[0])

    median = None
    if len(levels) % 2:
        look = {"color": color, "linewidth": 1.2, "label": "Median"}
        look["zorder"] = bands[0].get_zorder() + 0.1
        (median,) = ax.plot(at, values[:, pairs], **look)

    # a block of the colorbar is as dark as the bands that overlap there
    blocks = []
    for low, high in pairwise(levels):
        depth = np.sum((levels[:pairs] <= low) & (levels[::-1][:pairs] >= high))
        blocks.append(to_rgba(color, 1 - (1 - alpha) ** depth))
    scale = ScalarMappable(BoundaryNorm(levels, len(blocks)), ListedColormap(blocks))
    texts = None
    if not isinstance(edge_labels, np.bool_ | bool) or edge_labels:
        names = [f"{100 * level:.4g}%" for level in levels]
        names = names if isinstance(edge_labels, np.bool_ | bool) else list(edge_labels)
        texts = label_edges(ax, at, values, names)
    handles: list[Artist] = [
        Patch(color=to_rgba(color, 1 - (1 - alpha) ** (i + 1)), label=band.get_label())
        for i, band in enumerate(bands)
    ]
    if median is not None:
        handles.append(median)
    return FanParts(bands, median, scale, texts, handles)


def shares(
    ax: Axes,
    x: ArrayLike,
    edges: ArrayLike,
    values: ArrayLike,
    *,
    pivot: float | None = None,
    pivot_side: Literal["high", "low", "both"] = "high",
    kind: Literal["area", "step", "bar"] = "area",
    width: ArrayLike | None = None,
    colors: Sequence[Any] | str | None = None,
    labels: Sequence[str] | None = None,
    y: float | None = None,
    height: float = 0.8,
    edge_labels: bool | Sequence[str] = False,
    **kwargs: Any,
) -> SharesParts:
    """Draw the shares of bins stacked on each other, or away from a pivot.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Times, or numbers or names. A step or a bar starts at its *x*; a bar at a name
        has it in its middle.
    edges : array-like
        Edges of the bins, one more than there are bins, or a pair for each bin. The
        outer ones may be infinite.
    values : array-like
        Shares, with one row per *x* and one column per bin. Where one is missing, the
        whole *x* stays empty; an empty bin has the share 0.
    pivot : float, optional
        Value at which the stack splits: the bins below it go down from zero, the
        others up. If None, all go up.
    pivot_side : {"high", "low", "both"}
        Where the bin with the *pivot* inside goes: above zero, below, or half and half.
        Say it in the chart, since each choice moves the zero line.
    kind : {"area", "step", "bar"}
        Whether the values are joined by lines, held up to the next *x*, or drawn as
        bars.
    width : float or array-like, optional
        Width of the bars in units of the x axis, i.e. days for dates. If None, 0.8 of
        the distance to the next *x*.
    colors : sequence of color or str, optional
        Colour of each bin from the lowest, or the name of a colormap. If None, reds
        below the *pivot* (or zero) and blues above, paler near it.
    labels : sequence of str, optional
        Text of each bin in the legend. If None, its edges.
    y : float, optional
        Middle of a row, to draw small shares in it, see `set_rows`. With a *pivot*, the
        stack splits there. If None, the y axis shows the shares.
    height : float
        Height of a share of 1 in a row, in units of the y axis.
    edge_labels : bool or sequence of str
        If True, the edges at the right end of the areas or bars, instead of a legend or
        a colorbar; a sequence gives other texts, one for each finite edge. Labels that
        would overlap move apart. Needs mplfigurekit.
    **kwargs
        Properties of the areas or bars, e.g. *alpha*.

    Returns
    -------
    SharesParts
        The areas or bars of each bin, and a scale for ``fig.colorbar``.
    """
    at = as_numbers(ax, x)
    low, high = _calc.get_bins(edges)
    values = _calc.get_shares(values, len(at), len(low))
    if kind not in ("area", "step", "bar"):
        raise ValueError(f"kind must be 'area', 'step' or 'bar', not {kind!r}")
    down = _calc.get_part_below(low, high, pivot, pivot_side)
    palette = _calc.get_bin_colors(low, high, colors, 0 if pivot is None else pivot)
    names = _calc.get_bin_names(low, high, labels)
    top = np.cumsum(values, axis=1) - (values * down).sum(axis=1)[:, np.newaxis]
    floor = top - values
    foot = 0.0
    if y is not None:
        foot = y if pivot is not None else y - height / 2
        floor, top = foot + floor * height, foot + top * height

    kwargs = without_edge(kwargs)
    gaps = _calc.get_gaps(at)
    wide: Any = 0.8 * gaps if width is None else np.asarray(width, dtype=float)
    if kind == "bar" and _calc.are_names(x):
        at = at - wide / 2
    drawn: list[Any] = []
    for i, (color, name) in enumerate(zip(palette, names, strict=True)):
        look: dict[str, Any] = {"color": color, "label": name, **kwargs}
        if kind == "bar":
            look["align"] = "edge"
            if down[i] in (0, 1):
                # a bar points away from zero, as one that is stacked by hand does
                start, end = (top, floor) if down[i] else (floor, top)
                tall = end[:, i] - start[:, i]
                drawn.append(ax.bar(at, tall, wide, start[:, i], **look))
                continue
            # one bar on each side of zero
            above = ax.bar(at, top[:, i] - foot, wide, foot, **look)
            look["label"] = "_nolegend_"
            below = ax.bar(at, floor[:, i] - foot, wide, foot, **look)
            drawn.append(BarContainer([*above, *below], label=name))
        elif kind == "area":
            drawn.append(ax.fill_between(at, floor[:, i], top[:, i], **look))
        else:  # the last value is held for one more step
            ends = np.append(at, at[-1] + gaps[-1])
            below, above = (np.append(s[:, i], s[-1, i]) for s in (floor, top))
            drawn.append(ax.fill_between(ends, below, above, step="post", **look))
    texts = None
    if not isinstance(edge_labels, np.bool_ | bool) or edge_labels:
        # below the first bin, and above each one
        heights = np.column_stack([floor[:, 0], top])
        bounds = np.append(low[0], high)
        seen = np.isfinite(bounds)
        end = at if kind == "area" else at + (gaps if kind == "step" else wide)
        names = [f"{edge:g}" for edge in bounds[seen]]
        names = names if isinstance(edge_labels, np.bool_ | bool) else list(edge_labels)
        texts = label_edges(ax, end, heights[:, seen], names)
    scale = _bin_scale(low, high, palette, kwargs.get("alpha"))
    return SharesParts(drawn, scale, texts)


def heatmap(
    ax: Axes,
    x: ArrayLike,
    edges: ArrayLike,
    values: ArrayLike,
    *,
    levels: int | ArrayLike | None = None,
    color: Any = None,
    vmax: float | None = None,
    y: ArrayLike | None = None,
    height: float = 0.8,
    **kwargs: Any,
) -> QuadMesh:
    """Draw the density of bins over time as cells, darker where it is higher.

    ``fig.colorbar`` takes the result. Its values are densities, i.e. shares divided by
    the width of their bin, so that bins of unequal width can be compared.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Times, or numbers or names, in ascending order. A cell starts at its *x* and
        ends at the next one; a cell at a name has it in its middle.
    edges : array-like
        Finite edges of the bins, one more than there are bins. For rows of different
        units, an array with the edges of each row.
    values : array-like
        Shares, with one row per *x* and one column per bin. A bin without any is not
        drawn. For several rows, an array of the shape (rows, *x*, bins).
    levels : int or array-like, optional
        Number of classes of density from zero to *vmax*, or their edges. If None, the
        colour changes continuously.
    color : color, optional
        Colour of the highest density; lower ones are more transparent. If None, the
        next one of the colour cycle.
    vmax : float, optional
        Density with the full colour. If None, the highest one.
    y : float or array-like, optional
        Middle of each row, to draw a small heatmap in each, e.g. from `set_rows`. If
        None, the y axis shows the values of the bins. If each row has its own *edges*,
        a density is the share divided by the part of the row that its bin takes.
    height : float
        Height of the heatmap in a row, from the first to the last of its *edges*.
    **kwargs
        `~matplotlib.collections.QuadMesh` properties, e.g. *cmap* instead of a *color*.

    Returns
    -------
    matplotlib.collections.QuadMesh
        The cells, also of several rows.
    """
    at, bounds = as_numbers(ax, x), np.asarray(edges, dtype=float)
    if (bounds.ndim != 1 and y is None) or not np.all(np.isfinite(bounds)):
        raise ValueError(
            "a heatmap needs finite edges, one more than there are bins; "
            "edges for each row need a y"
        )
    if np.any(np.diff(at) <= 0) or np.any(np.diff(bounds) <= 0):
        raise ValueError("the x and the edges of a heatmap must ascend")
    if y is None:
        values = _calc.as_table(values, len(at), len(bounds) - 1, "bins")
        densities = values / np.diff(bounds)
    else:
        bounds, densities = _calc.put_in_rows(len(at), bounds, values, y, height)
    density = np.ma.masked_less_equal(np.ma.masked_invalid(densities), 0)
    top = _calc.get_highest(density, vmax)

    if "norm" in kwargs:
        raise TypeError("a heatmap makes its own norm, from vmax and levels")
    cmap = kwargs.pop("cmap", None)
    if cmap is None:
        if color is None:
            probe = ax.fill_between([], [])
            color = color_of(probe)
            probe.remove()
        rgb = to_rgb(color)
        cmap = LinearSegmentedColormap.from_list("opacity", [(*rgb, 0), (*rgb, 1)])
    else:
        cmap = mpl.colormaps.get_cmap(cmap)
    norm: Normalize = Normalize(0, top)
    if levels is not None:
        steps = _calc.get_classes(levels, top)
        top = steps[-1]
        count = len(steps) - 1
        cmap = ListedColormap(cmap(np.arange(1, count + 1) / count))
        # a density on an edge belongs to the class below, as the highest one must
        norm = BoundaryNorm(np.nextafter(steps, np.inf), count)
    if density.max() > top:  # the colorbar shows that the colour stands for more, too
        cmap = cmap.copy()
        cmap.colorbar_extend = "max"  # ty: ignore[invalid-assignment]
    sides = np.append(at, at[-1] + _calc.get_gaps(at)[-1]) - (
        0.5 if _calc.are_names(x) else 0
    )
    return ax.pcolormesh(sides, bounds, density.T, cmap=cmap, norm=norm, **kwargs)


def ridge(
    ax: Axes,
    x: ArrayLike,
    densities: ArrayLike,
    *,
    labels: Sequence[str] | None = None,
    groups: Sequence[str] | None = None,
    y: ArrayLike | None = None,
    height: float = 0.9,
    peak: float | Literal["each"] | None = None,
    colors: Any = None,
    line_color: Any = None,
    quantiles: Sequence[float] = (),
    **kwargs: Any,
) -> RidgeParts:
    """Draw densities as hills in rows, the first one at the top.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Values at which the densities are given.
    densities : array-like
        Densities, with one row per hill and one column per *x*. To compare groups
        within each row, an array of the shape (rows, groups, *x*).
    labels : sequence of str, optional
        Names of the rows, written as ticks of the y axis.
    groups : sequence of str, optional
        Names of the groups in the legend.
    y : array-like, optional
        Foot of each row. If None, whole numbers down to 0.
    height : float
        Height of a hill, in units of the y axis, where the density is *peak*. Above 1,
        the hills reach into the row above; if negative, they hang down.
    peak : float or "each", optional
        Density drawn with the full *height*, or "each" for the highest one of each
        hill. If None, one that all hills share: the 99.5th percentile of the densities,
        so that a single spike does not flatten the others, but at least the top of the
        flattest hill.
    colors : color, sequence of color or str, optional
        One colour, one for each row (or group, if there are groups), or the name of a
        colormap. If None, greys that darken towards the front, or the colour cycle for
        groups.
    line_color : color, optional
        Colour of the line along each hill, or "face" for that of the hill. If None,
        white, or "face" for groups.
    quantiles : sequence of float
        Levels of the quantiles to mark with a line in each hill, e.g. 0.5 for the
        median, in the colour of the line along it.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties of the hills, e.g. *alpha*.

    Returns
    -------
    RidgeParts
        The hills, the lines along them, the feet of the rows and the marks.
    """
    along = as_numbers(ax, x)
    given, feet = _calc.get_hills(densities, len(along), labels, groups, y)
    grouped = np.ndim(densities) == 3
    rows, count = given.shape[:2]
    top = _calc.get_peak(given, peak)

    cycle = [f"C{i}" for i in range(count)]
    if grouped:
        palette = _calc.get_row_colors(cycle if colors is None else colors, count)
        # where all groups overlap, they are as dark for any number of them
        kwargs = {"alpha": _calc.get_opacity(count, _calc.DARKEST_GROUPS), **kwargs}
    else:
        palette = _calc.get_row_colors(colors, rows)
    side = "high" if height > 0 else "low"
    areas, lines, marks = [], [], []
    # the row that the hills reach into lies behind
    front = np.argsort(np.argsort(-feet if height > 0 else feet))
    for i, j in np.ndindex(rows, count):
        color = palette[j if grouped else i]
        order = 2 + (front[i] + j / count) / rows / 2
        look: dict[str, Any] = {"color": color, "zorder": order}
        if groups is not None and i == 0:
            look["label"] = groups[j]
        look |= kwargs
        edge = ("face" if grouped else "white") if line_color is None else line_color
        edge = color if edge == "face" else edge
        hill: dict[str, Any] = {
            "side": side,
            "height": abs(height),
            "peak": top or None,
        }
        hill |= {"quantiles": quantiles, "line_color": edge}
        parts = violin(ax, feet[i], curve=(along, given[i, j]), **hill, **look)
        known = np.isfinite(given[i, j])
        ridge = _calc.get_ridge(given[i, j], feet[i], height, top)
        look = {"color": edge, "linewidth": 1}
        (line,) = ax.plot(
            along[known], ridge[known], zorder=order + 0.1 / rows / count, **look
        )
        areas.append(parts.violin)
        lines.append(line)
        if parts.quantiles is not None:
            marks.append(parts.quantiles)
    if labels is not None:
        ax.set_yticks(feet, labels)
    return RidgeParts(areas, lines, feet, marks)


def _bin_scale(
    low: NDArray[np.float64],
    high: NDArray[np.float64],
    colors: list[Any],
    alpha: float | None,
) -> ScalarMappable | None:
    edges = np.append(low, high[-1])
    finite = edges[np.isfinite(edges)]
    if len(finite) < 2 or np.any(low[1:] != high[:-1]) or np.any(np.diff(finite) <= 0):
        return None
    ends = (np.isinf(edges[0]), np.isinf(edges[-1]))
    extend = {(0, 0): "neither", (1, 0): "min", (0, 1): "max", (1, 1): "both"}[ends]
    cmap = ListedColormap([to_rgba(color, alpha) for color in colors])
    return ScalarMappable(BoundaryNorm(finite, len(colors), extend=extend), cmap)
