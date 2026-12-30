"""What `to_plotly` adds to matplotlylib, each part until matplotlylib does it itself."""

from __future__ import annotations

import html
import warnings
from typing import TYPE_CHECKING, Any

import numpy as np
from matplotlib.axes._secondary_axes import SecondaryAxis
from matplotlib.cbook import strip_math
from matplotlib.collections import Collection, PathCollection, QuadMesh
from matplotlib.colors import BoundaryNorm, NoNorm, to_rgba
from matplotlib.container import BarContainer
from matplotlib.dates import AutoDateFormatter, ConciseDateFormatter, DateLocator
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, StepPatch
from matplotlib.text import Text
from matplotlib.ticker import (
    EngFormatter,
    FixedLocator,
    FuncFormatter,
    LogFormatter,
    NullFormatter,
    ScalarFormatter,
)
from matplotlylib import PlotlyRenderer
from matplotlylib.mplexporter import Exporter
from matplotlylib.mplexporter.utils import get_axes_properties, get_figure_properties

if TYPE_CHECKING:
    from collections.abc import Mapping

    import plotly.graph_objects as go
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure
    from matplotlib.legend import Legend

_DAY = 86_400_000  # milliseconds, plotly's unit for the length of a time


def export(fig: Figure, hover: Mapping, keys: Mapping) -> go.Figure:
    """Return the figure in plotly."""
    renderer = _Renderer()
    renderer.hover, renderer.keys = dict(hover), dict(keys)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "The converter attribute was deprecated")
        _Exporter(renderer, close_mpl=False).run(fig)
    if left := [*renderer.hover, *renderer.keys]:
        raise ValueError(f"the figure does not show {left[0]}, or it is left out")
    # fonts, lines and dots are in points, so the figure is as well
    width, height = 72 * fig.get_size_inches()
    # the background of small axes would cover what is behind them
    look = {"width": width, "height": height, "plot_bgcolor": "rgba(0,0,0,0)"}
    renderer.plotly_fig.update_layout(look)
    return renderer.plotly_fig


class _Exporter(Exporter):
    renderer: Any

    def crawl_fig(self, fig: Figure) -> None:
        """Export all axes, also those inside of others (matplotlylib #26)."""
        with self.renderer.draw_figure(fig=fig, props=get_figure_properties(fig)):
            axes: list[Any] = list(fig.axes)
            for ax in axes:  # grows by the axes inside
                axes += ax.child_axes
                # a secondary axis has a scale that plotly does not know
                if not ax.get_visible() or isinstance(ax, SecondaryAxis):
                    continue
                if hasattr(ax, "_colorbar"):
                    if ax._colorbar.solids is not None:
                        self.renderer.add_colorbar(ax._colorbar)
                elif ax.name == "rectilinear":
                    self.crawl_ax(ax)
                else:
                    warnings.warn(f"to_plotly leaves out {ax.name} axes", stacklevel=2)
            # matplotlylib #17
            for text in fig.texts:
                self.renderer.add_text(text)
            for legend in fig.legends:
                self.renderer.add_legend(legend)

    def crawl_ax(self, ax: Axes) -> None:
        """Export the artists from the back to the front (matplotlylib #28)."""
        exported = self.renderer.plotly_fig
        with self.renderer.draw_axes(ax=ax, props=_get_props(ax)):
            bars = [
                c for c in ax.containers if isinstance(c, BarContainer) and c.patches
            ]
            self.renderer.bar_containers = []
            drawn = {bar for container in bars for bar in container.patches}
            others = [*ax.lines, *ax.patches, *ax.collections, *ax.images]
            artists = [*bars, *(artist for artist in others if artist not in drawn)]
            for artist in sorted(artists, key=_get_zorder):
                before = len(exported.data)
                if isinstance(artist, BarContainer):
                    self.renderer.add_bars(artist)
                elif not artist.get_visible():
                    continue
                elif isinstance(artist, Line2D):
                    self.draw_line(ax, artist)
                elif isinstance(artist, StepPatch):
                    self.draw_patch(ax, artist)
                elif isinstance(artist, Patch):  # matplotlylib #5, #7
                    self.draw_collection(ax, _as_collection(artist, ax))
                elif isinstance(artist, QuadMesh) and _is_heatmap(artist):
                    self.renderer.add_mesh(artist)
                elif isinstance(artist, Collection):
                    self.draw_collection(ax, artist)
                else:
                    warnings.warn("to_plotly leaves out images", stacklevel=2)
                for i, trace in enumerate(exported.data[before:]):
                    trace.update(self.renderer.get_name(artist if i == 0 else None))
                    if trace.type == "scatter" and trace.mode == "markers":
                        trace.marker.opacity = trace.marker.opacity or 1
                        trace.marker.color = trace.marker.color or "rgba(0,0,0,0)"
                self.renderer.add_answers(artist, exported.data[before:])
            if ax.tables:
                warnings.warn("to_plotly leaves out tables", stacklevel=2)
            texts = [ax.title, ax._left_title, ax._right_title, *ax.texts]  # ty: ignore
            for artist in ax.artists:
                texts += artist.findobj(Text)
            if ax.axison:
                texts += [ax.xaxis.label, ax.yaxis.label]
            for text in texts:
                self.renderer.add_text(text, ax)
            legend = ax.get_legend()
            if legend is not None and legend.get_visible():
                self.renderer.add_legend(legend)


class _Renderer(PlotlyRenderer):
    mpl_fig: Any
    hover: dict[Any, Any]
    keys: dict[Any, Any]

    def open_figure(self, fig: Figure, props: dict[str, Any]) -> None:
        super().open_figure(fig, props)
        self.names: set[str] = set()
        # measured in the whole figure, since axes inside can reach out of the others
        self.mpl_x_bounds = self.mpl_y_bounds = (0, 1)
        self.plotly_fig.layout.margin = {"l": 0, "r": 0, "t": 0, "b": 0}

    def open_axes(self, ax: Axes, props: dict[str, Any]) -> None:
        super().open_axes(ax, props)
        dates = self.plotly_fig.layout[f"xaxis{self.axis_ct}"]
        if dates.type != "date" and isinstance(
            ax.xaxis.get_major_locator(), DateLocator
        ):
            self.x_is_mpl_date = True
            dates.update(type="date", range=self._convert_x_dates(ax.get_xlim()))
        is_inside = ax not in self.mpl_fig.axes
        for name, axis in (("x", ax.xaxis), ("y", ax.yaxis)):
            made = self.plotly_fig.layout[f"{name}axis{self.axis_ct}"]
            if not ax.axison:
                made.visible = False
            if is_inside or ax.child_axes:
                made.fixedrange = True  # the axes inside would not follow a zoom
            labels = axis.get_ticklabels()
            made.showticklabels = any(label.get_visible() for label in labels)
            made.tickangle = -labels[0].get_rotation() if labels else None
            marks = [tick.tick1line for tick in axis.get_major_ticks()]
            marks += [tick.tick2line for tick in axis.get_major_ticks()]
            has_marks = any(m.get_visible() and m.get_markersize() for m in marks)
            made.ticks = "outside" if has_marks else ""
            grid = axis.get_gridlines()
            if made.showgrid and grid:  # plotly draws it in white
                color = to_rgba(grid[0].get_color(), grid[0].get_alpha())
                made.gridcolor = _write_color(color)
                made.gridwidth = grid[0].get_linewidth()
            if _is_plain(axis, is_date=made.type == "date"):
                continue

            def get_places(minor: bool, axis: Any = axis, name: str = name) -> Any:
                ticks = axis.get_ticklocs(minor=minor)
                return self._convert_x_dates(ticks) if name == "x" else ticks

            made.update(dtick=None, tickmode="array", tickvals=get_places(minor=False))
            between = axis.get_ticklabels(minor=True)
            if any(map(_write, between)) and not any(map(_write, labels)):
                # names between the ticks: plotly names major ticks only, so they swap
                look = {key: made[key] for key in ("ticks", "showgrid", "gridcolor")}
                made.minor = {"tickvals": made.tickvals, "tickmode": "array", **look}
                made.update(ticks="", showgrid=False, tickvals=get_places(minor=True))
                labels = between
                made.showticklabels = any(label.get_visible() for label in labels)
            made.ticktext = [_write(label) for label in labels]

    def get_name(self, artist: Any) -> dict[str, Any]:
        """Return the entry in the legend, one for all artists of the same name."""
        name = "" if artist is None else str(artist.get_label() or "")
        if not name or name.startswith("_"):
            return {"name": None, "showlegend": False}
        is_first = name not in self.names
        self.names.add(name)
        return {"name": name, "legendgroup": name, "showlegend": is_first}

    def add_text(self, text: Text, ax: Axes | None = None) -> None:
        """Write a text where it is, tied to the values if it is inside of the axes."""
        if not text.get_text() or not text.get_visible():
            return
        box = Text.get_window_extent(text)  # without the arrow of an annotation
        middle = [(box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2]
        if ax is not None and ax.bbox.contains(*middle):
            x, y = ax.transData.inverted().transform(middle)
            layout = self.plotly_fig.layout
            place = {
                "x": np.log10(x) if layout[f"xaxis{self.axis_ct}"].type == "log" else x,
                "y": np.log10(y) if layout[f"yaxis{self.axis_ct}"].type == "log" else y,
                "xref": f"x{self.axis_ct}",
                "yref": f"y{self.axis_ct}",
            }
            place["x"] = self._convert_x_dates([place["x"]])[0]
        else:
            x, y = self.mpl_fig.transFigure.inverted().transform(middle)
            place = {"x": x, "y": y, "xref": "paper", "yref": "paper"}
        self.plotly_fig.add_annotation(
            text=_write(text),
            font={"size": text.get_fontsize(), "color": _write_color(text.get_color())},
            textangle=-text.get_rotation(),
            xanchor="center",
            yanchor="middle",
            showarrow=False,
            **place,
        )

    def add_legend(self, legend: Legend) -> None:
        """Place the legend; its entries are the names of what is drawn."""
        box = legend.get_window_extent().transformed(
            self.mpl_fig.transFigure.inverted()
        )
        x, xanchor = _get_side(box.x0, box.x1, "left", "center", "right")
        y, yanchor = _get_side(box.y0, box.y1, "bottom", "middle", "top")
        if (
            legend.axes is None and yanchor != "middle"
        ):  # beside the axes: away from them
            y, yanchor = (box.y1, "top") if yanchor == "bottom" else (box.y0, "bottom")
        frame = legend.get_frame().get_facecolor() if legend.get_frame_on() else "none"
        place = {
            "x": x,
            "y": y,
            "xanchor": xanchor,
            "yanchor": yanchor,
            "bgcolor": _write_color(frame),
            "orientation": "h" if legend._ncols > 1 else "v",  # ty: ignore
            "font_size": legend.get_texts()[0].get_fontsize()
            if legend.get_texts()
            else None,
        }
        self.plotly_fig.update_layout(showlegend=True, legend=place)

    def add_bars(self, bars: BarContainer) -> None:
        """Draw bars with their start, their sign and their width."""
        shown = [bar for bar in bars.patches if bar.get_visible()]
        boxes = [(*b.get_xy(), b.get_width(), b.get_height()) for b in shown]
        x, y, wide, tall = np.array(boxes, dtype=float).reshape(-1, 4).T
        flat = bars.orientation == "horizontal"
        place, start, size, width = (y, x, wide, tall) if flat else (x, y, tall, wide)
        place, width = place + width / 2, np.abs(width)
        if self.x_is_mpl_date and flat:
            start, size = self._convert_x_dates(start), size * _DAY
        elif self.x_is_mpl_date:
            place, width = self._convert_x_dates(place), width * _DAY
        self.plotly_fig.add_bar(
            x=size if flat else place,
            y=place if flat else size,
            base=start,
            width=width,
            orientation="h" if flat else "v",
            marker_color=[_write_color(bar.get_facecolor()) for bar in shown],
            marker_line_color=[_write_color(bar.get_edgecolor()) for bar in shown],
            marker_line_width=[bar.get_linewidth() for bar in shown],
            xaxis=f"x{self.axis_ct}",
            yaxis=f"y{self.axis_ct}",
        )
        self.plotly_fig.layout.barmode = "overlay"

    def add_mesh(self, mesh: QuadMesh) -> None:
        """Draw a mesh as one heatmap, which knows the values of its cells."""
        corners = np.asarray(mesh.get_coordinates())
        values = np.ma.masked_invalid(mesh.get_array()).astype(float)
        cmap = mesh.get_cmap()
        norm: Any = mesh.norm
        if isinstance(norm, BoundaryNorm):
            edges = np.asarray(norm.boundaries, float)
        else:
            edges = np.asarray(norm.inverse(np.linspace(0, 1, cmap.N + 1)))
        # values beyond the scale can have a colour of their own
        edges = np.unique([*edges, values.min(), values.max()])
        ends = (edges - edges[0]) / ((edges[-1] - edges[0]) or 1)
        ends[[0, -1]] = 0, 1  # not a rounding error beside them
        colors = cmap(norm((edges[:-1] + edges[1:]) / 2))
        steps = zip(
            np.repeat(ends, 2)[1:-1],
            np.repeat([_write_color(color) for color in colors], 2),
            strict=True,
        )
        widths: Any = mesh.get_linewidth()
        gap = widths[0] if len(mesh.get_edgecolor()) else 0
        self.plotly_fig.add_heatmap(
            x=self._convert_x_dates(corners[0, :, 0]),
            y=corners[:, 0, 1],
            z=values.reshape(len(corners) - 1, -1).filled(np.nan),
            zmin=edges[0],
            zmax=edges[-1],
            colorscale=[list(step) for step in steps],
            showscale=False,
            opacity=mesh.get_alpha(),
            xgap=gap,
            ygap=gap,
            hoverinfo="x+y+z",
            xaxis=f"x{self.axis_ct}",
            yaxis=f"y{self.axis_ct}",
        )

    def add_answers(self, artist: Any, traces: Any) -> None:
        """Give the traces of an artist the texts under the mouse and the keys of a click."""
        for given, name in ((self.hover, "hovertext"), (self.keys, "customdata")):
            if artist not in given:
                continue
            values = given.pop(artist)
            size = np.size(traces[0].z if traces[0].type == "heatmap" else traces[0].x)
            if len(traces) == 1 and np.size(values) == size:
                if traces[0].type == "heatmap":
                    values = np.reshape(values, np.shape(traces[0].z))
                traces[0][name] = values
            elif len(traces) == len(values) and all(
                trace.type == "scatter" and trace.fill for trace in traces
            ):
                for trace, value in zip(traces, values, strict=True):
                    trace.hoveron = "fills"
                    trace["text" if name == "hovertext" else name] = (
                        value if name == "hovertext" else [value]
                    )
            else:
                raise ValueError(
                    f"{artist} has {size if len(traces) == 1 else len(traces)} parts, "
                    f"not {len(values)}"
                )
            if name == "hovertext":
                for trace in traces:
                    trace.hoverinfo = "text"

    def add_colorbar(self, bar: Any) -> None:
        """Draw a colorbar, which can stop matplotlylib."""
        upright = bar.orientation == "vertical"
        axis = bar.ax.yaxis if upright else bar.ax.xaxis
        corners = bar.solids.get_coordinates()
        scale = axis.get_transform().transform
        edges = scale(corners[:, 0, int(upright)])
        length = edges[-1] - edges[0]
        ends = (edges - edges[0]) / length
        blocks = [_write_color(color) for color in bar.solids.get_facecolor()]
        colors = zip(np.repeat(ends, 2)[1:-1], np.repeat(blocks, 2), strict=True)
        left, bottom, wide, tall = bar.ax.get_position().bounds
        size = 72 * self.mpl_fig.get_size_inches()
        labels = axis.get_ticklabels()
        look = {
            "x": left,
            "y": bottom,
            "xanchor": "left",
            "yanchor": "bottom",
            "xpad": 0,
            "ypad": 0,
            "len": tall if upright else wide,
            "thickness": wide * size[0] if upright else tall * size[1],
            "orientation": "v" if upright else "h",
            "tickvals": ((scale(axis.get_ticklocs()) - edges[0]) / length).round(6),
            "ticktext": [_write(label) for label in labels],
            "tickfont_size": labels[0].get_fontsize() if labels else None,
        }
        self.plotly_fig.add_scatter(
            x=[None],
            y=[None],
            showlegend=False,
            marker={
                "color": [0],
                "cmin": 0,
                "cmax": 1,
                "colorscale": [list(pair) for pair in colors],
                "colorbar": look,
                "showscale": True,
            },
        )
        self.add_text(axis.label)


def _is_heatmap(mesh: QuadMesh) -> bool:
    """Return whether plotly's heatmap looks the same: straight, and coloured by value."""
    corners: Any = mesh.get_coordinates()
    x, y, values = corners[..., 0], corners[..., 1], mesh.get_array()
    cells = (len(x) - 1) * (len(y[0]) - 1)
    if values is None or np.ma.count(values) == 0 or np.size(values) != cells:
        return False
    is_straight = np.all(x == x[0]) and np.all(y == y[:, :1])
    is_plain = np.ndim(mesh.get_alpha()) == 0 and not isinstance(mesh.norm, NoNorm)
    has_gaps = np.ma.count_masked(np.ma.masked_invalid(values)) > 0
    hides_gaps = not has_gaps or mesh.get_cmap().get_bad()[3] == 0
    background = mesh.axes.get_facecolor()  # ty: ignore
    lines: Any = mesh.get_edgecolor()
    shows_through = all(tuple(line) == background for line in lines)
    return bool(is_straight and is_plain and hides_gaps and shows_through)


def _get_zorder(artist: Any) -> float:
    return (
        artist.patches[0] if isinstance(artist, BarContainer) else artist
    ).get_zorder()


def _get_side(low: float, high: float, *names: str) -> tuple[float, str]:
    """Return the end next to the edge of the figure, else the middle, and its name."""
    middle = (low + high) / 2
    if middle < 1 / 3:
        return low, names[0]
    return (high, names[2]) if middle > 2 / 3 else (middle, names[1])


def _as_collection(patch: Patch, ax: Axes) -> PathCollection:
    """Return the patch as a collection in the values of the axes."""
    path = (patch.get_transform() - ax.transData).transform_path(patch.get_path())
    look = {"facecolors": patch.get_facecolor(), "edgecolors": patch.get_edgecolor()}
    line = patch.get_linewidth()
    return PathCollection([path], transform=ax.transData, linewidths=line, **look)


def _get_props(ax: Axes) -> dict[str, Any]:
    """Return what matplotlylib wants to know of the axes."""
    axes: Any = (ax.xaxis, ax.yaxis)
    formatters = [axis.major.formatter for axis in axes]
    try:
        for axis in axes:  # it reads the inside of a FuncFormatter, which can fail
            if isinstance(axis.major.formatter, FuncFormatter):
                axis.major.formatter = NullFormatter()
        props = get_axes_properties(ax)
    finally:
        for axis, formatter in zip(axes, formatters, strict=True):
            axis.major.formatter = formatter
    for axis in props["axes"]:
        axis["tickformat"] = None  # `open_axes` writes the ticks
    figure: Any = ax.get_figure(root=True)  # it measures in the subfigure
    props["bounds"] = ax.bbox.transformed(figure.transFigure.inverted()).bounds
    return props


def _is_plain(axis: Any, is_date: bool) -> bool:
    """Return whether plotly can choose the ticks, so that they follow a zoom."""
    plain = (
        (AutoDateFormatter, ConciseDateFormatter)
        if is_date
        else (ScalarFormatter, LogFormatter)
    )
    formatter = axis.get_major_formatter()
    is_fixed = isinstance(axis.get_major_locator(), FixedLocator)
    return (
        isinstance(formatter, plain)
        and not isinstance(formatter, EngFormatter)
        and not is_fixed
    )


def _write(text: Text) -> str:
    words = strip_math(text.get_text())  # plotly cannot read mathtext
    return html.escape(words, quote=False).replace("\n", "<br>")


def _write_color(color: Any) -> str:
    red, green, blue, alpha = to_rgba(color)
    return f"rgba({255 * red:.0f},{255 * green:.0f},{255 * blue:.0f},{alpha:.3g})"
