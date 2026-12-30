"""Rows with a name each, and a chart made of them."""

from __future__ import annotations

import datetime as dt
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Literal

import matplotlib as mpl
import numpy as np
from matplotlib.dates import DateConverter, num2date
from matplotlib.font_manager import FontProperties
from matplotlib.markers import MarkerStyle
from matplotlib.units import registry

from mplchartkit import _calc
from mplchartkit._marks import (
    as_numbers,
    band,
    box,
    dots,
    heat_strip,
    raincloud,
    violin,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Iterable, Mapping, Sequence

    from matplotlib.artist import Artist
    from matplotlib.axes import Axes
    from matplotlib.axis import Axis
    from numpy.typing import ArrayLike, NDArray


def set_rows(
    ax: Axes,
    names: Iterable[str],
    *,
    spacing: float = 1,
    pad: float | tuple[float, float] | None = None,
    align: Literal["left", "right"] = "right",
    **kwargs: Any,
) -> NDArray[np.float64]:
    """Set the names of the rows from the top, and return the places of the rows.

    The y axis gets the names as ticks without marks or grid lines, and limits that
    hold all rows. The last row is at *spacing*, the one above at twice that, etc.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to set up.
    names : iterable of str
        Name of each row, from the top.
    spacing : float
        Distance between two rows, in units of the y axis.
    pad : float or tuple of float, optional
        Room from the outer rows to the edges of the axes, in units of the y axis; two
        values are the room at the bottom and at the top. If None, half the *spacing*.
    align : {"left", "right"}
        Side on which the names are in line.
    **kwargs
        `~matplotlib.text.Text` properties of the names, e.g. *fontsize*.

    Returns
    -------
    numpy.ndarray
        Middle of each row, in the order of the *names*.
    """
    names = list(names)
    if not names:
        raise ValueError("there are no rows to name")
    if align not in ("left", "right"):
        raise ValueError(f"align must be 'left' or 'right', not {align!r}")
    y = spacing * np.arange(len(names), 0, -1, dtype=float)
    below, above = np.broadcast_to(spacing / 2 if pad is None else pad, 2)
    ax.set_ylim(y[-1] - below, y[0] + above)
    ax.grid(visible=False, axis="y")
    ax.set_yticks(y, names, ha=align, **kwargs)
    # the usual distance to the axes, without the length of the marks
    gap = 3.5
    if align == "left":  # a left-aligned label starts at its place, so move it out
        labels = ax.get_yticklabels()
        root: Any = ax.get_figure(root=True)
        widest = max(label.get_window_extent().width for label in labels)
        gap += widest * 72 / root.dpi
    ax.tick_params(axis="y", length=0, pad=gap)
    return y


def to_row(
    values: ArrayLike,
    y: float,
    *,
    limits: tuple[float, float],
    height: float = 0.8,
) -> NDArray[np.float64]:
    """Return the places of values in a small chart that lies in a row.

    Any chart over time fits into a row with it: draw ``to_row(values, y, ...)`` instead
    of the values, with `fan`, `boxes` or `~matplotlib.axes.Axes.plot`.

    Parameters
    ----------
    values : array-like
        Values of the small chart.
    y : float
        Middle of the row, see `set_rows`.
    limits : tuple of float
        Values at the bottom and at the top of the small chart. The same ones in all
        rows make the rows comparable. Values beyond them leave the small chart.
    height : float
        Height of the small chart, in units of the y axis.

    Returns
    -------
    numpy.ndarray
        Places on the y axis, in the shape of the *values*.
    """
    low, high = limits
    if not low < high:
        raise ValueError(f"the limits must ascend, not {limits}")
    share = (_calc.as_floats(values) - low) / (high - low)
    return y + (share - 0.5) * height


@dataclass
class Row:
    """One row of `Rows`: its data, in its own units, and its look.

    Attributes
    ----------
    name : str
        Name of the row.
    layers : dict
        Data of each layer by its name.
    markers : dict
        Value of each marker by its name.
    color : color
        Colour of the layers.
    labels : dict
        Text in the legend for a layer.
    end_numbers : bool
        Whether the ends of a layer have numbers.
    center, span : float, optional
        Scale of the row, see `Rows.add`.
    """

    name: str
    layers: dict[str, Any] = field(default_factory=dict)
    markers: dict[str, float] = field(default_factory=dict)
    color: Any = "C0"
    labels: dict[str, str] = field(default_factory=dict)
    end_numbers: bool = False
    center: float | None = None
    span: float | None = None

    @property
    def has_own_scale(self) -> bool:
        """Whether the row has a center or a span of its own."""
        return self.center is not None or self.span is not None


class Rows:
    """Rows that each show a distribution and values within it.

    All rows are drawn again when one is added, since it can change the limits. For a
    house style, make a subclass with other `draw_layer`, `draw_frame` or `pad_range`.

    Parameters
    ----------
    ax : `~matplotlib.axes.Axes`
        Axes to draw on, with a linear x axis. The rows own its limits and its y axis.
    center : float, optional
        Value of a line through all rows, e.g. 0 for changes.
    spacing : float
        Distance between two rows, in units of the y axis.
    align : {"left", "right"}
        Side on which the names are in line.
    number_format : str or callable, optional
        Format of the numbers beside the values, e.g. ``".1f"`` or ``"{:.0f} min"``, or
        a function that turns one into text. If None, four digits. Dates have their day,
        and the time if there is one, or the format that you gave to the x axis.
    marker_styles : dict, optional
        Style of each marker by its name, the same in all rows: a dict with *marker*,
        *color*, *size* in points squared, and *number*, the place of its value: "left",
        "right", "inside", "only" without a marker, or None. A *marker* of None draws
        the number alone.
    **kwargs
        `~matplotlib.text.Text` properties of the names, e.g. *fontsize*.

    Attributes
    ----------
    rows : list of Row
        The rows from the top.
    limits : tuple of float
        Limits of the x axis.
    """

    #: Layers whose lowest and highest value *end_numbers* writes; the first one counts.
    end_layers: tuple[str, ...] = ("band", "heat_strip")
    #: Colours of the markers without one of their own, by their first use.
    marker_colors: Sequence[Any] = tuple(f"C{i}" for i in range(1, 10))
    #: Areas of a marker, in points squared: alone, and with room for a number inside.
    marker_sizes: tuple[float, float] = (28, 110)
    #: Colour of the numbers at the ends of a layer.
    number_color: Any = "0.4"
    #: Width of a digit as a part of the x axis, for the room beside the values. If None,
    #: it comes from the width of the axes when the rows are drawn. The numbers stand at
    #: places in the data, so that converters of figures can read them.
    digit_width: float | None = None
    #: Room beyond the outer values, as a part of their range.
    margin: float = 0.04
    #: Whether all violins and rainclouds share one scale, so that their areas on the page
    #: can be compared. If False, each one fills its row.
    equal_areas: bool = True

    def __init__(
        self,
        ax: Axes,
        *,
        center: float | None = None,
        spacing: float = 1,
        align: Literal["left", "right"] = "right",
        number_format: str | Callable[[float], str] | None = None,
        marker_styles: Mapping[str, Mapping[str, Any]] | None = None,
        **kwargs: Any,
    ) -> None:
        self.ax, self.center, self.spacing = ax, center, spacing
        self.align, self.number_format, self.name_look = align, number_format, kwargs
        self.marker_styles = {k: dict(v) for k, v in (marker_styles or {}).items()}
        for name, style in self.marker_styles.items():
            if unknown := style.keys() - {"marker", "color", "size", "number"}:
                raise ValueError(f"unknown style {min(unknown)!r} of {name!r}")
            if (place := style.get("number")) not in _NUMBER_PLACES:
                raise ValueError(f"unknown place {place!r} for the number of {name!r}")
        self.rows: list[Row] = []
        self.limits = (0.0, 1.0)
        self._drawn: list[Artist] = []
        self._labelled: set[Any] = set()
        self._curves: dict[tuple[int, str], tuple[Any, Any, Any]] = {}
        self._peak: float | None = None

    def add(
        self,
        name: str,
        *,
        band: Sequence[float] | None = None,
        heat_strip: ArrayLike | None = None,
        violin: ArrayLike | None = None,
        box: ArrayLike | None = None,
        dots: ArrayLike | None = None,
        swarm: ArrayLike | None = None,
        raincloud: ArrayLike | None = None,
        markers: Mapping[str, float] | None = None,
        end_numbers: bool = False,
        color: Any = "C0",
        labels: Mapping[str, str] | None = None,
        center: float | None = None,
        span: float | None = None,
    ) -> None:
        """Add a row below the others, from finished numbers and samples.

        Parameters
        ----------
        name : str
            Name of the row.
        band : sequence of float, optional
            Two ends of a bar.
        heat_strip, violin, dots, swarm, raincloud : array-like, optional
            Sample to draw as this layer, see the functions of the same name; *swarm*
            is `dots` with this spread. Missing values are left out.
        box : sequence of float, optional
            Three or five numbers of a box.
        markers : dict, optional
            Value of each marker by its name, e.g. ``{"Today": 1.3}``.
        end_numbers : bool
            If True, the ends of the band, or else of the heat strip, as numbers.
        color : color
            Colour of the layers.
        labels : dict, optional
            Text in the legend for a layer, e.g. ``{"box": "Middle 50 %"}``. Markers
            appear with their names.
        center : float, optional
            Value of this row that lies on the common center, e.g. 100 for an index
            among changes. The row is shifted and stretched for that, so the x axis has
            no numbers then; those of markers and ends are the true ones.
        span : float, optional
            Distance from the center of this row that is drawn as wide as the widest
            one of the rows without a scale of their own. If None with a *center*, the
            widest one of this row.
        """
        layers: dict[str, Any] = {}
        for layer, numbers in (("band", band), ("box", box)):
            if numbers is None:
                continue
            layers[layer] = as_numbers(self.ax, numbers)
            allowed = {"band": (2,), "box": (3, 5)}[layer]
            if len(layers[layer]) not in allowed:
                count = " or ".join(map(str, allowed))
                raise ValueError(
                    f"{layer} of {name!r} takes {count} numbers, not {len(layers[layer])}"
                )
            if not np.all(np.isfinite(layers[layer])):
                raise ValueError(f"a number of the {layer} of {name!r} is missing")
        samples = {"heat_strip": heat_strip, "violin": violin, "dots": dots}
        samples |= {"swarm": swarm, "raincloud": raincloud}
        for layer, sample in samples.items():
            if sample is not None:
                x = as_numbers(self.ax, sample)
                layers[layer] = x[np.isfinite(x)]
        order = ("band", "heat_strip", "violin", "box", "dots", "swarm", "raincloud")
        layers = {layer: layers[layer] for layer in order if layer in layers}
        places = {
            marker: float(as_numbers(self.ax, [value])[0])
            for marker, value in dict(() if markers is None else markers).items()
            if value is not None and type(value).__name__ != "NAType"  # of pandas
        }
        row = Row(name, layers, places, color, dict(labels or {}))
        row.end_numbers, row.center, row.span = end_numbers, center, span
        self.add_row(row)

    def add_row(self, row: Row) -> None:
        """Add a finished `Row`, e.g. with layers that a subclass draws."""
        self._check_axis()
        if row.span is not None and row.span <= 0:
            raise ValueError(f"span of {row.name!r} must be positive, not {row.span}")
        if row.has_own_scale and self.center is None:
            raise ValueError(
                f"{row.name!r} has its own scale, which needs a common center"
            )
        if row.end_numbers and self._get_ends(row) is None:
            wanted = " or ".join(self.end_layers)
            raise ValueError(f"end_numbers of {row.name!r} needs {wanted}")
        row.markers = {k: float(v) for k, v in row.markers.items() if v is not None}
        row.markers = {k: v for k, v in row.markers.items() if np.isfinite(v)}
        self.rows.append(row)
        try:
            self.redraw()
        except Exception as error:  # leave the chart as it was
            error.add_note(f"This happened in the row {row.name!r}.")
            self.rows.pop()
            self.redraw()
            raise

    def redraw(self) -> None:
        """Draw all rows again, e.g. after a change of an attribute."""
        self._check_axis()
        for artist in self._drawn:
            if artist.axes is self.ax:  # not after `Axes.clear`
                artist.remove()
        self._drawn, self._peak = [], None
        self._labelled = set()
        if not self.rows:
            return
        before = len(self._get_artists())
        try:
            self._draw()
        finally:
            self._drawn = self._get_artists()[before:]

    def _check_axis(self) -> None:
        if self.ax.get_xscale() != "linear" or self.ax.xaxis_inverted():
            raise ValueError("Rows needs a linear x axis that is not inverted")

    def _draw(self) -> None:
        self.limits = self._get_limits()
        for i, row in enumerate(self.rows):
            y, scale = self.get_y(i), self.get_scale(row)
            ends = self._get_ends(row) if row.end_numbers else None
            for layer, data in row.layers.items():
                with self._named(f"{row.name}: {layer}"):
                    self.draw_layer(layer, row, data, y, scale)
                    if ends is not None and layer == ends[0]:
                        look = {"color": self.number_color, "fontsize": "small"}
                        for value, side in self._get_end_numbers(row):
                            self._write(value, float(scale(value)), y, side, **look)
            for marker, value in row.markers.items():
                with self._named(f"{row.name}: {marker}"):
                    self._draw_marker(marker, value, float(scale(value)), y)
        self.draw_frame()

    def draw_layer(
        self,
        layer: str,
        row: Row,
        data: NDArray[np.float64],
        y: float,
        scale: Callable[[Any], Any],
    ) -> None:
        """Draw one layer of a row.

        Parameters
        ----------
        layer : str
            Name of the layer.
        row : Row
            Row of the layer, for its *color* and its other layers.
        data : numpy.ndarray
            Data of the layer, in the units of the row.
        y : float
            Middle of the row.
        scale : callable
            Function that turns values of the row into places on the x axis.
        """
        ax, full = self.ax, self.spacing
        look: dict[str, Any] = {"color": row.color, "label": self.get_label(row, layer)}
        if layer == "band":
            band(ax, y, *scale(data), height=0.3 * full, alpha=0.3, **look)
        elif layer == "heat_strip":
            # bins and densities in the units of the row: scaling would round them
            counts, edges = np.histogram(data, 20)
            histogram = (counts, scale(edges))
            heat_strip(ax, y, histogram=histogram, height=0.5 * full, **look)
        elif layer == "violin":
            places, density = self._get_curve(row, layer)
            stretch = float(scale(1.0) - scale(0.0))
            curve = (scale(places), density / stretch)
            look |= {"height": 0.8 * full, "alpha": 0.4, "peak": self._get_peak()}
            violin(ax, y, curve=curve, **look)
        elif layer == "box":
            box(ax, y, scale(data), height=0.3 * full, **look)
        elif layer == "raincloud":
            look |= {"height": 0.8 * full, "peak": self._get_peak()}
            raincloud(ax, y, scale(data), **look)
        elif layer in ("dots", "swarm"):
            spread = "swarm" if layer == "swarm" else None
            dots(ax, y, scale(data), spread=spread, height=0.8 * full, **look)
        else:
            raise ValueError(f"unknown layer {layer!r}")

    def draw_frame(self) -> None:
        """Set the names and the limits, and draw the line at the center."""
        names = [row.name for row in self.rows]
        set_rows(
            self.ax, names, spacing=self.spacing, align=self.align, **self.name_look
        )
        self.ax.set_xlim(*self.limits)
        if any(row.has_own_scale for row in self.rows):
            self.ax.tick_params(axis="x", labelbottom=False, length=0)
            self.ax.grid(visible=False, axis="x")
        if self.center is not None:
            color = mpl.rcParams["axes.edgecolor"]
            self.ax.axvline(self.center, color=color, linewidth=0.8, zorder=1)

    def pad_range(self, low: float, high: float) -> tuple[float, float]:
        """Return the limits for values from *low* to *high*, without their numbers."""
        room = (high - low) * self.margin if high > low else 1.0
        return low - room, high + room

    def get_y(self, i: int) -> float:
        """Return the middle of row *i*, counted from the top."""
        return self.spacing * (len(self.rows) - i)

    def get_scale(self, row: Row) -> Callable[[Any], Any]:
        """Return the function that turns values of a row into places on the x axis."""
        if not row.has_own_scale:
            return lambda values: values
        common = self.center or 0.0
        center = common if row.center is None else row.center
        others = [other for other in self.rows if not other.has_own_scale]
        widest = max((_get_reach(other, common) for other in others), default=0) or 1.0
        factor = widest / (row.span or _get_reach(row, center) or 1.0)
        return lambda values: common + (np.asarray(values, float) - center) * factor

    def get_label(self, row: Row, name: str) -> str:
        """Return the text of a layer or marker for the legend, once for all rows."""
        text = row.labels.get(name)
        if text is None or text in self._labelled:
            return "_nolegend_"
        self._labelled.add(text)
        return text

    def _draw_marker(self, name: str, value: float, x: float, y: float) -> None:
        style = self._get_marker_style(name)
        # a layer may have the same text, and is another entry
        label = "_nolegend_" if ("marker", name) in self._labelled else name
        self._labelled.add(("marker", name))
        # above every layer, the first marker on top
        order = 4 + len(self.marker_styles) - list(self.marker_styles).index(name)
        if (marker := style["marker"]) is not None and style["number"] != "only":
            look: dict[str, Any] = {"color": style["color"], "zorder": order}
            if MarkerStyle(marker).is_filled():
                look["linewidth"] = 0
            self.ax.scatter(x, y, s=style["size"], marker=marker, label=label, **look)
        if (place := style["number"]) in ("left", "right"):
            side = 1 if place == "right" else -1
            away = side * self._get_digit() / 2
            self._write(value, x + away, y, side, fontsize="small", zorder=order + 0.5)
        elif place is not None:
            inside: dict[str, Any] = {"fontsize": 5.5, "color": "white"}
            look = inside if place == "inside" else {"fontsize": "small"}
            text = self._format(value)
            look = {"ha": "center", "va": "center", "zorder": order + 0.5, **look}
            self.ax.text(x, y, text, **look)

    def _get_marker_style(self, name: str) -> dict[str, Any]:
        style = self.marker_styles.setdefault(name, {})
        plain = [
            key
            for key, other in self.marker_styles.items()
            if other.get("color") is None
        ]
        inside = any(s.get("number") == "inside" for s in self.marker_styles.values())
        color = style.get("color")
        if color is None:
            color = self.marker_colors[plain.index(name) % len(self.marker_colors)]
        given = {"marker": "o", "number": None, "size": self.marker_sizes[inside]}
        return {**given, **style, "color": color}

    def _write(self, value: float, x: float, y: float, side: int, **look: Any) -> None:
        """Write a number beside a place, to the left (-1) or to the right (1)."""
        look = {"ha": "left" if side > 0 else "right", "va": "center", **look}
        x += side * self._get_digit() / 2
        self.ax.text(x, y, self._format(value), **look)

    def _get_peak(self) -> float | None:
        """Return the highest density of all rows, as they are drawn."""
        if self.equal_areas and self._peak is None:
            for row in self.rows:
                scale = self.get_scale(row)
                for layer in {"violin", "raincloud"} & row.layers.keys():
                    top = np.max(self._get_curve(row, layer)[1])
                    top = float(top / (scale(1.0) - scale(0.0)))
                    self._peak = max(self._peak or 0.0, top)
        return self._peak

    def _get_curve(self, row: Row, layer: str) -> tuple[Any, Any]:
        """Return the density of a sample in its own units, worked out only once."""
        sample, key = row.layers[layer], (id(row), layer)
        if key not in self._curves or self._curves[key][0] is not sample:
            self._curves[key] = (sample, *_calc.get_density(sample))
        return self._curves[key][1:]

    def _format(self, value: float) -> str:
        style = self.number_format
        if style is None:
            axis = self.ax.xaxis
            if axis.get_converter() is None:
                return f"{value:.4g}"
            # the ticks of dates can show no more than the year
            if axis.isDefault_majfmt and _has_dates(axis):
                date = num2date(value, axis.get_units())
                return (
                    f"{date:%Y-%m-%d}" if value % 1 == 0 else f"{date:%Y-%m-%d %H:%M}"
                )
            return self.ax.format_xdata(value)
        return _calc.get_writer(style)(value)

    def _get_digit(self) -> float:
        return (self.limits[1] - self.limits[0]) * self._get_digit_width()

    def _get_digit_width(self) -> float:
        if self.digit_width is not None:
            return self.digit_width
        size = FontProperties(size="small").get_size_in_points()
        width = self.ax.bbox.width / self.ax.get_figure(root=True).dpi * 72  # ty: ignore
        # a digit is about 0.64 of the font size wide; in a wide axes, leave more room
        return min(max(0.7 * size / width, 1 / 40), 1 / 12)

    def _get_ends(self, row: Row) -> tuple[str, tuple[float, float]] | None:
        """Return the layer that has numbers at its ends, and the ends."""
        for layer in self.end_layers:
            if layer in row.layers and len(data := row.layers[layer]):
                return layer, (float(np.min(data)), float(np.max(data)))
        return None

    def _get_end_numbers(self, row: Row) -> list[tuple[float, int]]:
        """Return the numbers at the ends of a row and their sides.

        A marker at an end that writes the same number there replaces it.
        """
        ends = self._get_ends(row) if row.end_numbers else None
        if ends is None:
            return []
        low, high = ends[1]
        near = 0.01 * (high - low)  # two numbers there would lie on each other

        def is_written(end: float, place: str) -> bool:
            return any(
                abs(value - end) <= near
                and self._format(value) == self._format(end)
                and self.marker_styles.get(name, {}).get("number") in (place, "only")
                for name, value in row.markers.items()
            )

        found = [(low, -1, "left"), (high, 1, "right")]
        return [(end, side) for end, side, place in found if not is_written(end, place)]

    def _get_limits(self) -> tuple[float, float]:
        places = [np.ravel(self.get_scale(row)(_get_values(row))) for row in self.rows]
        x = np.concatenate([*places, [] if self.center is None else [self.center]])
        low, high = self.pad_range(*((x.min(), x.max()) if len(x) else (0.0, 1.0)))
        # a digit is a part of the limits, which hold the numbers: this settles soon
        numbers = self._get_numbers()
        edges = (low, high)
        for _ in range(5):
            digit = (high - low) * self._get_digit_width()
            ends = [x + side * digits * digit for x, side, digits in numbers]
            low, high = min([edges[0], *ends]), max([edges[1], *ends])
        return float(low), float(high)

    def _get_numbers(self) -> list[tuple[float, int, float]]:
        """Return the place of each number beside a value, its side and its digits."""
        found = []
        for row in self.rows:
            scale = self.get_scale(row)
            beside = [(value, side, 0.5) for value, side in self._get_end_numbers(row)]
            for name, value in row.markers.items():
                place = self.marker_styles.get(name, {}).get("number")
                if place in ("left", "right"):
                    beside.append((value, 1 if place == "right" else -1, 1))
            for value, side, gap in beside:
                digits = gap + len(self._format(value))
                found.append((float(scale(value)), side, digits))
        return found

    def _get_artists(self) -> list[Artist]:
        """Return what is drawn on the axes, in the order in which it was added."""
        children = self.ax.get_children()  # the spines come after it
        return children[: children.index(next(iter(self.ax.spines.values())))]

    @contextmanager
    def _named(self, name: str) -> Generator[None]:
        """Give what is drawn meanwhile a group id, for programs that read the figure."""
        before = len(self._get_artists())
        yield
        for artist in self._get_artists()[before:]:
            if artist.get_gid() is None:
                artist.set_gid(name)


_NUMBER_PLACES = (None, "left", "right", "inside", "only")


def _has_dates(axis: Axis) -> bool:
    """Return whether the units of an axis are dates."""
    converter: Any = axis.get_converter()
    kinds = [registry.get(kind) for kind in (np.datetime64, dt.date, dt.datetime)]
    return isinstance(converter, (DateConverter, *map(type, kinds)))


def _get_values(row: Row) -> NDArray[np.float64]:
    """Return all values of a row, in its own units."""
    parts = [np.ravel(data) for data in (*row.layers.values(), [*row.markers.values()])]
    values = np.concatenate(parts).astype(float)
    return values[np.isfinite(values)]


def _get_reach(row: Row, center: float) -> float:
    """Return the distance from the center to the widest value of a row."""
    values = _get_values(row)
    return float(np.max(np.abs(values - center))) if len(values) else 0.0
