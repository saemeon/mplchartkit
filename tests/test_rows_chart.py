import matplotlib.pyplot as plt
import numpy as np
import pytest

import mplchartkit as mck


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


@pytest.fixture
def sample():
    return np.random.default_rng(1).normal(size=50)


def markers(ax):
    return [
        tuple(c.get_offsets()[0]) for c in ax.collections if len(c.get_offsets()) == 1
    ]


def texts(ax):
    return {text.get_text(): text for text in ax.texts}


def test_a_new_row_moves_the_others_up(ax):
    rows = mck.Rows(ax)
    rows.add("a", markers={"Today": 1})
    assert markers(ax) == [(1, 1)]
    rows.add("b", markers={"Today": 5})
    assert markers(ax) == [(1, 2), (5, 1)]
    assert [label.get_text() for label in ax.get_yticklabels()] == ["a", "b"]


def test_a_center_draws_a_line_that_is_always_seen(ax):
    mck.Rows(ax, center=0).add("a", band=[5, 9])
    assert list(ax.lines[0].get_xdata()) == [0, 0]
    assert ax.get_xlim()[0] < 0


def test_no_center_no_line(ax):
    mck.Rows(ax).add("a", band=[5, 9])
    assert not ax.lines
    assert ax.get_xlim() == pytest.approx((5 - 0.16, 9 + 0.16))


def test_a_row_with_its_own_center_is_shifted_and_stretched(ax):
    rows = mck.Rows(ax, center=0)
    rows.add("change", markers={"Today": -4})
    rows.add("index", markers={"Today": 120, "Before": 90}, center=100)
    # its widest distance, 20, is as wide as the 4 of the other row
    assert markers(ax) == [(-4, 2), (4, 1), (-2, 1)]


def test_the_span_sets_how_far_a_row_is_stretched(ax):
    rows = mck.Rows(ax, center=0)
    rows.add("change", markers={"Today": 4})
    rows.add("index", markers={"Today": 120}, center=100, span=40)
    assert markers(ax)[1] == (2, 1)


def test_the_numbers_are_the_true_ones_and_the_axis_has_none(ax):
    rows = mck.Rows(ax, center=0, marker_styles={"Today": {"number": "right"}})
    rows.add("change", markers={"Today": 4})
    assert ax.xaxis.get_tick_params()["labelbottom"]
    rows.add(
        "index", markers={"Today": 120}, band=[90, 130], center=100, end_numbers=True
    )
    assert set(texts(ax)) == {"4", "120", "90", "130"}
    assert not ax.xaxis.get_tick_params()["labelbottom"]


def test_the_limits_hold_the_numbers(ax):
    rows = mck.Rows(ax, number_format="{:.6f}")
    rows.add("a", band=[0, 1], end_numbers=True)
    ax.figure.canvas.draw()
    for text in ax.texts:
        box = text.get_window_extent()
        assert ax.bbox.x0 <= box.x0
        assert box.x1 <= ax.bbox.x1


def test_the_legend_names_each_layer_and_marker_once(ax, sample):
    rows = mck.Rows(ax)
    for name in "ab":
        rows.add(name, violin=sample, markers={"Today": 0}, labels={"violin": "Past"})
    assert sorted(ax.get_legend_handles_labels()[1]) == ["Past", "Today"]


@pytest.mark.parametrize(
    "layer", ["heat_strip", "violin", "dots", "swarm", "raincloud", "band", "box"]
)
def test_each_layer_is_drawn_and_replaced_by_the_next_draw(ax, sample, layer):
    data = {"band": [0, 1], "box": [0, 1, 2]}.get(layer, [*sample, np.nan])
    rows = mck.Rows(ax, center=0)
    rows.add("a", **{layer: data})
    count = len(ax.collections) + len(ax.lines)
    assert count > 1
    assert ax.collections[0].get_gid() == f"a: {layer}"
    rows.redraw()
    assert len(ax.collections) + len(ax.lines) == count


@pytest.mark.parametrize(
    ("number", "dots", "found"),
    [(None, 1, []), ("left", 1, ["2.5"]), ("inside", 1, ["2.5"]), ("only", 0, ["2.5"])],
)
def test_a_marker_can_have_its_number(ax, number, dots, found):
    mck.Rows(ax, marker_styles={"Today": {"number": number}}).add(
        "a", markers={"Today": 2.5}
    )
    assert len(ax.collections) == dots
    assert list(texts(ax)) == found


def test_the_rows_leave_other_artists_alone(ax):
    line = ax.axvline(3)
    rows = mck.Rows(ax)
    rows.add("a", band=[0, 1])
    rows.add("b", band=[0, 1])
    assert line in ax.lines


def test_a_subclass_can_draw_a_layer_of_its_own(ax):
    class Mine(mck.Rows):
        def draw_layer(self, layer, row, data, y, scale):
            self.ax.text(scale(data)[0], y, layer)

    Mine(ax).add_row(mck.Row("a", {"note": np.array([1.0])}, {}, "C0", {}))
    assert list(texts(ax)) == ["note"]


@pytest.mark.parametrize(
    ("wrong", "match"),
    [({"band": [1]}, "2 numbers"), ({"box": [1, 2]}, "3 or 5"), ({"center": 100}, "common center"),
     ({"end_numbers": True}, "needs band"), ({"span": -1}, "positive")],
)  # fmt: skip
def test_wrong_rows_are_refused_and_not_kept(ax, wrong, match):
    rows = mck.Rows(ax)
    with pytest.raises(ValueError, match=match):
        rows.add("a", **wrong)
    assert rows.rows == []


def test_an_unknown_place_of_a_number_is_refused(ax):
    with pytest.raises(ValueError, match="place"):
        mck.Rows(ax, marker_styles={"Today": {"number": "above"}})


def test_violins_of_a_chart_have_equal_areas(ax):
    x = np.linspace(-1, 1, 101)
    rows = mck.Rows(ax)
    rows.add("narrow", violin=x)
    rows.add("wide", violin=4 * x)
    narrow, wide = [np.ptp(c.get_paths()[0].vertices[:, 1]) for c in ax.collections]
    assert (narrow, wide) == pytest.approx((0.8, 0.2), rel=0.01)
    rows.equal_areas = False
    rows.redraw()
    assert np.ptp(ax.collections[1].get_paths()[0].vertices[:, 1]) == pytest.approx(0.8)


def test_a_stretched_violin_has_the_same_area_too(ax):
    x = np.linspace(-1, 1, 101)
    rows = mck.Rows(ax, center=0)
    rows.add("change", violin=x)
    rows.add("index", violin=100 + 10 * x, center=100)
    heights = [np.ptp(c.get_paths()[0].vertices[:, 1]) for c in ax.collections]
    assert heights == pytest.approx([0.8, 0.8])


def test_a_function_can_format_the_numbers(ax):
    rows = mck.Rows(ax, number_format=lambda value: f"{value:.0%}")
    rows.add("a", band=[0.25, 0.5], end_numbers=True)
    assert set(texts(ax)) == {"25%", "50%"}


def test_rows_take_dates(ax):
    days = np.array(["2024-01-01", "2024-03-01", "2024-02-01"], "datetime64[D]")
    mck.Rows(ax).add("a", band=days[:2], markers={"Today": days[2]})
    first, last, today = plt.matplotlib.dates.date2num(days)
    assert markers(ax)[-1][0] == today
    assert ax.get_xlim()[0] < first < last < ax.get_xlim()[1]


def test_a_row_that_cannot_be_drawn_leaves_the_chart_as_it_was(ax, sample):
    rows = mck.Rows(ax)
    rows.add("a", violin=sample, markers={"Today": 0})
    before = len(ax.collections), markers(ax)
    with pytest.raises(ValueError, match="different values"):
        rows.add("b", violin=[1, 1, 1])
    assert [row.name for row in rows.rows] == ["a"]
    assert (len(ax.collections), markers(ax)) == before


def test_a_first_row_that_cannot_be_drawn_leaves_nothing(ax):
    rows = mck.Rows(ax)
    with pytest.raises(ValueError, match="different values"):
        rows.add("a", band=[0, 1], violin=[1, 1, 1])
    assert not ax.collections
    rows.add("a", band=[0, 1])
    assert len(ax.collections) == 1


def test_dates_are_written_as_dates(ax):
    days = np.array(["2024-01-01", "2024-03-01"], "datetime64[D]")
    mck.Rows(ax).add("a", band=days, end_numbers=True)
    assert [text.get_text() for text in ax.texts] == ["2024-01-01", "2024-03-01"]


def test_a_marker_at_the_end_replaces_the_number_there(ax):
    rows = mck.Rows(ax, marker_styles={"Today": {"number": "right"}})
    rows.add("a", band=[1200, 9000], end_numbers=True, markers={"Today": 9000})
    assert sorted(text.get_text() for text in ax.texts) == ["1200", "9000"]


def test_numbers_stay_inside_narrow_axes():
    fig, axs = plt.subplots(1, 3, figsize=(9, 2))
    for side in ("left", "right"):
        rows = mck.Rows(
            axs[1],
            marker_styles={"Today": {"number": side}},
            number_format="{:.2f}",
        )
        value = {"left": -3.0, "right": 3.0}[side]
        rows.add("a", band=[-3, 3], markers={"Today": value})
        fig.canvas.draw()
        box, inside = axs[1].texts[-1].get_window_extent(), axs[1].bbox
        assert inside.x0 <= box.x0 < box.x1 <= inside.x1
        axs[1].clear()


def test_a_log_or_inverted_axis_is_refused(ax):
    ax.set_xscale("log")
    with pytest.raises(ValueError, match="linear"):
        mck.Rows(ax).add("a", band=[1, 10])
    ax.set_xscale("linear")
    ax.invert_xaxis()
    with pytest.raises(ValueError, match="inverted"):
        mck.Rows(ax).add("a", band=[1, 10])


def test_each_density_is_worked_out_once(ax, sample, monkeypatch):
    from mplchartkit import _calc

    calls = []
    count = _calc.get_density
    monkeypatch.setattr(_calc, "get_density", lambda x: calls.append(1) or count(x))
    rows = mck.Rows(ax, center=0)
    for i in range(5):
        rows.add(str(i), violin=sample + i, center=i)
    assert len(calls) == 5


def test_a_scaled_violin_has_the_density_of_its_scaled_sample(ax, sample):
    rows = mck.Rows(ax, center=0)
    rows.add("a", violin=sample)
    rows.add("b", violin=100 + 10 * sample, center=100)
    heights = [np.ptp(area.get_paths()[0].vertices[:, 1]) for area in ax.collections]
    assert heights[0] == pytest.approx(heights[1])


def test_errors_name_the_row_and_unknown_styles_are_refused(ax):
    with pytest.raises(ValueError, match="different") as caught:
        mck.Rows(ax).add("Oslo", violin=[3, 3])
    assert "Oslo" in caught.value.__notes__[0]
    with pytest.raises(ValueError, match="colour"):
        mck.Rows(ax, marker_styles={"Today": {"colour": "r"}})


def test_rows_go_on_after_the_axes_was_cleared(ax):
    rows = mck.Rows(ax, marker_styles={"Today": {"marker": "|"}})
    rows.add("a", markers={"Today": 1})
    assert ax.collections[-1].get_linewidth()[0] > 0
    ax.clear()
    rows.add("b", markers={"Today": 2})
    assert [text.get_text() for text in ax.get_yticklabels()] == ["a", "b"]
    assert len(ax.collections) == 2
