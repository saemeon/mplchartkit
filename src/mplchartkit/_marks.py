"""Marks in a row: each function draws one thing at a height of the axes.

They draw only with ``fill_between``, ``plot``, ``vlines`` and dots, so that other programs
can read the artists of a figure, e.g. to turn it into an interactive chart.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, NamedTuple

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.markers import MarkerStyle

from mplchartkit import _calc
from mplchartkit._swarm import Swarm

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from matplotlib.axes import Axes
    from matplotlib.collections import LineCollection, PathCollection, PolyCollection
    from matplotlib.lines import Line2D
    from numpy.typing import ArrayLike, NDArray


class BoxParts(NamedTuple):
    """Artists of a `box`; *whiskers* is empty for a box of three numbers."""

    box: PolyCollection
    median: Line2D
    whiskers: list[Line2D]


class ViolinParts(NamedTuple):
    """Artists of a `violin`; *quantiles* is None without them."""

    violin: PolyCollection
    quantiles: LineCollection | None


class RaincloudParts(NamedTuple):
    """Artists of a `raincloud`."""

    violin: PolyCollection
    box: BoxParts
    dots: PathCollection


def band(
    ax: Axes, y: float, low: Any, high: Any, *, height: float = 0.6, **kwargs: Any
) -> PolyCollection:
    """Draw a bar from one value to another.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row.
    low, high : float or date
        Ends of the bar.
    height : float
        Thickness of the bar, in units of the y axis.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties, e.g. *color* and *label*.

    Returns
    -------
    matplotlib.collections.PolyCollection
        The bar.
    """
    return _fill(ax, [low, high], y - height / 2, y + height / 2, **kwargs)


def box(
    ax: Axes,
    y: float,
    numbers: Sequence[Any] | ArrayLike,
    *,
    height: float = 0.5,
    color: Any = None,
    median_color: Any = "white",
    **kwargs: Any,
) -> BoxParts:
    """Draw a box from finished numbers.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row.
    numbers : sequence of float or date
        Lower quartile, median and upper quartile; or five numbers, with the ends of
        the whiskers around them.
    height : float
        Thickness of the box, in units of the y axis.
    color : color, optional
        Colour of the box and the whiskers. If None, the next one of the colour cycle.
    median_color : color
        Colour of the line at the median.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties of the box, e.g. *label*.

    Returns
    -------
    BoxParts
        The box, the line at the median and the whiskers.
    """
    ends = as_numbers(ax, numbers)
    if len(ends) not in (3, 5):
        raise ValueError(f"a box takes 3 or 5 numbers, not {len(ends)}")
    if np.isnan(ends).any():
        raise ValueError(f"a number of the box is missing: {ends.tolist()}")
    if np.any(np.diff(ends) < 0):
        raise ValueError(f"the numbers of a box must ascend, not {ends.tolist()}")
    lower, median, upper = ends if len(ends) == 3 else ends[1:4]
    body = band(ax, y, lower, upper, height=height, color=color, **kwargs)
    color = color_of(body)
    look: dict[str, Any] = {
        "linewidth": 1.0,
        "solid_capstyle": "butt",
        "zorder": body.get_zorder(),
    }
    tails = [(ends[0], lower), (upper, ends[4])] if len(ends) == 5 else []
    whiskers = [ax.plot(tail, [y, y], color=color, **look)[0] for tail in tails]
    look |= {"linewidth": 1.5, "zorder": body.get_zorder() + 0.1}
    edges = [y - height / 2, y + height / 2]
    (line,) = ax.plot([median, median], edges, color=median_color, **look)
    return BoxParts(body, line, whiskers)


def violin(
    ax: Axes,
    y: float,
    sample: ArrayLike | None = None,
    *,
    curve: tuple[ArrayLike, ArrayLike] | None = None,
    side: Literal["both", "low", "high"] = "both",
    height: float = 0.8,
    peak: float | None = None,
    bw_adjust: float = 1,
    part: tuple[Any, Any] = (None, None),
    quantiles: Sequence[float] = (),
    line_color: Any = "white",
    **kwargs: Any,
) -> ViolinParts:
    """Draw the density of a sample, or a finished density.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row; for a half, the line it stands on or hangs from.
    sample : array-like, optional
        Values; missing ones are left out. Their density comes from
        `matplotlib.mlab.GaussianKDE` and ends at the lowest and the highest value.
    curve : tuple of array-like, optional
        Ascending values and the density at each of them, instead of a *sample*; missing
        densities are left out. On a log axis, a bell needs the density of the logs.
    side : {"both", "low", "high"}
        Whether to draw the whole violin, or the half below or above *y*.
    height : float
        Thickness of what is drawn, in units of the y axis, where the density is *peak*.
    peak : float, optional
        Density drawn with the full *height*. If None, the highest one of this violin.
        With the same value for several violins, their areas can be compared.
    bw_adjust : float
        Factor for the bandwidth of the density of a *sample*. Less than 1 shows more
        detail, more than 1 is smoother.
    part : tuple
        Lowest and highest value to draw, None for an open end: (None, 0) is the part
        below zero. The *peak* stays that of the whole density, so parts of one *sample*
        fit together.
    quantiles : sequence of float
        Levels of the quantiles to mark with a line, e.g. 0.5 for the median. Those of a
        *curve* come from its area. Those outside the *part* are left out.
    line_color : color
        Colour of the lines at the *quantiles*.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties, e.g. *color* and *label*.

    Returns
    -------
    ViolinParts
        The violin and the lines at the quantiles.
    """
    if (sample is None) == (curve is None):
        raise TypeError("a violin takes either a sample or a curve")
    if side not in ("both", "low", "high"):
        raise ValueError(f"side must be 'both', 'low' or 'high', not {side!r}")
    at: Any = []
    if curve is None:
        values = _clean(ax, sample)
        x, density = _calc.get_density(values, bw_adjust)
        at = np.quantile(values, quantiles) if len(quantiles) else at
    else:
        x, density = as_numbers(ax, curve[0]), _calc.as_floats(curve[1])
        if density.shape != x.shape:
            raise ValueError(
                f"{len(x)} values of a curve need as many densities, not {density.size}"
            )
        if np.any(np.diff(x) < 0):
            raise ValueError("the values of a curve must ascend")
        seen = np.isfinite(density)
        x, density = x[seen], density[seen]
        if not len(x):  # nothing to draw
            x, density = np.zeros(1), np.zeros(1)
    top = np.max(density, initial=0) if peak is None else _calc.check_peak(peak)
    # a density of zero everywhere is a flat line
    thickness = density / top * height if top > 0 else density
    ends = [
        i if end is None else as_numbers(ax, [end])[0]
        for i, end in zip((x[0], x[-1]), part, strict=True)
    ]
    low, high = max(ends[0], x[0]), min(ends[1], x[-1])
    inside = (x > low) & (x < high)
    shown = np.array([low, *x[inside], high]) if low < high else x[:0]
    drawn = np.interp(shown, x, thickness)
    below, above = {"both": (0.5, 0.5), "low": (1, 0), "high": (0, 1)}[side]
    body = _fill(ax, shown, y - below * drawn, y + above * drawn, **kwargs)
    if not len(quantiles):
        return ViolinParts(body, None)
    if curve is not None:
        steps = np.diff(x) * (density[1:] + density[:-1]) / 2
        area = np.append(0, np.cumsum(steps))
        at = np.interp(np.asarray(quantiles) * area[-1], area, x)
    at = at[(at >= low) & (at <= high)]
    thick = np.interp(at, x, thickness)
    look: dict[str, Any] = {"color": line_color, "linewidth": 1.5}
    look["zorder"] = body.get_zorder() + 0.1
    return ViolinParts(
        body, ax.vlines(at, y - below * thick, y + above * thick, **look)
    )


def heat_strip(
    ax: Axes,
    y: float,
    sample: ArrayLike | None = None,
    *,
    bins: int | str | ArrayLike = 20,
    histogram: tuple[ArrayLike, ArrayLike] | None = None,
    height: float = 0.6,
    color: Any = None,
    alpha: float | tuple[float, float] = (0.1, 0.9),
    label: str | None = None,
    **kwargs: Any,
) -> list[PolyCollection]:
    """Draw a sample as a strip that is darker where more values fall.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row.
    sample : array-like, optional
        Values; missing ones are left out.
    bins : int, str or array-like
        Number of bins of the *sample*, a rule such as "auto", or their ascending edges,
        as in `numpy.histogram`. A wide bin is not darker for its width.
    histogram : tuple of array-like, optional
        Counts and the edges of their bins, as `numpy.histogram` returns them, instead
        of a *sample*. Bins of unequal width need densities instead of counts.
    height : float
        Thickness of the strip, in units of the y axis.
    color : color, optional
        Colour of the strip. If None, the next one of the colour cycle.
    alpha : float or tuple of float
        Opacity near a count of zero, and at the highest count; one number is the
        latter. A bin without values is not drawn.
    label : str, optional
        Text in the legend, beside the darkest bin.
    **kwargs
        `~matplotlib.collections.PolyCollection` properties of each bin, e.g. *zorder*.

    Returns
    -------
    list of matplotlib.collections.PolyCollection
        The bins that have values, from the lowest.
    """
    if (sample is None) == (histogram is None):
        raise TypeError("a heat strip takes either a sample or a histogram")
    if histogram is None:
        edges: Any = bins if np.ndim(bins) == 0 else as_numbers(ax, bins)
        histogram = np.histogram(_clean(ax, sample), edges)
    counts, edges = _calc.as_floats(histogram[0]), as_numbers(ax, histogram[1])
    if len(edges) != len(counts) + 1:
        raise ValueError(
            f"{len(counts)} counts need {len(counts) + 1} edges, not {len(edges)}"
        )
    if np.any(np.diff(edges) <= 0):
        raise ValueError("the edges of a heat strip must ascend")
    if sample is not None and np.ndim(bins):
        # wide bins get more values, so the strip shows how dense these are
        counts = counts / np.diff(edges)
    top = np.max(counts, initial=0)
    pale, dark = alpha if isinstance(alpha, tuple | list) else (min(0.1, alpha), alpha)
    drawn: list[PolyCollection] = []
    for i in np.flatnonzero(counts > 0).tolist():
        look = {"height": height, "color": color, **kwargs}
        opacity = pale + (dark - pale) * counts[i] / top
        # a short number, for programs that write the colours of a figure to a file
        look["alpha"] = round(float(opacity), 3)
        if label is not None and i == np.argmax(counts):
            look["label"] = label
        drawn.append(band(ax, y, edges[i], edges[i + 1], **look))
        color = color_of(drawn[0])
    return drawn


def dots(
    ax: Axes,
    y: float,
    sample: ArrayLike,
    *,
    spread: Literal["swarm", "jitter"] | ArrayLike | None = None,
    side: Literal["both", "low", "high"] = "both",
    height: float = 0.6,
    s: float = 9,
    rng: np.random.Generator | None = None,
    **kwargs: Any,
) -> PathCollection:
    """Draw each value of a sample as a dot.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row.
    sample : array-like
        Values; missing ones are left out.
    spread : {"swarm", "jitter"} or array-like, optional
        How the dots leave the middle of the row: side by side where they would overlap,
        which shows how many there are; at random, for too many dots for that; or by
        finished distances in units of the y axis, one per value. If None, they stay on
        one line.
    side : {"both", "low", "high"}
        Whether a swarm or the jitter lies around *y*, or stands on it or hangs from it.
    height : float
        Thickness of the row that a swarm or the jitter may fill, in units of the y
        axis. A swarm that needs more is pressed together, so that its dots overlap.
        For more than about 10,000 values it is slow, too: use jitter.
    s : float
        Area of a dot in points squared, as in `~matplotlib.axes.Axes.scatter`.
    rng : numpy.random.Generator, optional
        Source of the jitter. If None, each call gives the same places.
    **kwargs
        Properties of `~matplotlib.axes.Axes.scatter`, e.g. *color*, *marker* and
        *label*. A swarm takes one *s*, and *color* instead of *c*.

    Returns
    -------
    matplotlib.collections.PathCollection
        The dots; a `Swarm` for this spread.
    """
    x = as_numbers(ax, sample)
    keep = np.isfinite(x)
    if side not in ("both", "low", "high"):
        raise ValueError(f"side must be 'both', 'low' or 'high', not {side!r}")
    # a marker without a face, like "|", is nothing but its line
    if MarkerStyle(kwargs.get("marker") or "o").is_filled():
        kwargs = without_edge(kwargs)
    if not keep.all():
        kwargs = {name: _keep(name, value, keep) for name, value in kwargs.items()}
        s = _keep("s", s, keep)
    if isinstance(spread, str) and spread not in ("swarm", "jitter"):
        raise ValueError(
            f"spread must be 'swarm', 'jitter' or distances, not {spread!r}"
        )
    if isinstance(spread, str) and spread == "swarm":
        if "c" in kwargs or np.ndim(s):
            raise TypeError("a swarm takes one size s, and color instead of c")
        return _add_swarm(
            ax,
            Swarm.from_values(x[keep], y, height, s, side, **_with_color(ax, kwargs)),
        )
    if spread is None:
        moved: Any = np.zeros(len(x))
    elif isinstance(spread, str):
        rng = np.random.default_rng(0) if rng is None else rng
        low, high = {"both": (-0.5, 0.5), "low": (-1, 0), "high": (0, 1)}[side]
        moved = rng.uniform(low * height, high * height, len(x))
    else:
        moved = np.asarray(spread, dtype=float)
        if moved.shape != x.shape:
            raise ValueError(
                f"{len(x)} values need as many distances, not {moved.size}"
            )
    return ax.scatter(x[keep], y + moved[keep], s=s, **kwargs)


def _keep(name: str, value: Any, keep: NDArray[np.bool_]) -> Any:
    """Return a property without its entries for missing values."""
    colors = {"color", "facecolor", "facecolors", "fc", "edgecolor", "edgecolors", "ec"}
    others = {"c", "s", "linewidth", "linewidths", "lw", "alpha"}
    if name not in colors | others or isinstance(value, str):
        return value
    # three numbers can be one colour
    if (
        name in colors
        and np.ndim(value) == 1
        and not isinstance(next(iter(value)), str)
    ):
        return value
    if np.ndim(value) == 0 or len(value) != len(keep):
        return value
    return np.asarray(value)[keep]


def raincloud(
    ax: Axes,
    y: float,
    sample: ArrayLike,
    *,
    box_levels: Sequence[float] = (0.05, 0.25, 0.5, 0.75, 0.95),
    spread: Literal["swarm", "jitter"] | None = "swarm",
    height: float = 0.8,
    peak: float | None = None,
    s: float = 9,
    color: Any = None,
    label: str | None = None,
) -> RaincloudParts:
    """Draw a sample as half a violin above a box above its dots.

    For another look, change the artists it returns, or call `violin`, `box` and `dots`
    one by one.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    y : float
        Middle of the row.
    sample : array-like
        Values; missing ones are left out.
    box_levels : sequence of float
        Three or five levels of the quantiles that make the box. Its whiskers end at the
        outer ones, so say in the chart which ones they are.
    spread : {"swarm", "jitter"}, optional
        How the dots leave their line, as in `dots`.
    height : float
        Thickness of the whole, in units of the y axis.
    peak : float, optional
        Density drawn with the full height of the half violin, as in `violin`. That is
        half of *height*, so areas compare among rainclouds.
    s : float
        Area of a dot in points squared.
    color : color, optional
        Colour of all parts. If None, the next one of the colour cycle.
    label : str, optional
        Text in the legend, beside the violin.

    Returns
    -------
    RaincloudParts
        The half violin, the box and the dots.
    """
    x = _clean(ax, sample)
    look: dict[str, Any] = {"color": color, "alpha": 0.5}
    if label is not None:
        look["label"] = label
    cloud = violin(ax, y, x, side="high", height=height / 2, peak=peak, **look).violin
    color = color_of(cloud)
    numbers = box(
        ax,
        y - 0.1 * height,
        np.quantile(x, box_levels),
        height=0.12 * height,
        color=color,
    )
    rain = dots(
        ax, y - 0.34 * height, x, spread=spread, height=0.32 * height, s=s, color=color
    )
    return RaincloudParts(cloud, numbers, rain)


def _fill(ax: Axes, x: Any, low: Any, high: Any, **kwargs: Any) -> PolyCollection:
    kwargs = without_edge(kwargs)
    if kwargs.get("color", "") is None:  # `fill_between` takes None as no colour
        del kwargs["color"]
    return ax.fill_between(x, low, high, **kwargs)


def without_edge(kwargs: Mapping[str, Any]) -> dict[str, Any]:
    """Add a line width of zero, unless an edge is asked for."""
    edge = any(
        kwargs.get(name) is not None for name in ("edgecolor", "edgecolors", "ec")
    )
    width = {"linewidth", "linewidths", "lw"} & kwargs.keys()
    return dict(kwargs) if edge or width else {"linewidth": 0, **kwargs}


def color_of(area: Any) -> Any:
    """Return the colour of an area without its opacity, or of its edge if hollow."""
    face = area.get_facecolor()
    return to_rgb(face[0] if len(face) else area.get_edgecolor()[0])


def as_numbers(ax: Axes, values: Any) -> NDArray[np.float64]:
    """Return values, e.g. dates, as numbers of the x axis, NaN for missing ones."""
    hidden = np.ma.getmaskarray(values) if np.ma.isMaskedArray(values) else None
    values = values if hidden is None else np.asarray(values)
    ax.xaxis.update_units(values)
    numbers = np.asarray(ax.xaxis.convert_units(values), dtype=float).ravel()
    return numbers if hidden is None else np.where(hidden.ravel(), np.nan, numbers)


def _clean(ax: Axes, sample: Any) -> NDArray[np.float64]:
    x = as_numbers(ax, sample)
    return x[np.isfinite(x)]


def _with_color(ax: Axes, kwargs: dict[str, Any]) -> dict[str, Any]:
    """Add the next colour of the cycle if none is given, as ``scatter`` does."""
    if {"color", "facecolor", "facecolors", "array"} & {
        k for k, v in kwargs.items() if v is not None
    }:
        return kwargs
    probe = ax.scatter([], [])
    color = probe.get_facecolor()
    probe.remove()
    return {**kwargs, "color": color}


def _add_swarm(ax: Axes, swarm: Swarm) -> Swarm:
    x = swarm._x
    swarm.set_offset_transform(ax.transData)
    ax.add_collection(swarm, autolim=False)
    if len(x):
        half = swarm._height / 2
        ax.update_datalim([(np.min(x), swarm._y - half), (np.max(x), swarm._y + half)])
        ax.autoscale_view()
    return swarm
