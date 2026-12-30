"""Inputs that once gave a wrong chart, or an error that did not help."""

import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import pytest

import mplchartkit as mck
import mplchartkit.plotly as mcp

DAYS = np.arange("2026-01-01", "2026-01-05", dtype="datetime64[D]")
GAP = [[0.2, 0.3, 0.5], [np.nan, 0.3, 0.5], [0.1, 0.4, 0.5]]


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def written(ax):
    return [text.get_text() for text in ax.texts]


@pytest.mark.parametrize("pivot", [None, 1])
def test_a_missing_share_empties_only_its_own_bar(ax, pivot):
    parts = mck.shares(ax, [0, 1, 2], [0, 1, 2, 3], GAP, kind="bar", pivot=pivot)
    ends = [[(b.get_y(), b.get_height()) for b in bars] for bars in parts.bins]
    if pivot is None:
        assert np.allclose(
            [bars[0] for bars in ends], [(0, 0.2), (0.2, 0.3), (0.5, 0.5)]
        )
    else:
        assert np.allclose(
            [bars[0] for bars in ends], [(0, -0.2), (0, 0.3), (0.3, 0.5)]
        )
    assert np.all(np.isnan([bars[1][1] for bars in ends]))


@pytest.mark.parametrize("kind", ["area", "bar"])
def test_a_missing_share_empties_its_time_in_plotly_too(kind):
    fig = mcp.shares(go.Figure(), [0, 1, 2], [0, 1, 2, 3], GAP, kind=kind)
    for trace in fig.data:
        at = dict(zip(trace.x, trace.y, strict=True))
        assert np.isnan(at.get(1, np.nan))


def test_small_changes_beside_large_ones_are_kept(ax):
    parts = mck.waterfall(ax, list("abc"), [1e9, -1e9, 1.5], number_format="+.1f")
    numbers = [number.get_text() for number in parts.numbers]
    assert numbers == ["+1000000000.0", "-1000000000.0", "+1.5"]
    small = np.array([1e6, -1e6, 1.5], "float32")
    parts = mck.waterfall(ax, list("abc"), small)
    assert parts.increases[1].get_height() == 1.5
    with pytest.raises(ValueError, match="add a change for the rest"):
        mck.waterfall(ax, list("abc"), [5e9, -4e9, 1000000003.0], totals=[0, 2])


def test_a_rest_of_rounding_is_no_change(ax):
    parts = mck.waterfall(ax, list("abcd"), [0.1, 0.2, -0.3, 0.3])
    assert parts.increases[2].get_y() == 0
    mck.waterfall(ax, list("abc"), [0.1, 0.2, 0.3], totals=[2])


@pytest.mark.parametrize("days", [DAYS, DAYS.astype("datetime64[ns]"), DAYS.tolist()])
def test_a_waterfall_over_time_in_plotly(days):
    (bars,) = mcp.waterfall(go.Figure(), days, [1, 2, -1, 3]).data
    assert bars.width == pytest.approx(0.7 * 86_400_000)
    assert [key.isoformat()[:10] for key in bars.customdata] == DAYS.astype(
        str
    ).tolist()


def test_a_place_twice_is_refused_by_both(ax):
    with pytest.raises(ValueError, match="b is there twice"):
        mck.waterfall(ax, ["a", "b", "b"], [1, 2, 3])
    for chart, values in ((mcp.waterfall, [1, 2, 3]), (mcp.contributions, np.eye(3))):
        with pytest.raises(ValueError, match="b is there twice"):
            chart(go.Figure(), ["a", "b", "b"], values)


def test_a_wide_bin_of_a_strip_is_not_darker(ax):
    strip = mck.heat_strip(ax, 0, np.linspace(0, 10, 1001)[:-1], bins=[0, 1, 2, 10])
    assert [part.get_alpha() for part in strip] == [0.9, 0.9, 0.9]


def test_rows_write_the_day_and_the_time(ax):
    rows = mck.Rows(ax, marker_styles={"Now": {"number": "right"}})
    noon = dt.datetime(2026, 2, 1, 12, 30)
    band = [dt.date(2026, 1, 1), dt.date(2026, 3, 1)]
    rows.add("a", band=band, markers={"Now": noon}, end_numbers=True)
    assert written(ax) == ["2026-01-01", "2026-03-01", "2026-02-01 12:30"]


def test_rows_keep_the_format_of_the_axis(ax):
    from matplotlib.dates import DateFormatter

    ax.xaxis.set_major_formatter(DateFormatter("%d %b"))
    mck.Rows(ax).add("a", band=DAYS[[0, 3]], end_numbers=True)
    assert written(ax) == ["01 Jan", "04 Jan"]


def test_an_end_keeps_its_number_beside_a_marker_elsewhere(ax):
    styles = {"Today": {"number": "right"}}
    rows = mck.Rows(ax, marker_styles=styles, number_format="{:.0f}")
    rows.add("a", band=(1, 3.4), markers={"Today": 2.6}, end_numbers=True)
    assert written(ax) == ["1", "3", "3"]


def test_a_layer_and_a_marker_of_the_same_name_are_both_in_the_legend(ax):
    rows = mck.Rows(ax)
    rows.add("a", band=[0, 1], labels={"band": "Now"}, markers={"Now": 0.5})
    assert [text.get_text() for text in ax.legend().get_texts()] == ["Now", "Now"]


def test_a_row_with_a_missing_end_is_refused(ax):
    with pytest.raises(ValueError, match="band of 'a' is missing"):
        mck.Rows(ax).add("a", band=[0, np.nan])


def test_formats_are_read_with_and_without_braces(ax):
    for number_format in ("+.1f", "{:+.1f}"):
        ax.clear()
        mck.waterfall(ax, ["a"], [1], number_format=number_format)
        assert written(ax) == ["+1.0"]
        (bar,) = mcp.waterfall(
            go.Figure(), ["a"], [1], number_format=number_format
        ).data
        assert bar.texttemplate == "%{text:+.1f}"
    rows = mck.Rows(ax, number_format=".2f")
    rows.add("a", band=[0, 1], end_numbers=True)
    assert written(ax)[-2:] == ["0.00", "1.00"]
    with pytest.raises(ValueError, match="without other text"):
        mcp.fan(go.Figure(), [1], [0, 1], [[1, 2]], number_format="{:.1f} km")


def test_groups_of_hills_are_as_dark_in_both(ax):
    hills = np.random.default_rng(0).random((2, 3, 5))
    parts = mck.ridge(ax, range(5), hills)
    alpha = parts.areas[0].get_facecolor()[0, 3]
    fig = mcp.ridge(go.Figure(), range(5), hills)
    assert fig.data[1].fillcolor.endswith(f", {alpha:.4g})")


def test_incomplete_boxes(ax):
    with pytest.raises(ValueError, match="missing"):
        mck.box(ax, 0, [1, np.nan, 3])
    numbers = [[1, 2, 3], [1, np.nan, 3]]
    parts = mck.boxes(ax, [1, 2], numbers)
    assert len(parts.boxes[1].get_paths()) == 0
    box = mcp.boxes(go.Figure(), [1, 2], numbers).data[0]
    assert np.isnan(box.q1[1])


def test_one_colour_goes_before_a_colormap_of_its_name(ax):
    parts = mck.ridge(ax, range(5), np.ones((3, 5)), colors="pink")
    assert len({tuple(hill.get_facecolor()[0]) for hill in parts.areas}) == 1


def test_styles_of_dots_stay_with_their_value(ax):
    for name in ("edgecolors", "facecolors"):
        dots = mck.dots(ax, 0, [1, np.nan, 3], **{name: ["r", "g", "b"]})
        colors = getattr(dots, f"get_{name[:-1]}")()
        assert np.allclose(colors, [(1, 0, 0, 1), (0, 0, 1, 1)])


def test_the_total_has_the_colour_of_texts(ax):
    with plt.style.context("dark_background"):
        parts = mck.contributions(ax, [1, 2], [[1, 2], [3, 4]])
    assert parts.total.get_color() == "white"


def test_boxes_at_one_place_have_a_width(ax):
    parts = mck.boxes(ax, [1, 1], [[1, 2, 3], [2, 3, 4]])
    assert np.ptp(parts.boxes[0].get_paths()[0].vertices[:, 0]) == pytest.approx(0.6)


def test_unnamed_parts_are_numbered_under_the_mouse():
    fig = mcp.contributions(go.Figure(), [1], [[1, 2]], total=False)
    assert [(t.name, t.showlegend) for t in fig.data] == [
        ("Part 1", False),
        ("Part 2", False),
    ]


def test_options_that_make_no_sense_are_named(ax):
    values, hills = [[1, 2], [3, 4]], np.ones((2, 3))
    cases = [
        (lambda: mck.contributions(ax, [1, 2], values, total=5), "total must be"),
        (lambda: mck.violin(ax, 0, [1, 2, 3], peak=0), "peak must be"),
        (lambda: mck.ridge(ax, range(3), hills, peak=-1), "peak must be"),
        (lambda: mck.heatmap(ax, [1, 2], [0, 1, 2], values, levels=0), "levels must"),
        (lambda: mck.heatmap(ax, [1, 2], [0, 1, 2], values, norm="log"), "own norm"),
        (lambda: mck.waterfall(ax, ["a"], [1], colors=("r", "g")), "colors must"),
        (lambda: mcp.waterfall(go.Figure(), ["a"], [1], colors="r"), "colors must"),
        (lambda: mck.violin(ax, 0, curve=([1, 2, 3], [1, 2])), "as many densities"),
        (lambda: mck.heat_strip(ax, 0, [1, 2], bins=[0, 1, 1, 2]), "must ascend"),
    ]
    for draw, message in cases:
        with pytest.raises((TypeError, ValueError), match=message):
            draw()


def test_labels_and_lines_take_what_numpy_and_matplotlib_take(ax):
    pytest.importorskip("mplfigurekit")
    levels, values = [0.1, 0.5, 0.9], [[1, 2, 3], [2, 3, 4]]
    assert mck.fan(ax, [1, 2], levels, values, edge_labels=np.True_, lw=1).labels
    parts = mck.fan(ax, [1, 2], levels, values, edge_labels=np.False_)
    assert parts.labels is None


def test_the_export_says_what_it_leaves_out():
    fig = plt.figure()
    fig.add_subplot(121, projection="polar").plot([1, 2])
    fig.add_subplot(122).table([["a"]])
    with pytest.warns(UserWarning) as caught:
        mck.to_plotly(fig)
    texts = " ".join(str(warning.message) for warning in caught)
    assert "polar axes" in texts and "tables" in texts
    plt.close(fig)


def test_hover_texts_of_the_wrong_length_are_refused(ax):
    (line,) = ax.plot([1, 2, 3])
    bars = ax.bar([1, 2, 3], [1, 2, 3])
    for given in ({"hover": {line: ["one"]}}, {"keys": {bars: ["one"]}}):
        with pytest.raises(ValueError, match="has 3 parts, not 1"):
            mck.to_plotly(ax.figure, **given)
