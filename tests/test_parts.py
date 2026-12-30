import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import pytest

import mplchartkit as mck


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def spans(bars):
    """Return the lower and the upper end of each upright bar."""
    return [
        tuple(sorted((b.get_y(), b.get_y() + b.get_height()))) for b in bars.patches
    ]


def test_contributions_stack_away_from_zero_on_the_side_of_their_sign(ax):
    parts = mck.contributions(ax, [0, 1], [[2, -1, 3], [-2, -1, 4]])
    assert [spans(bars) for bars in parts.bars] == [
        [(0, 2), (-2, 0)],
        [(-1, 0), (-3, -2)],
        [(2, 5), (0, 4)],
    ]
    assert parts.total.get_ydata().tolist() == [4, 1]


def test_the_total_stands_in_the_middle_of_its_bar(ax):
    times = np.array(["2025-01", "2025-02", "2025-03"], dtype="datetime64[M]")
    parts = mck.contributions(ax, times, np.ones((3, 2)))
    middle = [b.get_x() + b.get_width() / 2 for b in parts.bars[0].patches]
    assert np.allclose(parts.total.get_xdata(), middle)


@pytest.mark.parametrize("missing", ["nan", "mask"])
def test_a_missing_contribution_adds_nothing(ax, missing):
    values = np.array([[1.0, -999], [-999, -999]])
    gone = values == -999
    values = np.ma.masked_array(values, gone)
    values = values.filled(np.nan) if missing == "nan" else values
    parts = mck.contributions(ax, [0, 1], values)
    assert [bar.get_height() for bar in parts.bars[1].patches] == [0, 0]
    assert parts.total.get_ydata()[0] == 1
    assert np.isnan(parts.total.get_ydata()[1])  # no part is known


def test_contributions_in_rows_have_dots_and_bars_to_the_side(ax):
    y = mck.set_rows(ax, ["a", "b"])
    parts = mck.contributions(ax, y, [[1, -2], [3, 1]], orientation="horizontal")
    bar = parts.bars[1].patches[0]
    assert (bar.get_x(), bar.get_width()) == (0, -2)
    assert bar.get_y() + bar.get_height() / 2 == pytest.approx(y[0])
    assert parts.total.get_xdata().tolist() == [-1, 4]
    assert parts.total.get_linestyle() == "None"


def test_own_totals_replace_the_sum_and_can_be_left_out(ax):
    own = mck.contributions(ax, [0, 1], [[1, 1], [2, 2]], total=[2.5, 4.1])
    assert own.total.get_ydata().tolist() == [2.5, 4.1]
    assert mck.contributions(ax, [0], [[1, 1]], total=False).total is None


def test_bars_of_a_waterfall_start_where_the_last_one_ended(ax):
    parts = mck.waterfall(
        ax, list("abcd"), [10, 4, -6, np.nan], totals=[0, -1], number_format="{:+g}"
    )
    assert spans(parts.totals) == [(0, 10), (0, 8)]
    assert spans(parts.increases) == [(10, 14)]
    assert spans(parts.decreases) == [(8, 14)]
    levels = [line[0, 1] for line in parts.lines.get_segments()]
    assert levels == [10, 14, 8]
    assert [text.get_text() for text in parts.numbers] == ["+10", "+4", "-6", "+8"]


def test_the_lines_of_a_waterfall_run_between_the_bars_also_downwards(ax):
    y = mck.set_rows(ax, ["a", "b"])
    parts = mck.waterfall(ax, y, [3, -1], orientation="horizontal", width=0.6)
    (line,) = parts.lines.get_segments()
    assert line[:, 0].tolist() == [3, 3]
    assert sorted(line[:, 1]) == pytest.approx([y[1] + 0.3, y[0] - 0.3])


def test_a_total_that_the_changes_do_not_reach_is_refused(ax):
    with pytest.raises(ValueError, match="position 2 is 9, but the changes lead to 8"):
        mck.waterfall(ax, list("abc"), [10, -2, 9], totals=[0, 2])
    rounded = [0.1, 0.2, 0.1 + 0.2]
    mck.waterfall(ax, list("abc"), rounded, totals=[2])


@pytest.mark.parametrize(
    ("call", "match"),
    [
        (lambda ax: mck.waterfall(ax, ["a"], [np.nan]), "change at position 0"),
        (lambda ax: mck.waterfall(ax, ["a"], [np.nan], totals=[0]), "at the start"),
        (lambda ax: mck.waterfall(ax, ["a"], [1, 2]), "as many values"),
        (lambda ax: mck.waterfall(ax, ["a"], [1], totals=[3]), "positions"),
        (lambda ax: mck.waterfall(ax, ["a"], [1], orientation="up"), "orientation"),
        (lambda ax: mck.contributions(ax, [0], [[1], [2]]), "one row per x"),
        (lambda ax: mck.contributions(ax, [0], [[1]], labels="ab"), "as many labels"),
        (lambda ax: mck.contributions(ax, [0], [[1]], total=[1, 2]), "as many totals"),
    ],
)
def test_wrong_input_is_named(ax, call, match):
    with pytest.raises(ValueError, match=match):
        call(ax)
    assert not ax.patches


def test_parts_have_one_entry_each_in_the_legend(ax):
    days = [dt.date(2025, 1, day) for day in (1, 2)]
    mck.contributions(ax, days, [[1, -1], [1, 1]], labels=["Sun", "Wind"])
    assert ax.get_legend_handles_labels()[1] == ["Total", "Sun", "Wind"]
    ax.clear()
    mck.waterfall(ax, ["a", "b"], [1, 2])
    assert ax.get_legend_handles_labels()[1] == ["Increase"]


def test_numbers_have_room_beyond_the_bars(ax):
    parts = mck.waterfall(ax, list("abc"), [5, -2, 4], number_format="{:g}")
    assert ax.get_ylim()[0] == 0
    assert ax.get_ylim()[1] > 7
    ax.get_figure().canvas.draw()
    inside = ax.get_window_extent()
    assert all(text.get_window_extent().y1 <= inside.y1 for text in parts.numbers)
    ax.clear()
    mck.contributions(ax, [0, 1], [[-1, -2], [-1, -1]])
    assert ax.get_ylim()[0] < -3


def test_bars_at_uneven_rows_do_not_overlap(ax):
    parts = mck.contributions(ax, [4, 2, 1], np.ones((3, 2)), orientation="horizontal")
    bars = parts.bars[0].patches
    assert [bar.get_height() for bar in bars] == pytest.approx([0.8] * 3)
    ax.clear()
    ax.plot(list("abcd"), [0] * 4)
    parts = mck.contributions(ax, ["a", "b", "d"], np.ones((3, 1)))
    assert [b.get_width() for b in parts.bars[0].patches] == pytest.approx([0.8] * 3)


@pytest.mark.parametrize("orientation", ["vertical", "horizontal"])
@pytest.mark.parametrize(
    ("values", "write"),
    [([500, -900, -300], "{:,.0f}"), ([-5, 3, 2], "{:+g}"), ([1, 2, 3], "{:.6f}")],
)
def test_numbers_lie_inside_the_axes(ax, orientation, values, write):
    places = list("abc")
    if orientation == "horizontal":
        places = mck.set_rows(ax, places)
    look = {"orientation": orientation, "number_format": write}
    parts = mck.waterfall(ax, places, values, **look)
    ax.get_figure().canvas.draw()
    inside = ax.get_window_extent()
    for text in parts.numbers:
        box = text.get_window_extent()
        assert inside.x0 <= box.x0 and box.x1 <= inside.x1
        assert inside.y0 <= box.y0 and box.y1 <= inside.y1


def test_numbers_follow_the_order_of_the_bars(ax):
    parts = mck.waterfall(
        ax, list("abcd"), [3, -1, 2, np.nan], totals=[-1], number_format="{:g}"
    )
    assert [text.get_text() for text in parts.numbers] == ["3", "-1", "2", "4"]


def test_rounding_neither_refuses_nor_shows_a_total(ax):
    single = np.array([0.1, 0.2, 0.3], "f4")
    mck.waterfall(ax, list("abc"), single, totals=[2])
    ax.clear()
    parts = mck.waterfall(
        ax,
        list("abcd"),
        [0.3, -0.1, -0.2, np.nan],
        totals=[-1],
        number_format="{:g}",
    )
    assert parts.numbers[-1].get_text() == "0"


@pytest.mark.parametrize("x", [["a", "b", "a"], [1, 2, 1]])
def test_a_place_that_is_there_twice_is_refused(ax, x):
    with pytest.raises(ValueError, match="twice"):
        mck.waterfall(ax, x, [1, 2, 3])
    with pytest.raises(ValueError, match="twice"):
        mck.contributions(ax, x, np.ones((3, 1)))


def test_a_missing_place_and_a_list_instead_of_a_table_are_named(ax):
    with pytest.raises(ValueError, match="bar 1 is missing"):
        mck.contributions(ax, [0, np.nan], np.ones((2, 1)))
    with pytest.raises(ValueError, match="need a table"):
        mck.contributions(ax, [0, 1], [1, 2])


def test_the_look_of_bars_can_be_given_by_short_names(ax):
    parts = mck.contributions(ax, [0], [[1, 2]], lw=2, zorder=5)
    assert parts.bars[0].patches[0].get_linewidth() == 2
    assert parts.total.get_zorder() > 5


def test_missing_values_of_pandas_add_nothing(ax):
    pd = pytest.importorskip("pandas")
    table = pd.DataFrame({"a": [1, None], "b": [2, 3]}, dtype="Int64")
    parts = mck.contributions(ax, [0, 1], table)
    assert parts.total.get_ydata().tolist() == [3, 3]


def test_no_total_with_none(ax):
    assert mck.contributions(ax, [0], [[1]], total=None).total is None
