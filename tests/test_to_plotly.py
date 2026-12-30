import datetime as dt

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.collections import PolyCollection
from matplotlib.colors import BoundaryNorm, LogNorm
from matplotlib.ticker import (
    EngFormatter,
    FuncFormatter,
    NullFormatter,
    PercentFormatter,
)

import mplchartkit as mck

pytest.importorskip("matplotlylib")


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def get_texts(exported):
    return {note.text for note in exported.layout.annotations}


def test_small_axes_stand_at_their_places(ax):
    ax.set(xlim=(0, 10), ylim=(0, 10))
    small = mck.axes_at(ax, {"a": (5, 5)}, size=(36, 18))["a"]
    small.plot([1, 2], [3, 4])
    small.set_title("Here")
    exported = mck.to_plotly(ax.figure)
    left, right = exported.layout.xaxis2.domain
    outer = exported.layout.xaxis.domain
    assert (left + right) / 2 == pytest.approx(sum(outer) / 2)
    # 36 points of a figure that is 6.4 inches wide
    assert right - left == pytest.approx(36 / (6.4 * 72))
    assert exported.data[-1].xaxis == "x2"
    assert exported.layout.xaxis.fixedrange
    assert "Here" in get_texts(exported)


def test_axes_reach_out_of_the_others(ax):
    ax.set(xlim=(0, 10), ylim=(0, 10))
    mck.axes_at(ax, {"a": (10, 10)})
    domain = mck.to_plotly(ax.figure).layout.xaxis2.domain
    assert domain[1] > mck.to_plotly(ax.figure).layout.xaxis.domain[1]


def test_waterfall_keeps_start_and_sign(ax):
    mck.waterfall(ax, ["a", "b"], [5, -2])
    bars = [t for t in mck.to_plotly(ax.figure).data if t.type == "bar"]
    ends = [
        sorted([base, base + size])
        for bar in bars
        for base, size in zip(bar.base, bar.y, strict=True)
    ]
    assert ends == [[0, 5], [3, 5]]


def test_bars_on_dates(ax):
    ax.bar([dt.date(2026, 1, 10)], [2], width=4, bottom=1)
    bar = mck.to_plotly(ax.figure).data[0]
    assert bar.x[0].startswith("2026-01-10")
    assert (bar.base[0], bar.y[0]) == (1, 2)
    assert bar.width[0] == 4 * 24 * 60 * 60 * 1000


def test_horizontal_bars(ax):
    ax.barh([3], [2], height=0.5, left=1)
    bar = mck.to_plotly(ax.figure).data[0]
    assert (bar.orientation, bar.base[0], bar.x[0]) == ("h", 1, 2)
    assert (bar.y[0], bar.width[0]) == (3, 0.5)


def test_what_is_in_front_comes_last(ax):
    ax.plot([0, 1], [0, 1], label="line", zorder=3)
    ax.fill_between([0, 1], [1, 2], label="area", zorder=1)
    assert [trace.name for trace in mck.to_plotly(ax.figure).data] == ["area", "line"]


def test_one_entry_for_each_name(ax):
    ax.plot([0, 1], label="same")
    ax.plot([1, 2], label="same")
    ax.plot([2, 3])
    ax.legend()
    exported = mck.to_plotly(ax.figure)
    assert exported.layout.showlegend
    assert [trace.showlegend for trace in exported.data] == [True, False, False]


def test_colorbar_with_steps(ax):
    look = {"norm": BoundaryNorm([0, 1, 4], 2), "cmap": plt.get_cmap("Blues", 2)}
    mesh = ax.pcolormesh([[0.5, 3]], **look)
    ax.figure.colorbar(mesh, label="Rain")
    exported = mck.to_plotly(ax.figure)
    marker = exported.data[-1].marker
    assert marker.colorbar.ticktext == ("0", "1", "4")
    assert [edge for edge, _ in marker.colorscale] == [0, 0.5, 0.5, 1]
    assert "Rain" in get_texts(exported)


def test_texts(ax):
    ax.set(xlim=(0, 1), ylim=(1, 100), yscale="log", title="A < B")
    ax.text(0.5, 10, "inside", ha="center", va="center")
    ax.figure.text(0.5, 0.01, "Source")
    exported = mck.to_plotly(ax.figure)
    notes = {note.text: note for note in exported.layout.annotations}
    assert set(notes) == {"A &lt; B", "inside", "Source"}
    assert notes["inside"].x == pytest.approx(0.5, abs=0.02)
    assert notes["inside"].y == pytest.approx(1, abs=0.02)  # plotly wants log10
    assert notes["Source"].xref == "paper"


def test_ticks_have_the_words_of_the_axis(ax):
    ax.plot(["a", "b"], [0, 1])
    ax.set_yticks([0, 0.5, 1])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    layout = mck.to_plotly(ax.figure).layout
    assert layout.xaxis.ticktext == ("a", "b")
    assert layout.yaxis.ticktext == ("0%", "50%", "100%")


def test_names_between_the_ticks(ax):
    ax.plot([dt.date(2024, 1, 1), dt.date(2026, 1, 1)], [0, 1])
    ax.grid(color="red", alpha=0.5)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(NullFormatter())
    ax.xaxis.set_minor_locator(mdates.MonthLocator(7))
    ax.xaxis.set_minor_formatter(mdates.DateFormatter("%Y"))
    axis = mck.to_plotly(ax.figure).layout.xaxis
    assert axis.ticktext == ("2024", "2025")
    assert [day[:10] for day in axis.tickvals] == ["2024-07-01", "2025-07-01"]
    assert "2025-01-01" in [day[:10] for day in axis.minor.tickvals]
    assert axis.minor.gridcolor == "rgba(255,0,0,0.5)"


def test_grid_has_its_color(ax):
    ax.plot([0, 1])
    ax.grid(color="0.8")
    assert mck.to_plotly(ax.figure).layout.yaxis.gridcolor == "rgba(204,204,204,1)"


def test_colorbars_of_any_kind(ax):
    fig = ax.figure
    fig.colorbar(ax.pcolormesh([[1, 2]]), orientation="horizontal", ticks=[1, 2])
    fig.colorbar(ax.pcolormesh([[1, 2]]), ticks=[])
    fig.colorbar(ax.contour(np.arange(12).reshape(3, 4)))  # lines only: left out
    dots = [t for t in mck.to_plotly(fig).data if t.type == "scatter"]
    bars = [t.marker.colorbar for t in dots if t.marker.showscale]
    assert [bar.orientation for bar in bars] == ["h", "v"]
    assert list(bars[0].tickvals) == [0, 1]


def test_words_of_a_function_and_of_units(ax):
    ax.plot([1000, 2000], [1, 2])
    ax.set(xticks=[1000, 2000], yticks=[1, 2])
    ax.xaxis.set_major_formatter(EngFormatter("Hz"))
    formatter = FuncFormatter(lambda value, _: f"{value:.0f} km")
    ax.yaxis.set_major_formatter(formatter)
    layout = mck.to_plotly(ax.figure).layout
    assert layout.xaxis.ticktext == ("1 kHz", "2 kHz")
    assert layout.yaxis.ticktext == ("1 km", "2 km")
    assert ax.yaxis.get_major_formatter() is formatter


def test_dates_on_y(ax):
    ax.plot([1, 2], [dt.date(2026, 1, 1), dt.date(2026, 1, 3)])
    words = mck.to_plotly(ax.figure).layout.yaxis.ticktext
    assert any("2026-01-02" in word or "01-02" in word for word in words)


def test_own_ticks_on_a_log_axis(ax):
    ax.plot([1, 100])
    ax.set_yscale("log")
    ax.set_yticks([1, 10, 100])
    axis = mck.to_plotly(ax.figure).layout.yaxis
    assert list(axis.tickvals) == [1, 10, 100]
    assert not any("$" in text for text in axis.ticktext)


def test_secondary_axis_is_left_out(ax):
    ax.plot([1, 2])
    ax.secondary_xaxis("top", functions=(np.square, np.sqrt))
    assert len(mck.to_plotly(ax.figure).data) == 1


def test_subfigures_stand_side_by_side():
    fig = plt.figure()
    for part in fig.subfigures(1, 2):
        part.subplots().plot([1, 2])
    layout = mck.to_plotly(fig).layout
    plt.close(fig)
    assert layout.xaxis.domain[1] < 0.5 < layout.xaxis2.domain[0]


def test_bars_look_as_they_are(ax):
    bars = ax.bar([1, 2], [3, 4], fill=False, edgecolor="red", linewidth=2)
    bars[0].set_visible(False)
    bar = mck.to_plotly(ax.figure).data[0]
    assert list(bar.y) == [4]
    assert bar.marker.line.color == ("rgba(255,0,0,1)",)
    assert bar.marker.line.width == (2,)


def test_text_of_an_arrow_stands_at_its_own_place(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    look = {"ha": "center", "va": "center", "arrowprops": {"arrowstyle": "->"}}
    ax.annotate("here", (0.9, 0.9), (0.2, 0.2), **look)
    note = mck.to_plotly(ax.figure).layout.annotations[0]
    assert (note.x, note.y) == pytest.approx((0.2, 0.2), abs=0.02)


def test_dots_have_their_colors(ax):
    ax.scatter([1, 2], [1, 2], [10, 20], facecolors="none", edgecolors="red")
    marker = mck.to_plotly(ax.figure).data[0].marker
    assert (marker.color, marker.opacity) == ("rgba(0,0,0,0)", 1)


def test_hidden_legend_and_image(ax):
    ax.plot([1, 2], label="line")
    ax.legend().set_visible(False)
    ax.imshow([[1, 2]])
    with pytest.warns(UserWarning, match="images"):
        exported = mck.to_plotly(ax.figure)
    assert not exported.layout.showlegend


def test_texts_of_the_figure_come_once(ax):
    ax.plot([1, 2])
    ax.figure.suptitle("All")
    ax.figure.supylabel("Side")
    ax.figure.text(0, 0, "Note")
    notes = mck.to_plotly(ax.figure).layout.annotations
    assert sorted(note.text for note in notes) == ["All", "Note", "Side"]


def test_hover_and_keys_of_points_and_bars(ax):
    (line,) = ax.plot([1, 2], [3, 4])
    dots = ax.scatter([1, 2], [3, 4], c=["red", "blue"])
    bars = ax.bar([5, 6], [1, 2])
    said = {line: ["a", "b"], dots: ["c", "d"], bars: ["e", "f"]}
    by_text = {
        trace.hovertext: trace
        for trace in mck.to_plotly(ax.figure, hover=said, keys=said).data
    }
    assert set(by_text) == {("a", "b"), ("c", "d"), ("e", "f")}
    assert all(tuple(t.customdata) == text for text, t in by_text.items())
    assert {trace.hoverinfo for trace in by_text.values()} == {"text"}


def test_hover_and_keys_of_shapes(ax):
    shapes = PolyCollection([[(0, 0), (1, 0), (0, 1)], [(2, 2), (3, 2), (2, 3)]])
    ax.add_collection(shapes)
    traces = mck.to_plotly(
        ax.figure, hover={shapes: ["A: 1", "B: 2"]}, keys={shapes: ["A", "B"]}
    ).data
    assert [trace.text for trace in traces] == ["A: 1", "B: 2"]
    assert [list(trace.customdata) for trace in traces] == [["A"], ["B"]]
    assert {trace.hoveron for trace in traces} == {"fills"}


def test_hover_that_does_not_fit(ax):
    (line,) = ax.plot([1, 2])
    with pytest.raises(ValueError, match="has 2 parts, not 3"):
        mck.to_plotly(ax.figure, hover={line: ["a", "b", "c"]})
    with pytest.raises(ValueError, match="does not show"):
        mck.to_plotly(ax.figure, keys={plt.Line2D([0], [0]): ["a"]})


def get_color(trace, value):
    """Return the colour of a value, as plotly finds it."""
    place = (value - trace.zmin) / (trace.zmax - trace.zmin)
    return [color for start, color in trace.colorscale if start <= place][-1]


def test_mesh_is_one_heatmap(ax):
    mesh = ax.pcolormesh([0, 1, 3], [0, 1, 2], [[1, 2], [np.nan, 4]])
    said = [["a", "b"], ["c", "d"]]
    (trace,) = mck.to_plotly(ax.figure, hover={mesh: said}).data
    assert trace.type == "heatmap"
    assert list(trace.x) == [0, 1, 3]
    np.testing.assert_equal(np.array(trace.z), [[1, 2], [np.nan, 4]])
    assert np.array(trace.hovertext).tolist() == said


def test_heatmap_has_the_colors_of_matplotlib(ax):
    cmap = plt.get_cmap("viridis", 4).with_extremes(over="red")
    values = np.array([[1, 5, 50, 500, 5000]])
    for norm in (LogNorm(1, 1000), BoundaryNorm([1, 3, 20, 100, 1000], 4)):
        ax.clear()
        mesh = ax.pcolormesh(values, cmap=cmap, norm=norm)
        (trace,) = mck.to_plotly(ax.figure).data
        ax.figure.canvas.draw()
        for value, color in zip(values[0], mesh.get_facecolor(), strict=True):
            red, green, blue = (round(255 * part) for part in color[:3])
            assert get_color(trace, value) == f"rgba({red},{green},{blue},1)"


def test_heatmap_on_dates(ax):
    days = [dt.date(2026, 1, 1), dt.date(2026, 1, 2), dt.date(2026, 1, 3)]
    ax.pcolormesh(days, [0, 1], [[1, 2]])
    (trace,) = mck.to_plotly(ax.figure).data
    assert [day[:10] for day in trace.x] == ["2026-01-01", "2026-01-02", "2026-01-03"]


@pytest.mark.parametrize("change", [{"edgecolors": "black"}, {"shading": "gouraud"}])
def test_other_meshes_stay_shapes(ax, change):
    x, y = np.meshgrid([0, 1, 2], [0, 1, 2])
    size = 3 if "shading" in change else 2
    ax.pcolormesh(x, y, np.arange(size**2).reshape(size, size), **change)
    traces = mck.to_plotly(ax.figure).data
    assert all(trace.type == "scatter" for trace in traces)


def test_patches_are_areas(ax):
    ax.axvspan(1, 2)
    assert set(mck.to_plotly(ax.figure).data[0].x) == {1, 2}


def test_the_figure_stays_as_it_is(ax):
    mck.waterfall(ax, ["a", "b"], [5, -2])
    ax.figure.canvas.draw()
    before = np.asarray(ax.figure.canvas.buffer_rgba()).copy()
    mck.to_plotly(ax.figure)
    assert plt.fignum_exists(ax.figure.number)
    ax.figure.canvas.draw()
    assert np.array_equal(ax.figure.canvas.buffer_rgba(), before)
