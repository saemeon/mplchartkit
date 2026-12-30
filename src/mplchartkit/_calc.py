"""Numbers and colours behind the charts, shared by the matplotlib and plotly versions.

Nothing here draws.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

import matplotlib as mpl
import numpy as np
from matplotlib.colors import is_color_like
from matplotlib.mlab import GaussianKDE

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from numpy.typing import NDArray

#: Opacity in the middle of a fan, where all of its bands overlap.
DARKEST = 0.77
#: Opacity in a row of a ridgeline where the hills of all groups overlap.
DARKEST_GROUPS = 0.6


def put_in_rows(
    count: int, edges: NDArray[np.float64], values: Any, y: Any, height: float
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return the edges and densities of one mesh with a heatmap in each row.

    One mesh for all rows gives them one scale, and programs that read a figure can
    often take only one.
    """
    feet = np.atleast_1d(np.asarray(y, dtype=float))
    values = as_floats(values)
    values = values[np.newaxis] if values.ndim == 2 else values
    wanted = (len(feet), count, edges.shape[-1] - 1)
    if values.shape != wanted or edges.shape[:-1] not in ((), (len(feet),)):
        raise ValueError(
            f"values must have the shape {wanted}, for rows, x and bins, "
            f"not {np.shape(values)}"
        )
    if len(feet) > 1 and height > np.min(np.diff(np.sort(feet))) * (1 + 1e-9):
        raise ValueError(f"heatmaps of the height {height} overlap in these rows")
    own = np.broadcast_to(edges, (len(feet), edges.shape[-1]))
    whole = own[:, -1:] - own[:, :1]
    unit = whole if edges.ndim == 2 else np.ones_like(whole)
    sides, parts = [], []
    for i in np.argsort(feet):
        sides.append(feet[i] + ((own[i] - own[i, 0]) / whole[i] - 0.5) * height)
        parts.append(values[i] / np.diff(own[i]) * unit[i])
        parts.append(np.full((count, 1), np.nan))  # the gap to the next row
    return np.concatenate(sides), np.concatenate(parts[:-1], axis=1)


def get_ends(numbers: Any, count: int) -> NDArray[np.float64]:
    """Return the numbers of boxes: the quartiles, perhaps with whiskers around them."""
    columns = np.shape(numbers)[-1]
    if columns not in (3, 5):
        raise ValueError(f"a box takes 3 or 5 numbers, not {columns}")
    ends = as_table(numbers, count, columns, "numbers")
    if not count:
        raise ValueError("there are no boxes to draw")
    if np.any(np.diff(ends, axis=1) < 0):
        raise ValueError("the numbers of a box must ascend")
    return _empty_incomplete(ends)


def get_shares(values: Any, count: int, bins: int) -> NDArray[np.float64]:
    """Return the table of shares, without the x at which one is missing."""
    if not count:
        raise ValueError("there are no shares to draw")
    return _empty_incomplete(as_table(values, count, bins, "bins"))


def _empty_incomplete(table: NDArray[np.float64]) -> NDArray[np.float64]:
    """Return a table whose rows are complete or empty."""
    return np.where(np.isnan(table).any(axis=1, keepdims=True), np.nan, table)


def get_quantiles(
    levels: Any, values: Any, count: int
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return the levels in ascending order and their values."""
    levels = np.asarray(levels, dtype=float).ravel()
    values = as_table(values, count, len(levels), "levels")
    order = np.argsort(levels)
    levels, values = levels[order], values[:, order]
    if len(levels) < 2 or not np.allclose(levels + levels[::-1], 1):
        raise ValueError(f"the levels must pair up around 0.5, not {levels.tolist()}")
    if levels[0] < 0:
        raise ValueError(f"the levels must lie from 0 to 1, not {levels.tolist()}")
    if np.any(np.diff(levels) <= 0):
        raise ValueError(f"the levels must differ, not {levels.tolist()}")
    return levels, values


def get_opacity(count: int, darkest: float) -> float:
    """Return the opacity with which that many areas are as dark where all overlap."""
    return 1 - (1 - darkest) ** (1 / count)


def get_part_below(
    low: NDArray[np.float64],
    high: NDArray[np.float64],
    pivot: float | None,
    pivot_side: str,
) -> NDArray[np.float64]:
    """Return which part of each bin goes down from zero."""
    if pivot_side not in ("high", "low", "both"):
        raise ValueError(
            f"pivot_side must be 'high', 'low' or 'both', not {pivot_side!r}"
        )
    if pivot is None:
        return np.zeros(len(low))
    if not low[0] <= pivot <= high[-1]:
        raise ValueError(f"the pivot {pivot} must lie within the edges")
    inside = (low < pivot) & (high > pivot)
    part = {"high": 0.0, "low": 1.0, "both": 0.5}[pivot_side]
    return np.where(inside, part, (low < pivot).astype(float))


def get_highest(density: np.ma.MaskedArray, vmax: float | None) -> float:
    """Return the density with the full colour."""
    if density.count() == 0:
        raise ValueError("a heatmap needs at least one share above zero")
    return float(density.max()) if vmax is None else vmax


def get_classes(levels: Any, top: float) -> NDArray[np.float64]:
    """Return the edges of the classes of density."""
    steps = np.linspace(0, top, int(levels) + 1) if np.ndim(levels) == 0 else levels
    steps = np.asarray(steps, dtype=float)
    if len(steps) < 2 or not np.all(np.diff(steps) > 0):
        raise ValueError(
            f"levels must be a number of classes or ascending edges, not {levels}"
        )
    return steps


def get_hills(
    densities: Any,
    along: int,
    labels: Sequence[str] | None,
    groups: Sequence[str] | None,
    y: Any,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return the densities by row, group and x, and the foot of each row."""
    given = as_floats(densities)
    grouped = given.ndim == 3
    given = given if grouped else np.atleast_2d(given)[:, np.newaxis]
    if given.ndim != 3 or given.shape[2] != along:
        raise ValueError(
            f"densities must have a row per hill and {along} columns, one per x, "
            f"not the shape {np.shape(densities)}"
        )
    rows, count = given.shape[:2]
    feet = (np.arange(rows)[::-1] if y is None else np.asarray(y)).astype(float)
    if len(feet) != rows:
        raise ValueError(f"{rows} rows need as many places, not {len(feet)}")
    if groups is not None and (not grouped or len(groups) != count):
        raise ValueError(
            f"{len(groups)} groups need densities of the shape (rows, {len(groups)}, x), "
            f"not {np.shape(densities)}"
        )
    if labels is not None and len(labels) != rows:
        raise ValueError(f"{rows} rows need as many labels, not {len(labels)}")
    return given, feet


def get_peak(
    given: NDArray[np.float64], peak: float | Literal["each"] | None
) -> float | None:
    """Return the density with the full height; None if each hill has its own."""
    if peak == "each":
        return None
    if peak is not None:
        return check_peak(peak)
    tops = np.nan_to_num(given).max(axis=2)
    if not np.any(tops > 0):
        return 0.0
    return max(float(np.nanquantile(given, 0.995)), float(np.min(tops[tops > 0])))


def check_peak(peak: float) -> float:
    """Return the density with the full height, if it is one."""
    if not peak > 0:
        raise ValueError(f"peak must be a density above zero, not {peak}")
    return peak


def get_ridge(
    density: NDArray[np.float64], foot: float, height: float, peak: float | None
) -> NDArray[np.float64]:
    """Return the line along a hill; without a *peak*, its own top has the *height*."""
    top = np.max(np.nan_to_num(density), initial=0) if peak is None else peak
    return foot + density * (height / top if top > 0 else 0)


def as_table(values: Any, rows: int, columns: int, of: str) -> NDArray[np.float64]:
    table = as_floats(values)
    if table.shape != (rows, columns):
        raise ValueError(
            f"values must have the shape ({rows}, {columns}), one row per x and one "
            f"column per entry of {of}, not {table.shape}"
        )
    return table


def are_names(x: Any) -> bool:
    """Return whether an x axis has names, which stand in the middle of a cell."""
    return all(isinstance(value, str) for value in np.asarray(x).ravel()[:1])


def get_gaps(at: NDArray[np.float64]) -> NDArray[np.float64]:
    """Return the distance of each x to the next; the last one gets the median."""
    places = np.unique(at)
    if len(places) < 2:
        return np.ones(len(at))
    gaps = np.append(np.diff(places), np.median(np.diff(places)))
    return gaps[np.searchsorted(places, at)]


def get_bins(edges: Any) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return the lower and the upper edge of each bin."""
    edges = np.asarray(edges, dtype=float)
    low, high = edges.T if edges.ndim == 2 else (edges[:-1], edges[1:])
    if not len(low) or np.any(low > high) or np.any(high[:-1] > low[1:]):
        raise ValueError(f"the edges of the bins must ascend, not {edges.tolist()}")
    return low, high


def get_bin_names(
    low: NDArray[np.float64],
    high: NDArray[np.float64],
    labels: Sequence[str] | None = None,
) -> list[str]:
    if labels is not None:
        if len(labels) != len(low):
            raise ValueError(f"{len(low)} bins need as many labels, not {len(labels)}")
        return list(labels)
    names = []
    for a, b in zip(low, high, strict=True):
        if a == b:
            names.append(f"{a:g}")
        elif np.isinf(a):
            names.append(f"< {b:g}")
        else:
            names.append(f"≥ {a:g}" if np.isinf(b) else f"{a:g} to {b:g}")
    return names


def get_bin_colors(
    low: NDArray[np.float64], high: NDArray[np.float64], colors: Any, middle: float
) -> list[Any]:
    count = len(low)
    if isinstance(colors, str):
        # the palest end of a colormap barely shows
        return list(mpl.colormaps[colors](np.linspace(0.15, 1, count)))
    if colors is not None:
        if len(colors) != count:
            raise ValueError(f"{count} bins need as many colors, not {len(colors)}")
        return list(colors)
    under = int(np.sum((high <= middle) & (low < middle)))
    over = int(np.sum(low >= middle))
    # half of the colormap for each side: both start equally pale at the middle
    places = [
        *(0.5 - 0.5 * np.linspace(0.3, 0.9, under)[::-1]),
        *[0.5] * (count - under - over),
        *(0.5 + 0.5 * np.linspace(0.3, 0.9, over)),
    ]
    return list(mpl.colormaps["RdBu"](places))


def get_row_colors(colors: Any, rows: int) -> list[Any]:
    if colors is None:
        return [str(grey) for grey in np.linspace(0.75, 0.25, rows)]
    named = isinstance(colors, str) and colors in mpl.colormaps
    if named and not is_color_like(colors):  # "pink" is a colour, too
        return list(mpl.colormaps[colors](np.linspace(0.15, 1, rows)))
    if isinstance(colors, str) or (
        np.ndim(colors[0]) == 0 and not isinstance(colors[0], str)
    ):
        return [colors] * rows
    if len(colors) != rows:
        raise ValueError(f"{rows} rows need as many colors, not {len(colors)}")
    return list(colors)


def get_contributions(
    values: Any, total: Any, count: int, **looks: Any
) -> tuple[NDArray[np.float64], NDArray[np.float64] | None]:
    """Return the table of contributions and the totals, None if none are wanted."""
    values = as_floats(values)
    if values.ndim != 2:
        raise ValueError(
            "contributions need a table: one row per x, one column per part"
        )
    parts = values.shape[1]
    values = as_table(values, count, parts, "parts")
    if not values.size:
        raise ValueError("there are no contributions to draw")
    for name, given in looks.items():
        if given is not None and len(given) != parts:
            raise ValueError(f"{parts} parts need as many {name}, not {len(given)}")
    if np.ndim(total) == 0:
        if total is not None and not isinstance(total, bool | np.bool_):
            raise TypeError(
                f"total must be True, False or one number per x, not {total}"
            )
        nothing = np.isnan(values).all(axis=1)
        sums = np.where(nothing, np.nan, np.nansum(values, axis=1))
        return values, sums if total else None
    sums = as_floats(total).ravel()
    if len(sums) != count:
        raise ValueError(f"{count} x need as many totals, not {len(sums)}")
    return values, sums


def get_steps(
    values: Any, totals: Sequence[int], count: int
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.bool_]]:
    """Return the start and the end of each bar of a waterfall, and which are totals."""
    given = np.asarray(values).dtype
    values = as_floats(values).ravel()
    # sums of rounded numbers differ by a few of the smallest steps of their type
    step = np.finfo(given if given.kind == "f" else float).eps
    tolerance = max(8, len(values)) * step * np.nansum(np.abs(values))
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
            if abs(level) <= tolerance < abs(value):  # a rest of rounding
                level = 0.0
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


def check_places(at: NDArray[np.float64], x: Any) -> None:
    """Raise an error if two bars would stand at the same place, or one at none."""
    if not np.all(np.isfinite(at)):
        raise ValueError(
            f"the place of bar {np.flatnonzero(~np.isfinite(at))[0]} is missing"
        )
    if len(np.unique(at)) < len(at):
        twice = next(i for i in range(len(at)) if at[i] in at[:i])
        name = np.asarray(x).ravel()[twice]
        raise ValueError(f"{name!s} is there twice, and its bars would overlap")


def check_kinds(colors: Sequence[Any]) -> None:
    """Raise an error if the bars of a waterfall do not have three colours."""
    if isinstance(colors, str) or len(colors) != 3:
        raise ValueError(
            f"colors must be those of increases, decreases and totals, not {colors!r}"
        )


def is_horizontal(orientation: str) -> bool:
    if orientation not in ("vertical", "horizontal"):
        raise ValueError(
            f"orientation must be 'vertical' or 'horizontal', not {orientation!r}"
        )
    return orientation == "horizontal"


def get_distance(at: NDArray[np.float64]) -> float:
    """Return the smallest distance between two places."""
    return float(np.min(np.diff(np.sort(at)))) if len(at) > 1 else 1.0


def get_writer(number_format: Any) -> Callable[[float], str]:
    """Return the function that turns a number into text."""
    if not isinstance(number_format, str):
        return number_format
    if "{" in number_format:
        return number_format.format
    return lambda value: format(value, number_format)


def get_density(
    sample: NDArray[np.float64], bw_adjust: float = 1
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return places and the density of a sample at them."""
    if len(np.unique(sample)) < 2:
        raise ValueError("a density needs at least two different values")
    x = np.linspace(np.min(sample), np.max(sample), 200)
    width = GaussianKDE(sample).factor * bw_adjust
    return x, GaussianKDE(sample, width).evaluate(x)


def as_floats(values: Any) -> NDArray[np.float64]:
    """Return values as an array, NaN for masked ones."""
    if np.ma.isMaskedArray(values):
        return values.astype(float).filled(np.nan)
    # pandas has its own missing values; the to_numpy of others, like polars, has no dtype
    if hasattr(values, "to_numpy") and not hasattr(values, "to_pandas"):
        return values.to_numpy(dtype=float, na_value=np.nan)
    return np.asarray(values, dtype=float)
