"""Charts of the parts of a total: how they add up, and what each contributes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, NamedTuple

import numpy as np

from mplchartkit._marks import as_floats, as_numbers, without_edge
from mplchartkit._over_time import _are_names, _gaps, _table

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from matplotlib.axes import Axes
    from matplotlib.collections import LineCollection
    from matplotlib.container import BarContainer
    from matplotlib.lines import Line2D
    from matplotlib.text import Annotation
    from numpy.typing import ArrayLike, NDArray


class ContributionsParts(NamedTuple):
    """What `contributions` drew: the bars of each part, and the line or dots of the total."""

    bars: list[BarContainer]
    total: Line2D | None


class WaterfallParts(NamedTuple):
    """What `waterfall` drew: a set of bars each, the lines between them and the numbers."""

    increases: BarContainer
    decreases: BarContainer
    totals: BarContainer
    lines: LineCollection
    numbers: list[Annotation]


def contributions(
    ax: Axes,
    x: ArrayLike,
    values: ArrayLike,
    *,
    labels: Sequence[str] | None = None,
    colors: Sequence[Any] | None = None,
    total: bool | ArrayLike = True,
    total_color: Any = "black",
    width: ArrayLike | None = None,
    orientation: Literal["vertical", "horizontal"] = "vertical",
    **kwargs: Any,
) -> ContributionsParts:
    """Draw what each part adds to a total: up from zero, or down if it is negative.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Times, or numbers or names. A bar starts at its time or number; at a name it has
        it in its middle. For horizontal bars, the middle of each row, e.g. from
        `set_rows`.
    values : array-like
        Contributions, with one row per *x* and one column per part. The first part lies
        at zero. A missing value adds nothing.
    labels : sequence of str, optional
        Name of each part in the legend.
    colors : sequence of color, optional
        Colour of each part. If None, the colour cycle.
    total : bool or array-like
        If True, the sum of the parts as a line with dots, or as dots alone at names and
        in rows. Totals of your own can differ from the sum, e.g. by a rest that no part
        explains.
    total_color : color
        Colour of the total.
    width : float or array-like, optional
        Width of the bars in units of their axis, i.e. days for dates. If None, 0.8 of
        the distance to the next *x*.
    orientation : {"vertical", "horizontal"}
        Direction of the bars.
    **kwargs
        `~matplotlib.patches.Rectangle` properties of the bars, e.g. *alpha*.
    """
    flat = _is_horizontal(orientation)
    at = _get_places(ax, x, flat)
    values, sums = _get_contributions(
        values, total, len(at), labels=labels, colors=colors
    )
    count = values.shape[1]

    known = np.nan_to_num(values)
    centred = flat or _are_names(x)
    wide: Any = width
    if width is None:  # around their middle, bars of uneven widths would overlap
        wide = 0.8 * (_get_distance(at) if centred else _gaps(at))
    wide = np.asarray(wide, dtype=float)
    starts = at - wide / 2 if centred else at
    kwargs = without_edge(kwargs)
    bars = []
    for i in range(count):
        # each part lies on the ones before it that point to the same side
        before, down = known[:, :i], known[:, i] < 0
        foot = np.where(
            down,
            np.minimum(before, 0).sum(axis=1),
            np.maximum(before, 0).sum(axis=1),
        )
        look: dict[str, Any] = {"label": "_nolegend_" if labels is None else labels[i]}
        if colors is not None:
            look["color"] = colors[i]
        bars.append(
            _draw_bars(ax, flat, starts, known[:, i], wide, foot, {**look, **kwargs})
        )

    line = None
    if sums is not None:
        middle = starts + wide / 2
        style: dict[str, Any] = {"color": total_color, "linewidth": 1.5}
        style["zorder"] = kwargs.get("zorder", 2) + 1
        style |= {"marker": "o", "markersize": 4, "label": "Total"}
        if centred:
            style["linestyle"] = "none"
        (line,) = ax.plot(*((sums, middle) if flat else (middle, sums)), **style)
    return ContributionsParts(bars, line)


def waterfall(
    ax: Axes,
    x: ArrayLike,
    values: ArrayLike,
    *,
    totals: Sequence[int] = (),
    colors: tuple[Any, Any, Any] = ("C0", "C3", "0.5"),
    labels: tuple[str, str, str] = ("Increase", "Decrease", "Total"),
    line_color: Any = "0.5",
    number_format: str | Callable[[float], str] | None = None,
    width: float = 0.7,
    orientation: Literal["vertical", "horizontal"] = "vertical",
    **kwargs: Any,
) -> WaterfallParts:
    """Draw changes as bars that each start where the last one ended.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on.
    x : array-like
        Names of the bars, or numbers for the middle of each. For horizontal bars, the
        middle of each row, e.g. from `set_rows`.
    values : array-like
        Change of each bar. At the *totals*, the level itself: a number as the first
        one, else NaN for the sum so far, or a number that must agree with it.
    totals : sequence of int
        Positions of the bars that stand on zero, e.g. ``[0, -1]`` for the first and
        the last one.
    colors : tuple of color
        Colours of increases, decreases and totals.
    labels : tuple of str
        Texts of increases, decreases and totals in the legend.
    line_color : color
        Colour of the lines from the end of a bar to the next one.
    number_format : str or callable, optional
        Format of the numbers at the ends of the bars, e.g. ``"{:+.1f}"``, or a function
        that turns a change or a total into text. If None, there are no numbers.
    width : float
        Width of the bars, as a part of the smallest distance between two.
    orientation : {"vertical", "horizontal"}
        Direction of the bars.
    **kwargs
        `~matplotlib.patches.Rectangle` properties of the bars, e.g. *alpha*.
    """
    flat = _is_horizontal(orientation)
    at = _get_places(ax, x, flat)
    starts, ends, is_total = _get_steps(values, totals, len(at))

    wide = width * _get_distance(at)
    changes = ends - starts
    kinds = (~is_total & (changes >= 0), ~is_total & (changes < 0), is_total)
    kwargs = without_edge(kwargs)
    bars, texts = [], {}
    for kind, color, label in zip(kinds, colors, labels, strict=True):
        look = {"color": color, "label": label if kind.any() else "_nolegend_"}
        look |= kwargs
        drawn = _draw_bars(
            ax, flat, at[kind] - wide / 2, changes[kind], wide, starts[kind], look
        )
        bars.append(drawn)
        if number_format is not None:
            write = (
                number_format.format
                if isinstance(number_format, str)
                else number_format
            )
            names = [write(float(change)) for change in changes[kind]]
            written = ax.bar_label(drawn, names, padding=2, fontsize="small")
            texts |= dict(zip(np.flatnonzero(kind), written, strict=True))
    numbers = [texts[i] for i in sorted(texts)]
    if numbers:
        _make_room(ax, flat, at[0], starts, ends, numbers)

    lines = ax.hlines if not flat else ax.vlines
    between = lines(
        ends[:-1], at[:-1] + wide / 2 * np.sign(np.diff(at)),
        at[1:] - wide / 2 * np.sign(np.diff(at)), color=line_color, linewidth=0.8,
    )  # fmt: skip
    return WaterfallParts(*bars, between, numbers)


def _get_contributions(
    values: Any, total: Any, count: int, **looks: Any
) -> tuple[NDArray[np.float64], NDArray[np.float64] | None]:
    """Return the table of contributions and the totals, None if none are wanted."""
    values = as_floats(values)
    if values.ndim != 2:
        raise ValueError(
            "contributions need a table: one row per x, one column per part"
        )
    parts = values.shape[1]
    values = _table(values, count, parts, "parts")
    if not values.size:
        raise ValueError("there are no contributions to draw")
    for name, given in looks.items():
        if given is not None and len(given) != parts:
            raise ValueError(f"{parts} parts need as many {name}, not {len(given)}")
    if total is None or np.ndim(total) == 0:
        nothing = np.isnan(values).all(axis=1)
        sums = np.where(nothing, np.nan, np.nansum(values, axis=1))
        return values, sums if total else None
    sums = as_floats(total).ravel()
    if len(sums) != count:
        raise ValueError(f"{count} x need as many totals, not {len(sums)}")
    return values, sums


def _get_steps(
    values: Any, totals: Sequence[int], count: int
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.bool_]]:
    """Return the start and the end of each bar of a waterfall, and which are totals."""
    given = np.asarray(values).dtype
    values = as_floats(values).ravel()
    # sums of rounded numbers differ by a few of the smallest steps of their type
    step = np.finfo(given).eps if given.kind == "f" else 0
    tolerance = max(1e-9, 8 * step) * np.nansum(np.abs(values))
    if len(values) != count or not count:
        raise ValueError(f"{count} bars need as many values, not {len(values)}")
    if any(not -count <= i < count for i in totals):
        raise ValueError(f"totals must be positions of the {count} bars")
    is_total = np.zeros(count, dtype=bool)
    is_total[list(totals)] = True
    return *_add_up(values, is_total, tolerance), is_total


def _add_up(
    values: NDArray[np.float64], is_total: NDArray[np.bool_], tolerance: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return the start and the end of each bar of a waterfall."""
    starts, ends, level = np.zeros(len(values)), np.zeros(len(values)), 0.0
    for i, value in enumerate(values.tolist()):
        if not is_total[i]:
            if not np.isfinite(value):
                raise ValueError(f"the change at position {i} is missing")
            starts[i], level = level, level + value
            level = 0.0 if abs(level) <= tolerance else level  # a rest of rounding
        elif i == 0:
            if not np.isfinite(value):
                raise ValueError("a total at the start needs a number")
            level = value
        elif not np.isnan(value) and abs(value - level) > tolerance:
            raise ValueError(
                f"the total at position {i} is {value:.10g}, but the changes lead to "
                f"{level:.10g}; add a change for the rest, or give NaN for the sum"
            )
        ends[i] = level
    return starts, ends


def _is_horizontal(orientation: str) -> bool:
    if orientation not in ("vertical", "horizontal"):
        raise ValueError(
            f"orientation must be 'vertical' or 'horizontal', not {orientation!r}"
        )
    return orientation == "horizontal"


def _get_places(ax: Axes, x: Any, flat: bool) -> NDArray[np.float64]:
    """Return the places of bars as numbers of the axis on which they stand."""
    if flat:
        ax.yaxis.update_units(x)
        at = np.asarray(ax.yaxis.convert_units(x), dtype=float).ravel()
    else:
        at = as_numbers(ax, x)
    if not np.all(np.isfinite(at)):
        raise ValueError(
            f"the place of bar {np.flatnonzero(~np.isfinite(at))[0]} is missing"
        )
    if len(np.unique(at)) < len(at):
        twice = next(i for i in range(len(at)) if at[i] in at[:i])
        name = np.asarray(x).ravel()[twice]
        raise ValueError(f"{name!s} is there twice, and its bars would overlap")
    return at


def _get_distance(at: NDArray[np.float64]) -> float:
    """Return the smallest distance between two places."""
    return float(np.min(np.diff(np.sort(at)))) if len(at) > 1 else 1.0


def _make_room(
    ax: Axes,
    flat: bool,
    place: float,
    starts: NDArray[np.float64],
    ends: NDArray[np.float64],
    numbers: list[Annotation],
) -> None:
    """Widen the limits, unless they are set, so that the numbers lie inside."""
    size: Any = numbers[0].get_fontsize()
    box = ax.get_window_extent()
    length = (box.width if flat else box.height) * 72 / ax.get_figure(root=True).dpi  # ty: ignore
    low = low_edge = min(0.0, *starts.tolist(), *ends.tolist())
    high = high_edge = max(0.0, *starts.tolist(), *ends.tolist())
    for _ in range(5):  # the room is a part of the limits, which it widens
        for number, start, end in zip(numbers, starts, ends, strict=True):
            # a character is about 0.65 of the font size wide
            wide = 0.65 * len(number.get_text()) if flat else 1.2
            room = min((wide * size + 4) / length, 0.4) * (high - low)
            if end >= start:
                high_edge = max(high_edge, end + room)
            else:
                low_edge = min(low_edge, end - room)
        low, high = low_edge, high_edge
    ax.update_datalim(
        [(low, place), (high, place)] if flat else [(place, low), (place, high)]
    )
    ax.autoscale_view()


def _draw_bars(
    ax: Axes, flat: bool, start: Any, size: Any, width: Any, foot: Any, look: Any
) -> BarContainer:
    draw = ax.barh if flat else ax.bar
    bars = draw(start, size, width, foot, align="edge", **look)
    for bar in bars.patches:  # only zero may lie at the edge of the axes
        sticky = bar.sticky_edges.x if flat else bar.sticky_edges.y
        sticky[:] = [edge for edge in sticky if edge == 0]
    return bars
