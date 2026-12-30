"""The main charts of the kit drawn with plotly, for web pages and dashboards.

The functions take the same numbers as those of `mplchartkit`, add traces to a figure of
plotly and return it. The layout stays with the caller: titles, size and *hovermode*. Set
``hovermode="x unified"`` before, so that the date stands once above the values.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, Literal

import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.dates import date2num

from mplchartkit import _calc

try:
    import plotly.graph_objects as go
    from plotly.colors import qualitative, sample_colorscale
except ImportError as error:
    raise ImportError(
        "mplchartkit.plotly needs plotly: pip install mplchartkit[plotly]"
    ) from error

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from numpy.typing import ArrayLike, NDArray

__all__ = ["boxes", "contributions", "fan", "heatmap", "ridge", "shares", "waterfall"]


def boxes(
    fig: go.Figure,
    x: ArrayLike,
    numbers: ArrayLike,
    *,
    width: float | None = None,
    color: Any = None,
    number_format: str | None = None,
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw upright boxes side by side from finished numbers.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Middle of each box: times, or numbers or names.
    numbers : array-like
        One row per *x* with the lower quartile, the median and the upper quartile; or
        five numbers, with the ends of the whiskers around them. Where one is missing,
        there is no box.
    width : float, optional
        Width of the boxes in units of the x axis, i.e. days for dates. If None, chosen
        by plotly.
    color : color, optional
        Colour of the boxes. If None, the first one of the figure's template.
    number_format : str, optional
        Format of the numbers under the mouse and on the axis, as plotly writes it, e.g.
        ``".1%"``.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Box`, e.g. *mean*, with one
        number per box, or *name*.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    at, number_format = _get_x(x), _get_spec(number_format)
    ends = _calc.get_ends(numbers, len(at))
    lower, median, upper = ends.T if ends.shape[1] == 3 else ends.T[1:4]
    color = "C0" if color is None else color
    look = {
        "lowerfence": ends[:, 0],
        "upperfence": ends[:, -1],
        "whiskerwidth": 0 if ends.shape[1] == 3 else 0.5,
        "line": {"color": _to_css(fig, color), "width": 1.5},
        "fillcolor": _to_css(fig, color, 0.5),
        "width": None if width is None else width * _get_unit(at),
        "hoverinfo": "skip",
        "name": "",
        "showlegend": "name" in kwargs,
    }
    box = go.Box(x=at, q1=lower, median=median, q3=upper, **{**look, **kwargs})
    fig.add_trace(box, row=row, col=col)
    # plotly would call the ends of the whiskers minimum and maximum, which they need not
    # be, so an invisible bar answers to the mouse
    words = ["Lower quartile", "Median", "Upper quartile"]
    words = ["Lower end", *words, "Upper end"] if ends.shape[1] == 5 else words
    if box.mean is not None:
        words, ends = (
            [*words, "Mean"],
            np.column_stack([ends, _calc.as_floats(box.mean)]),
        )
    form = f":{number_format}" if number_format else ""
    lines = [f"{word}: %{{customdata[{i}]{form}}}" for i, word in enumerate(words)]
    look = {
        "marker": {"opacity": 0},
        "hoverlabel": {"bgcolor": _to_css(fig, color)},
        "hovertemplate": "<br>".join(["%{x}", *lines[::-1]]) + "<extra></extra>",
        "showlegend": False,
    }
    target = go.Bar(
        x=at, y=box.upperfence - box.lowerfence, base=box.lowerfence, **look
    )
    target.update(width=box.width, customdata=ends)
    fig.add_trace(target, row=row, col=col)
    return _format_axis(fig, "y", number_format, row, col)


def fan(
    fig: go.Figure,
    x: ArrayLike,
    levels: ArrayLike,
    values: ArrayLike,
    *,
    color: Any = None,
    alpha: float | None = None,
    number_format: str | None = None,
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw quantiles as bands around the median that darken towards it.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Times, or numbers or names.
    levels : array-like
        Levels of the quantiles, between 0 and 1. Each one below 0.5 needs its partner
        above, e.g. 0.1 and 0.9. The median, 0.5, is drawn if it is among them.
    values : array-like
        Quantiles, with one row per *x* and one column per level.
    color : color, optional
        Colour of the bands and the median. If None, the first one of the figure's
        template.
    alpha : float, optional
        Opacity of each band. If None, chosen so that the middle is equally dark for
        any number of bands.
    number_format : str, optional
        Format of the values under the mouse and on the axis, as plotly writes it, e.g.
        ``".1%"``.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Scatter` for all bands and the median.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    at, number_format = _get_x(x), _get_spec(number_format)
    levels, values = _calc.get_quantiles(levels, values, len(at))
    pairs = len(levels) // 2
    alpha = _calc.get_opacity(pairs, _calc.DARKEST) if alpha is None else alpha
    color = "C0" if color is None else color
    full, pale = _to_css(fig, color), _to_css(fig, color, alpha)

    def add(level: int, keep: slice, **look: Any) -> None:
        name = f"{100 * levels[level]:.4g}%"
        look["hovertemplate"] = _get_text(_get_date(fig), "y", number_format, name)
        look = {"mode": "lines", **look, **kwargs}
        line = go.Scatter(x=at[keep], y=values[keep, level], **look)
        fig.add_trace(line, row=row, col=col)

    for i in range(pairs):
        name = f"Middle {100 * (levels[-1 - i] - levels[i]):.4g}%"
        entry = _get_entry(fig, name, full)
        for keep in _get_runs(values[:, i] + values[:, -1 - i]):
            look = {**entry, "line": {"color": full, "width": 0}}
            add(i, keep, **{**look, "showlegend": False})
            add(-1 - i, keep, fill="tonexty", fillcolor=pale, **look)
            entry["showlegend"] = False
    if len(levels) % 2:
        line = {"color": full, "width": 2}
        add(pairs, slice(None), line=line, **_get_entry(fig, "Median", full))
    return _format_axis(fig, "y", number_format, row, col)


def shares(
    fig: go.Figure,
    x: ArrayLike,
    edges: ArrayLike,
    values: ArrayLike,
    *,
    pivot: float | None = None,
    pivot_side: Literal["high", "low", "both"] = "high",
    kind: Literal["area", "bar"] = "area",
    width: float | None = None,
    colors: Sequence[Any] | str | None = None,
    labels: Sequence[str] | None = None,
    keys: Sequence[Any] | None = None,
    number_format: str | None = ".1%",
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw the shares of bins stacked on each other, or away from a pivot.

    Bars need ``barmode="relative"``, which is set for the whole figure.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Times, or numbers or names. A bar has its *x* in its middle.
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
    kind : {"area", "bar"}
        Whether the values are joined by lines or drawn as bars.
    width : float, optional
        Width of the bars in units of the x axis, i.e. days for dates. If None, chosen
        by plotly.
    colors : sequence of color or str, optional
        Colour of each bin from the lowest, or the name of a colormap of matplotlib. If
        None, reds below the *pivot* (or zero) and blues above, paler near it.
    labels : sequence of str, optional
        Text of each bin in the legend. If None, its edges.
    keys : sequence, optional
        Value of each bin that a click gives back as *customdata*. If None, the
        *labels*.
    number_format : str, optional
        Format of the shares under the mouse and on the axis, as plotly writes it.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Scatter` or `plotly.graph_objects.Bar`.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    at, number_format = _get_x(x), _get_spec(number_format)
    low, high = _calc.get_bins(edges)
    values = _calc.get_shares(values, len(at), len(low))
    if kind not in ("area", "bar"):
        raise ValueError(f"kind must be 'area' or 'bar', not {kind!r}")
    down = _calc.get_part_below(low, high, pivot, pivot_side)
    palette = _calc.get_bin_colors(low, high, colors, 0 if pivot is None else pivot)
    names = _calc.get_bin_names(low, high, labels)
    keys = _get_keys(keys, names)
    count = len(low)
    # each bin lies on the one before it, so both stacks start at the pivot
    up = [(i, 1 - down[i]) for i in range(count) if down[i] < 1]
    under = [(i, -down[i]) for i in reversed(range(count)) if down[i] > 0]
    entries = {}
    for i, part in up + under:
        color = _to_css(fig, palette[i])
        if i in entries:
            entry = {**entries[i], "showlegend": False}
        else:  # the highest bin comes first in the legend, as in the chart
            entry = entries[i] = _get_entry(fig, names[i], color)
            entry["legendrank"] = 1000 + count - i
        look: dict[str, Any] = {
            "customdata": [keys[i]] * len(at),
            "text": values[:, i],
            "hovertemplate": _get_text(_get_date(fig), "text", number_format, names[i]),
        }
        if kind == "bar":
            wide = None if width is None else width * _get_unit(at)
            look |= {"marker": {"color": color, "line": {"width": 0}}, "width": wide}
            look |= {**entry, "textposition": "none", **kwargs}
            bars = go.Bar(x=at, y=part * values[:, i], **look)
            fig.add_trace(bars, row=row, col=col)
            continue
        look |= {"mode": "lines", "line": {"color": color, "width": 0}}
        look |= {"fillcolor": color, **entry, **kwargs}
        for j, keep in enumerate(_get_runs(values.sum(axis=1))):
            look["stackgroup"] = f"{'up' if part > 0 else 'down'} {j}"
            look["showlegend"] = look["showlegend"] and not j
            here = {**look, "text": values[keep, i]}
            here["customdata"] = look["customdata"][keep]
            area = go.Scatter(x=at[keep], y=part * values[keep, i], **here)
            fig.add_trace(area, row=row, col=col)
    if kind == "bar":
        fig.update_layout(barmode="relative")
    # 50% on the axis, not 50.0%
    ticks = number_format and re.sub(r"(\.\d+)(?=[%f])", r"\1~", number_format)
    return _format_axis(fig, "y", ticks, row, col)


def heatmap(
    fig: go.Figure,
    x: ArrayLike,
    edges: ArrayLike,
    values: ArrayLike,
    *,
    levels: int | ArrayLike | None = None,
    color: Any = None,
    vmax: float | None = None,
    labels: Sequence[str] | None = None,
    number_format: str | None = ".1%",
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw the density of bins over time as cells, darker where it is higher.

    The colours stand for densities, i.e. shares divided by the width of their bin, so
    that bins of unequal width can be compared. The text under the mouse has the share.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Times, or numbers or names, in ascending order. A cell has its *x* in its middle.
    edges : array-like
        Finite edges of the bins, one more than there are bins.
    values : array-like
        Shares, with one row per *x* and one column per bin. A bin without any is not
        drawn.
    levels : int or array-like, optional
        Number of classes of density from zero to *vmax*, or their edges. If None, the
        colour changes continuously.
    color : color, optional
        Colour of the highest density; lower ones are more transparent. If None, the
        first one of the figure's template.
    vmax : float, optional
        Density with the full colour. If None, the highest one.
    labels : sequence of str, optional
        Text of each bin under the mouse. If None, its edges.
    number_format : str, optional
        Format of the shares under the mouse, as plotly writes it.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Heatmap`, e.g. *colorscale* instead of a
        *color*, or *colorbar*.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    at, number_format = _get_x(x), _get_spec(number_format)
    bounds = np.asarray(edges, dtype=float)
    if bounds.ndim != 1 or not np.all(np.isfinite(bounds)):
        raise ValueError("a heatmap needs finite edges, one more than there are bins")
    if np.any(np.diff(bounds) <= 0) or (
        not _calc.are_names(at) and np.any(at[1:] <= at[:-1])
    ):
        raise ValueError("the x and the edges of a heatmap must ascend")
    values = _calc.as_table(values, len(at), len(bounds) - 1, "bins")
    density = np.ma.masked_invalid(values / np.diff(bounds))
    density = np.ma.masked_less_equal(density, 0)
    bottom, top = 0.0, _calc.get_highest(density, vmax)
    scale = kwargs.pop("colorscale", None)
    if levels is not None:
        steps = _calc.get_classes(levels, top)
        count = len(steps) - 1
        bottom, top = steps[0], steps[-1]
        parts = np.arange(1, count + 1) / count
        if scale is None:
            shades = [_to_css(fig, color or "C0", part) for part in parts]
        else:
            shades = sample_colorscale(scale, parts.tolist())
        # two stops at each edge, so that the colour jumps there
        stops = np.repeat((steps - bottom) / (top - bottom), 2)[1:-1]
        scale = [[stop, shades[i // 2]] for i, stop in enumerate(stops.tolist())]
    elif scale is None:
        scale = [[part, _to_css(fig, color or "C0", part)] for part in (0, 1)]
    names = _calc.get_bin_names(bounds[:-1], bounds[1:], labels)
    look: dict[str, Any] = {
        "colorscale": scale,
        "zmin": bottom,
        "zmax": top,
        "text": values.T,
        "customdata": np.repeat(np.array(names)[:, np.newaxis], len(at), axis=1),
        "hovertemplate": _get_text("%{x}<br>%{customdata}: ", "text", number_format),
        "name": "",
    }
    cells = density.T.filled(np.nan)
    mesh = go.Heatmap(x=at, y=bounds, z=cells, **{**look, **kwargs})
    return fig.add_trace(mesh, row=row, col=col)


def ridge(
    fig: go.Figure,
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
    keys: Sequence[Any] | None = None,
    number_format: str | None = None,
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw densities as hills in rows, the first one at the top.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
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
        colormap of matplotlib. If None, greys that darken towards the front, or the
        colours of the figure's template for groups.
    line_color : color, optional
        Colour of the line along each hill, or "face" for that of the hill. If None,
        white, or "face" for groups.
    keys : sequence, optional
        Value of each row that a click gives back as *customdata*. If None, the
        *labels*.
    number_format : str, optional
        Format of the *x* under the mouse and on the axis, as plotly writes it.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Scatter` for all hills.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    along, number_format = _get_x(x), _get_spec(number_format)
    given, feet = _calc.get_hills(densities, len(along), labels, groups, y)
    grouped = np.ndim(densities) == 3
    rows, count = given.shape[:2]
    top = _calc.get_peak(given, peak)
    if grouped:
        cycle = [f"C{i}" for i in range(count)]
        palette = _calc.get_row_colors(cycle if colors is None else colors, count)
        alpha = _calc.get_opacity(count, _calc.DARKEST_GROUPS)
    else:
        palette = _calc.get_row_colors(colors, rows)
        alpha = 1.0
    names = [""] * rows if labels is None else [str(label) for label in labels]
    keys = _get_keys(keys, names if labels is not None else range(rows))
    # the row that the hills reach into lies behind
    for i in np.argsort(-feet if height > 0 else feet, kind="stable").tolist():
        for j in range(count):
            color = palette[j if grouped else i]
            full = _to_css(fig, color)
            edge = (
                ("face" if grouped else "white") if line_color is None else line_color
            )
            edge = full if edge == "face" else _to_css(fig, edge)
            words = [names[i], *([] if groups is None else [str(groups[j])])]
            name = ", ".join(word for word in words if word)
            entry = {"showlegend": False}
            if groups is not None:
                entry = _get_entry(fig, str(groups[j]), full)
            known = np.isfinite(given[i, j])
            curve = _calc.get_ridge(given[i, j], feet[i], height, top)
            look: dict[str, Any] = {"mode": "lines", **entry}
            foot = {"line": {"width": 0}, "hoverinfo": "skip", "showlegend": False}
            hill = {
                "line": {"color": edge, "width": 1},
                "fill": "tonexty",
                "fillcolor": _to_css(fig, color, alpha),
                "customdata": [keys[i]] * int(known.sum()),
                "hovertemplate": _get_text("", "x", number_format, name),
            }
            for heights, own in ((np.full(len(along), feet[i]), foot), (curve, hill)):
                line = go.Scatter(
                    x=along[known], y=heights[known], **{**look, **own, **kwargs}
                )
                fig.add_trace(line, row=row, col=col)
    if labels is not None:
        ticks = {"tickvals": feet, "ticktext": names, "zeroline": False}
        fig.update_yaxes(**ticks, row=row, col=col)
    return _format_axis(fig, "x", number_format, row, col)


def contributions(
    fig: go.Figure,
    x: ArrayLike,
    values: ArrayLike,
    *,
    labels: Sequence[str] | None = None,
    colors: Sequence[Any] | None = None,
    total: bool | ArrayLike = True,
    total_color: Any = None,
    width: float | None = None,
    orientation: Literal["vertical", "horizontal"] = "vertical",
    keys: Sequence[Any] | None = None,
    number_format: str | None = None,
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw what each part adds to a total: up from zero, or down if it is negative.

    The bars need ``barmode="relative"``, which is set for the whole figure.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Times, or numbers or names. A bar has its *x* in its middle. For horizontal
        bars, the places on the y axis; names stand from the top.
    values : array-like
        Contributions, with one row per *x* and one column per part. The first part lies
        at zero. A missing value adds nothing.
    labels : sequence of str, optional
        Name of each part in the legend and under the mouse.
    colors : sequence of color, optional
        Colour of each part. If None, the colours of the figure's template.
    total : bool or array-like
        If True, the sum of the parts as a line with dots, or as dots alone at names and
        for horizontal bars. Totals of your own can differ from the sum, e.g. by a rest
        that no part explains.
    total_color : color, optional
        Colour of the total. If None, that of the figure's text.
    width : float, optional
        Width of the bars in units of their axis, i.e. days for dates. If None, chosen
        by plotly.
    orientation : {"vertical", "horizontal"}
        Direction of the bars.
    keys : sequence, optional
        Value of each part that a click gives back as *customdata*. If None, the
        *labels*, or the position of the part.
    number_format : str, optional
        Format of the values under the mouse and on the axis, as plotly writes it, e.g.
        ``"+.1f"``.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Bar`, e.g. *opacity*.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    flat = _calc.is_horizontal(orientation)
    at, number_format = _get_x(x), _get_spec(number_format)
    values, sums = _calc.get_contributions(
        values, total, len(at), labels=labels, colors=colors
    )
    _get_places(at)
    count = values.shape[1]
    keys = _get_keys(keys, range(count) if labels is None else labels)
    along, across = ("y", "x") if flat else ("x", "y")
    names = [f"Part {i + 1}" for i in range(count)] if labels is None else labels
    for i, name in enumerate(names):
        color = _to_css(fig, f"C{i}" if colors is None else colors[i])
        entry = _get_entry(fig, str(name), color)
        entry["showlegend"] = entry["showlegend"] and labels is not None
        look: dict[str, Any] = {
            along: at,
            across: values[:, i],
            "marker": {"color": color, "line": {"width": 0}},
            "width": None if width is None else width * _get_unit(at),
            "orientation": "h" if flat else "v",
            "customdata": [keys[i]] * len(at),
            f"{across}hoverformat": number_format,
            **entry,
        }
        fig.add_trace(go.Bar(**{**look, **kwargs}), row=row, col=col)
    if sums is not None:
        ink = fig.layout.template.layout.font.color or "black"
        color = _to_css(fig, ink if total_color is None else total_color)
        look = {
            along: at,
            across: sums,
            "mode": "markers" if flat or _calc.are_names(at) else "lines+markers",
            "line": {"color": color, "width": 2},
            "marker": {"color": color, "size": 6},
            f"{across}hoverformat": number_format,
            **_get_entry(fig, "Total", color),
        }
        fig.add_trace(go.Scatter(**look), row=row, col=col)
    fig.update_layout(barmode="relative")
    if flat and _calc.are_names(at):
        fig.update_yaxes(autorange="reversed", row=row, col=col)
    return _format_axis(fig, across, number_format, row, col)


def waterfall(
    fig: go.Figure,
    x: ArrayLike,
    values: ArrayLike,
    *,
    totals: Sequence[int] = (),
    colors: tuple[Any, Any, Any] = ("C0", "tab:red", "0.5"),
    line_color: Any = "0.5",
    number_format: str | None = None,
    width: float = 0.7,
    orientation: Literal["vertical", "horizontal"] = "vertical",
    keys: Sequence[Any] | None = None,
    row: int | None = None,
    col: int | None = None,
    **kwargs: Any,
) -> go.Figure:
    """Draw changes as bars that each start where the last one ended.

    Parameters
    ----------
    fig : plotly.graph_objects.Figure
        Figure to draw on.
    x : array-like
        Names of the bars, or numbers for the middle of each. For horizontal bars, the
        places on the y axis; names stand from the top.
    values : array-like
        Change of each bar. At the *totals*, the level itself: a number as the first
        one, else NaN for the sum so far, or a number that must agree with it.
    totals : sequence of int
        Positions of the bars that stand on zero, e.g. ``[0, -1]`` for the first and
        the last one.
    colors : tuple of color
        Colours of increases, decreases and totals.
    line_color : color
        Colour of the lines from the end of a bar to the next one.
    number_format : str, optional
        Format of the numbers at the bars and under the mouse, as plotly writes it, e.g.
        ``"+.1f"``. If None, there are no numbers at the bars.
    width : float
        Width of the bars, as a part of the smallest distance between two.
    orientation : {"vertical", "horizontal"}
        Direction of the bars.
    keys : sequence, optional
        Value of each bar that a click gives back as *customdata*. If None, the *x*.
    row, col : int, optional
        Place in a figure made by ``plotly.subplots.make_subplots``.
    **kwargs
        Properties of `plotly.graph_objects.Waterfall`.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    flat = _calc.is_horizontal(orientation)
    at, number_format = _get_x(x), _get_spec(number_format)
    _calc.check_kinds(colors)
    starts, ends, is_total = _calc.get_steps(values, totals, len(at))
    changes = ends - starts
    distance = _calc.get_distance(_get_places(at))
    # as dates and not as numbers, which NumPy makes of nanoseconds
    names = at.astype("datetime64[us]") if at.dtype.kind == "M" else at
    along, across = ("y", "x") if flat else ("x", "y")
    rise, fall, level = (_to_css(fig, color) for color in colors)
    look: dict[str, Any] = {
        along: at,
        across: changes,
        "measure": np.where(is_total, "absolute", "relative").tolist(),
        "orientation": "h" if flat else "v",
        "increasing": {"marker": {"color": rise}},
        "decreasing": {"marker": {"color": fall}},
        "totals": {"marker": {"color": level}},
        "connector": {"line": {"color": _to_css(fig, line_color), "width": 1}},
        "width": width * distance * _get_unit(at),
        "customdata": _get_keys(keys, names.tolist()),
        "text": changes,
        "textposition": "none" if number_format is None else "outside",
        "hovertemplate": _get_text(f"%{{{along}}}: ", "text", number_format),
        "cliponaxis": False,
        "name": "",
        "showlegend": False,
    }
    if number_format is not None:
        look["texttemplate"] = f"%{{text:{number_format}}}"
    fig.add_trace(go.Waterfall(**{**look, **kwargs}), row=row, col=col)
    if flat and _calc.are_names(at):
        fig.update_yaxes(autorange="reversed", row=row, col=col)
    return fig


def _get_x(x: Any) -> NDArray[Any]:
    """Return places as an array that plotly can read: times, numbers or names."""
    at = np.asarray(x).ravel()
    return at if at.dtype.kind in "OUM" else _calc.as_floats(x).ravel()


def _has_dates(at: NDArray[Any]) -> bool:
    return at.dtype.kind == "M" or (len(at) > 0 and hasattr(at[0], "year"))


def _get_unit(at: NDArray[Any]) -> float:
    """Return the length of one unit of a width: a day in milliseconds for dates."""
    return 86_400_000 if _has_dates(at) else 1


def _get_places(at: NDArray[Any]) -> NDArray[np.float64]:
    """Return places as numbers, days for dates, after a check that they differ."""
    if _calc.are_names(at):
        places = np.unique(at, return_inverse=True)[1].astype(float)
    else:
        places = np.asarray(date2num(at) if _has_dates(at) else at, dtype=float)
    _calc.check_places(places, at)
    return places


def _get_spec(number_format: str | None) -> str | None:
    """Return a format as plotly writes it, also for one of Python like "{:.1f}"."""
    if number_format is None or "{" not in number_format:
        return number_format
    inside = re.fullmatch(r"\{:([^{}]*)\}", number_format)
    if inside is None:
        raise ValueError(
            f"plotly takes a format such as '.1f', without other text, "
            f"not {number_format!r}"
        )
    return inside[1]


def _get_keys(keys: Any, names: Any) -> list[Any]:
    """Return what a click gives back."""
    keys, names = list(names if keys is None else keys), list(names)
    if len(keys) != len(names):
        raise ValueError(f"{len(names)} parts need as many keys, not {len(keys)}")
    return keys


def _get_runs(values: NDArray[np.float64]) -> Iterator[slice]:
    """Yield the stretches without a missing value, since an area would close a gap."""
    known = np.concatenate([[False], np.isfinite(values), [False]])
    changes = np.flatnonzero(known[1:] != known[:-1])
    for start, end in changes.reshape(-1, 2).tolist():
        yield slice(start, end)


def _get_entry(fig: go.Figure, name: str, color: str) -> dict[str, Any]:
    """Return the entry of the legend: one for the same part in several panels."""
    group = f"{name} {color}"
    shown = any(
        getattr(trace, "legendgroup", None) == group and trace.showlegend is not False
        for trace in fig.data
    )
    return {"name": name, "legendgroup": group, "showlegend": not shown}


def _get_date(fig: go.Figure) -> str:
    """Return the start of a text under the mouse: the x, unless it stands above all."""
    mode = fig.layout.hovermode or fig.layout.template.layout.hovermode
    return "" if mode in ("x unified", "x") else "%{x}: "


def _get_text(
    before: str, value: str, number_format: str | None, name: str = ""
) -> str:
    """Return the template of a text under the mouse, with the name beside it."""
    form = f":{number_format}" if number_format else ""
    return f"{before}%{{{value}{form}}}<extra>{name}</extra>"


def _format_axis(
    fig: go.Figure, axis: str, number_format: str | None, row: Any, col: Any
) -> go.Figure:
    """Set the format of the ticks, if there is one."""
    if number_format is None:
        return fig
    update = fig.update_yaxes if axis == "y" else fig.update_xaxes
    return update(tickformat=number_format, row=row, col=col)


def _to_css(fig: go.Figure, given: Any, alpha: float | None = None) -> str:
    """Return a colour as plotly writes it; "C0" is the first one of the template."""
    color: Any = given
    if isinstance(color, str) and re.fullmatch(r"C\d+", color):
        cycle = fig.layout.colorway or fig.layout.template.layout.colorway
        cycle = cycle or qualitative.Plotly
        color = cycle[int(color[1:]) % len(cycle)]
    if isinstance(color, str) and color.startswith("rgb"):  # as plotly writes it
        parts = [float(part) for part in re.findall(r"[\d.]+", color)]
        color = tuple(np.divide(parts, [255, 255, 255, 1][: len(parts)]).tolist())
    red, green, blue, own = to_rgba(color)
    channels = ", ".join(f"{round(255 * part)}" for part in (red, green, blue))
    return f"rgba({channels}, {own if alpha is None else own * alpha:.4g})"
