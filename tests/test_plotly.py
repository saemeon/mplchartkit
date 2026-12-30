"""The charts of plotly show the same numbers as those of matplotlib."""

import subprocess
import sys

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import pytest
from plotly.subplots import make_subplots

import mplchartkit as mck
import mplchartkit.plotly as mcp

DAYS = np.arange("2026-01-01", "2026-01-05", dtype="datetime64[D]")
EDGES = [-np.inf, -1, 1, 2, np.inf]
SHARES = np.array(
    [[0.1, 0.2, 0.3, 0.4], [0.4, 0.3, 0.2, 0.1], [0.25] * 4, [0, 0.5, 0.5, 0]]
)
LEVELS = [0.1, 0.25, 0.5, 0.75, 0.9]
QUANTILES = np.arange(20.0).reshape(4, 5)


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def named(fig, name):
    return [trace for trace in fig.data if trace.name == name]


def test_every_function_has_the_arguments_of_its_twin():
    import inspect

    left_out = {
        "fan": {"edge_labels"},
        "shares": {"y", "height", "edge_labels"},
        "heatmap": {"y", "height"},
        "ridge": {"quantiles"},
        "boxes": {"median_color"},
        "waterfall": {"labels"},
    }
    for name in mcp.__all__:
        theirs = set(inspect.signature(getattr(mck, name)).parameters) - {"ax"}
        ours = set(inspect.signature(getattr(mcp, name)).parameters)
        assert theirs - ours == left_out.get(name, set()), name


def test_the_kit_does_not_load_plotly_by_itself():
    code = "import sys, mplchartkit; sys.exit('plotly' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0


def test_fan_has_a_line_per_level():
    fig = mcp.fan(go.Figure(), DAYS, LEVELS[::-1], QUANTILES[:, ::-1])
    lines = {t.hovertemplate.split("<extra>")[1][:-8]: t.y for t in fig.data}
    assert {name: y.tolist() for name, y in lines.items()} == {
        f"{100 * level:g}%": QUANTILES[:, i].tolist() for i, level in enumerate(LEVELS)
    }
    shown = [t.name for t in fig.data if t.showlegend]
    assert shown == ["Middle 80%", "Middle 50%", "Median"]


def test_fan_leaves_a_gap_and_one_legend_entry():
    values = np.vstack([QUANTILES, QUANTILES])
    values[3] = np.nan
    fig = mcp.fan(go.Figure(), np.arange(8), LEVELS, values)
    outer = [t.x.tolist() for t in fig.data if t.name == "Middle 80%"]
    assert outer == [[0, 1, 2]] * 2 + [[4, 5, 6, 7]] * 2
    assert sum(bool(t.showlegend) for t in fig.data) == 3


@pytest.mark.parametrize("kind", ["area", "bar"])
@pytest.mark.parametrize("side", ["high", "low", "both"])
def test_shares_stack_as_in_matplotlib(ax, kind, side):
    options = {"pivot": 0, "pivot_side": side, "kind": kind}
    fig = mcp.shares(go.Figure(), DAYS, EDGES, SHARES, **options)
    # stack the traces as plotly does: up and down from zero, in their order
    ends = {}
    up, down = np.zeros(4), np.zeros(4)
    for trace in fig.data:
        if np.all(trace.y >= 0) and np.any(trace.y > 0):
            up = up + trace.y
            ends[trace.name, "up"] = up
        else:
            down = down + trace.y
            ends[trace.name, "down"] = down
    parts = mck.shares(ax, DAYS, EDGES, SHARES, **{**options, "kind": "bar"})
    for bars in parts.bins:
        tops = [bar.get_y() + bar.get_height() for bar in bars.patches]
        name = bars.get_label()
        if (name, "up") in ends:
            assert np.allclose(ends[name, "up"], tops[:4])
        if (name, "down") in ends:
            assert np.allclose(ends[name, "down"], tops[-4:])
    assert set(ends) >= {("< -1", "down"), ("1 to 2", "up"), ("≥ 2", "up")}


def test_shares_tell_the_share_under_the_mouse():
    fig = mcp.shares(
        go.Figure(), DAYS, EDGES, SHARES, pivot=0, pivot_side="both", kind="bar"
    )
    for trace in named(fig, "-1 to 1"):
        assert np.allclose(np.abs(trace.y), SHARES[:, 1] / 2)
        assert np.allclose(trace.text, SHARES[:, 1])
        assert list(trace.customdata) == ["-1 to 1"] * 4
    assert [t.showlegend for t in named(fig, "-1 to 1")] == [True, False]
    assert fig.layout.barmode == "relative"


def test_shares_as_areas_leave_a_gap():
    values = np.vstack([SHARES, SHARES])
    values[2] = np.nan
    fig = mcp.shares(go.Figure(), np.arange(8), EDGES, values)
    first = named(fig, "< -1")
    assert [t.x.tolist() for t in first] == [[0, 1], [3, 4, 5, 6, 7]]
    assert first[0].stackgroup != first[1].stackgroup
    assert [len(t.customdata) for t in first] == [2, 5]


def test_heatmap_has_the_densities_of_matplotlib(ax):
    edges = [0, 1, 3, 4, 5]
    mesh = mck.heatmap(ax, DAYS, edges, SHARES, levels=3)
    (cells,) = mcp.heatmap(go.Figure(), DAYS, edges, SHARES, levels=3).data
    assert np.allclose(cells.z, mesh.get_array().filled(np.nan), equal_nan=True)
    assert np.allclose(cells.text, SHARES.T)
    assert cells.customdata[1, 0] == "1 to 3"
    # a class has one colour from its lower to its upper edge
    stops = [stop for stop, _ in cells.colorscale]
    assert np.allclose(stops, [0, 1 / 3, 1 / 3, 2 / 3, 2 / 3, 1])
    colors = [color for _, color in cells.colorscale]
    assert colors[0] == colors[1] != colors[2] == colors[3] != colors[4]


@pytest.mark.parametrize("height", [0.9, -0.9])
@pytest.mark.parametrize("peak", [None, "each", 2.0])
def test_ridge_has_the_hills_of_matplotlib(ax, height, peak):
    x = np.linspace(0, 1, 5)
    hills = np.array([[0, 1, 2, 1, 0], [0, 3, 1, 0, 0], [0, 0, 1, 5, 0.0]])
    parts = mck.ridge(ax, x, hills, height=height, peak=peak)
    fig = mcp.ridge(go.Figure(), x, hills, height=height, peak=peak, labels=list("abc"))
    ours = {t.customdata[0]: t.y for t in fig.data if t.fill}
    for name, line in zip("abc", parts.lines, strict=True):
        assert np.allclose(ours[name], line.get_ydata())
    assert list(fig.layout.yaxis.ticktext) == ["a", "b", "c"]
    # the hill that others reach into is drawn first
    assert next(iter(ours)) == ("a" if height > 0 else "c")


def test_contributions_and_their_total():
    values = np.array([[1, -2, 3], [np.nan, 1, 1], [np.nan] * 3])
    fig = mcp.contributions(go.Figure(), DAYS[:3], values, labels=["a", "b", "c"])
    assert [t.name for t in fig.data] == ["a", "b", "c", "Total"]
    assert np.allclose(fig.data[1].y, values[:, 1], equal_nan=True)
    assert np.allclose(fig.data[3].y, [2, 2, np.nan], equal_nan=True)
    assert list(fig.data[0].customdata) == ["a"] * 3
    assert fig.layout.barmode == "relative"


def test_contributions_give_back_own_keys_and_no_total():
    fig = mcp.contributions(
        go.Figure(), ["x"], [[1, 2]], labels=["a", "b"], keys=[7, 8], total=False
    )
    assert [t.customdata[0] for t in fig.data] == [7, 8]


def test_panels_share_colours_and_legend():
    fig = make_subplots(1, 2)
    for col in (1, 2):
        place = {"row": 1, "col": col}
        mcp.contributions(fig, DAYS, SHARES, labels=list("abcd"), **place)
    first, second = fig.data[:5], fig.data[5:]
    assert [t.showlegend for t in fig.data] == [True] * 5 + [False] * 5
    assert [t.marker.color for t in first] == [t.marker.color for t in second]
    assert {t.xaxis for t in second} == {"x2"}


def test_waterfall_adds_up():
    values = [42, 13, -21, np.nan]
    names = ["Monday", "New", "Lost", "Friday"]
    (bars,) = mcp.waterfall(go.Figure(), names, values, totals=[0, -1]).data
    assert list(bars.y) == [42, 13, -21, 34]
    assert list(bars.measure) == ["absolute", "relative", "relative", "absolute"]
    assert list(bars.customdata) == names


def test_boxes_do_not_call_their_ends_minimum():
    numbers = [[0, 1, 2, 3, 4], [1, 2, 3, 4, 5]]
    box, target = mcp.boxes(go.Figure(), ["a", "b"], numbers).data
    assert [box.lowerfence[0], box.q1[0], box.median[0], box.q3[0]] == [0, 1, 2, 3]
    assert box.upperfence[0] == 4
    assert box.hoverinfo == "skip"
    assert "Lower end" in target.hovertemplate
    assert target.base[1] + target.y[1] == 5


def test_a_mean_stands_under_the_mouse():
    numbers = [[0, 1, 2, 3, 4], [1, 2, 3, 4, 5]]
    _, target = mcp.boxes(go.Figure(), ["a", "b"], numbers, mean=[2.5, 3.5]).data
    assert "Mean: %{customdata[5]}" in target.hovertemplate
    assert target.customdata[1].tolist() == [1, 2, 3, 4, 5, 3.5]
    assert target.base[1] + target.y[1] == 5


def test_widths_of_dates_are_days():
    for x in (DAYS, DAYS.tolist()):  # NumPy's and Python's dates
        fig = mcp.contributions(go.Figure(), x, SHARES, width=2)
        assert fig.data[0].width == 2 * 86_400_000
    fig = mcp.contributions(go.Figure(), [1, 2, 3, 4], SHARES, width=2)
    assert fig.data[0].width == 2


def test_colours_come_from_the_template():
    dark = go.Figure(layout={"template": "plotly_dark"})
    fig = mcp.contributions(dark, [1], [[1.0]])
    assert fig.data[0].marker.color == "rgba(99, 110, 250, 1)"
    assert fig.data[1].line.color == "rgba(242, 245, 250, 1)"
    own = go.Figure(layout={"colorway": ["rgb(1, 2, 3)"]})
    clear = mcp.fan(
        go.Figure(), [1], [0.5, 0, 1], [[1, 0, 2]], color="rgba(1, 2, 3, 0.5)"
    )
    assert clear.data[-1].line.color == "rgba(1, 2, 3, 0.5)"
    assert mcp.fan(own, [1], [0.5, 0, 1], [[1, 0, 2]]).data[-1].line.color == (
        "rgba(1, 2, 3, 1)"
    )


def test_the_date_stands_once_in_a_shared_label():
    for mode, start in ((None, "%{x}: %{y"), ("x unified", "%{y")):
        fig = go.Figure(layout={"hovermode": mode})
        fig = mcp.fan(fig, DAYS, LEVELS, QUANTILES, number_format=".1f")
        assert fig.data[0].hovertemplate.startswith(start)
    assert fig.layout.yaxis.tickformat == ".1f"


def test_wrong_input_is_named():
    fig = go.Figure()
    with pytest.raises(ValueError, match="pair up"):
        mcp.fan(fig, DAYS, [0.1, 0.5], QUANTILES[:, :2])
    with pytest.raises(ValueError, match="'area' or 'bar'"):
        mcp.shares(fig, DAYS, EDGES, SHARES, kind="step")
    with pytest.raises(ValueError, match="finite edges"):
        mcp.heatmap(fig, DAYS, EDGES, SHARES)
    with pytest.raises(ValueError, match="must ascend"):
        mcp.heatmap(fig, DAYS[::-1], [0, 1, 2, 3, 4], SHARES)
    with pytest.raises(ValueError, match="as many keys"):
        mcp.contributions(fig, DAYS, SHARES, keys=["a"])
