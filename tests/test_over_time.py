import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.dates import date2num

import mplchartkit as mck

DAYS = [dt.date(2024, 1, 1), dt.date(2024, 2, 1), dt.date(2024, 4, 1)]


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def sides(area, at):
    points = area.get_paths()[0].vertices
    ys = [points[np.isclose(points[:, 0], x), 1] for x in at]
    return [(y.min(), y.max()) for y in ys]


def test_boxes_stand_at_their_times(ax):
    numbers = [[0, 1, 2, 3, 4], [1, 2, 3, 4, 5], [2, 3, 4, 5, 6]]
    parts = mck.boxes(ax, DAYS, numbers, label="a")
    at = date2num(DAYS)
    for box, x, row in zip(parts.boxes, at, numbers, strict=True):
        half = 0.3 * 31  # of the smallest distance, from January to February
        assert sides(box, [x - half, x + half]) == [(row[1], row[3])] * 2
    assert len(parts.whiskers.get_segments()) == 6
    assert [line[0, 1] for line in parts.medians.get_segments()] == [2, 3, 4]
    assert ax.get_legend_handles_labels()[1] == ["a"]


def test_boxes_of_three_numbers_have_no_whiskers(ax):
    assert mck.boxes(ax, [0, 1], [[1, 2, 3]] * 2).whiskers is None


@pytest.mark.parametrize("numbers", [[[1, 2]], [[3, 2, 1]], np.zeros((0, 3))])
def test_boxes_refuse_wrong_numbers(ax, numbers):
    with pytest.raises(ValueError, match="box"):
        mck.boxes(ax, range(len(numbers)), numbers)


def test_a_fan_pairs_its_levels_from_the_outside_in(ax):
    values = [[0, 1, 2, 3, 4], [1, 2, 3, 4, 5]]
    parts = mck.fan(ax, [0, 1], [0.1, 0.25, 0.5, 0.75, 0.9], values)
    assert sides(parts.bands[0], [0, 1]) == [(0, 4), (1, 5)]
    assert sides(parts.bands[1], [0, 1]) == [(1, 3), (2, 4)]
    assert list(parts.median.get_ydata()) == [2, 3]


def test_a_fan_takes_its_levels_in_any_order(ax):
    parts = mck.fan(ax, [0, 1], [0.9, 0.1], [[4, 0], [5, 1]])
    assert sides(parts.bands[0], [0, 1]) == [(0, 4), (1, 5)]
    assert parts.median is None


def test_the_middle_of_a_fan_is_equally_dark_for_any_number_of_bands(ax):
    for pairs in (1, 3, 6):
        levels = np.linspace(0.05, 0.95, 2 * pairs)
        parts = mck.fan(ax, [0, 1], levels, np.tile(levels, (2, 1)))
        middle = parts.scale.to_rgba(0.5)
        assert middle[3] == pytest.approx(0.77)


@pytest.mark.parametrize("levels", [[0.1, 0.8], [0.5], [0.1, 0.1, 0.9, 0.9]])
def test_a_fan_refuses_levels_without_a_partner(ax, levels):
    with pytest.raises(ValueError, match="levels"):
        mck.fan(ax, [0], levels, [levels])


EDGES = [-np.inf, -1, 1, np.inf]
SHARES = [[0.2, 0.5, 0.3], [0.1, 0.6, 0.3], [0.3, 0.3, 0.4]]


@pytest.mark.parametrize(
    ("pivot", "side", "first"),
    [
        (None, "high", [(0, 0.2), (0.2, 0.7), (0.7, 1)]),
        (-1, "high", [(-0.2, 0), (0, 0.5), (0.5, 0.8)]),
        (0, "high", [(-0.2, 0), (0, 0.5), (0.5, 0.8)]),
        (0, "low", [(-0.7, -0.5), (-0.5, 0), (0, 0.3)]),
        (0, "both", [(-0.45, -0.25), (-0.25, 0.25), (0.25, 0.55)]),
    ],
)
@pytest.mark.parametrize("kind", ["area", "step", "bar"])
def test_shares_stack_away_from_the_pivot(ax, pivot, side, first, kind):
    look = {"pivot": pivot, "pivot_side": side, "kind": kind}
    bins = mck.shares(ax, DAYS, EDGES, SHARES, **look).bins
    if kind == "bar":
        ends = []
        for b in bins:  # a bin on both sides of zero has two bars per time
            first_bars = b[:: len(DAYS)]
            tips = [(bar.get_y(), bar.get_y() + bar.get_height()) for bar in first_bars]
            ends.append((np.min(tips), np.max(tips)))
    else:
        ends = [sides(b, [date2num(DAYS[0])])[0] for b in bins]
    np.testing.assert_allclose(ends, first, atol=1e-12)


def test_bars_below_the_pivot_point_down_from_zero(ax):
    bins = mck.shares(ax, DAYS, EDGES, SHARES, pivot=-1, kind="bar").bins
    assert (bins[0][0].get_y(), bins[0][0].get_height()) == pytest.approx((0, -0.2))


def test_bars_are_as_wide_as_their_time(ax):
    bins = mck.shares(ax, DAYS, EDGES, SHARES, kind="bar").bins
    # January and February have 31 and 60 days to the next one; the last, the median
    widths = [bar.get_width() for bar in bins[0]]
    assert widths == pytest.approx([0.8 * 31, 0.8 * 60, 0.8 * 45.5])


def test_the_scale_of_shares_has_a_colour_per_bin(ax):
    colors = ["red", "white", "blue"]
    scale = mck.shares(ax, DAYS, EDGES, SHARES, colors=colors).scale
    found = scale.to_rgba([-5, 0, 5])[:, :3]
    np.testing.assert_array_equal(found, [[1, 0, 0], [1, 1, 1], [0, 0, 1]])
    ax.figure.colorbar(scale, ax=ax)


def test_shares_have_no_scale_with_one_finite_edge(ax):
    parts = mck.shares(ax, [0, 1], [-np.inf, 0, np.inf], [[0.4, 0.6]] * 2)
    assert parts.scale is None
    assert ax.get_legend_handles_labels()[1] == ["< 0", "≥ 0"]


@pytest.mark.parametrize(
    "wrong",
    [{"pivot": 9, "edges": [0, 1, 2, 3]}, {"kind": "line"}, {"colors": ["red"]},
     {"labels": ["a"]}, {"edges": [0, 1]}, {"edges": [3, 2, 1, 0]}, {"pivot": 0, "pivot_side": "up"}],
)  # fmt: skip
def test_shares_refuse_wrong_input(ax, wrong):
    with pytest.raises(ValueError, match=r"\w"):
        mck.shares(ax, DAYS, **{"edges": EDGES, "values": SHARES, **wrong})


def test_a_heatmap_shows_densities_in_cells_up_to_the_next_time(ax):
    mesh = mck.heatmap(ax, DAYS, [0, 1, 3], [[0.5, 0.5], [0, 1], [1, 0]])
    np.testing.assert_allclose(
        mesh.get_array().filled(-1), [[0.5, -1, 1], [0.25, 0.5, -1]]
    )
    starts = mesh.get_coordinates()[0, :, 0] - date2num(DAYS[0])
    np.testing.assert_allclose(starts, [0, 31, 91, 91 + 45.5])


def test_the_levels_of_a_heatmap_include_their_upper_edge(ax):
    mesh = mck.heatmap(ax, [0, 1], [0, 1, 2], [[0.5, 1], [0.6, 0.1]], levels=2)
    ax.figure.canvas.draw()
    alphas = mesh.get_facecolor().reshape(2, 2, 4)[..., 3]
    # a colormap has 256 steps
    np.testing.assert_allclose(alphas, [[0.5, 1], [1, 0.5]], atol=1 / 256)


@pytest.mark.parametrize("edges", [[0, np.inf], [[0, 1]]])
def test_a_heatmap_refuses_open_bins(ax, edges):
    with pytest.raises(ValueError, match="finite edges"):
        mck.heatmap(ax, [0], edges, [[1]])


def test_the_first_hill_is_at_the_top_and_a_lower_one_in_front(ax):
    parts = mck.ridge(
        ax, [0, 1, 2], [[0, 1, 0], [0, 2, 0]], labels="ab", height=1, peak=2
    )
    assert list(parts.y) == [1, 0]
    assert [t.get_text() for t in ax.get_yticklabels()] == ["a", "b"]
    assert list(parts.lines[0].get_ydata()) == [1, 1.5, 1]
    assert list(parts.lines[1].get_ydata()) == [0, 1, 0]
    assert parts.lines[0].get_zorder() < parts.areas[1].get_zorder()


def test_each_hill_can_have_its_own_peak(ax):
    parts = mck.ridge(ax, [0, 1, 2], [[0, 1, 0], [0, 2, 0]], height=1, peak="each")
    assert [line.get_ydata().max() for line in parts.lines] == [2, 1]


@pytest.mark.parametrize("colors", ["red", (1, 0, 0), ["red", "red"]])
def test_hills_take_one_colour_or_several(ax, colors):
    parts = mck.ridge(ax, [0, 1], [[0, 1], [1, 0]], colors=colors)
    for area in parts.areas:
        assert tuple(area.get_facecolor()[0][:3]) == (1, 0, 0)


def test_a_table_of_the_wrong_shape_is_named(ax):
    with pytest.raises(ValueError, match=r"shape \(2, 3\).*not \(3, 2\)"):
        mck.fan(ax, [0, 1], [0.1, 0.5, 0.9], np.zeros((3, 2)))


def hills():
    x = np.linspace(-4, 4, 81)
    return x, np.array(
        [[np.exp(-((x - m - g) ** 2)) for g in (0, 1)] for m in (0, 1, 2)]
    )


def test_a_ridge_compares_groups_within_each_row(ax):
    x, densities = hills()
    parts = mck.ridge(ax, x, densities, groups=["a", "b"], labels=["1", "2", "3"])
    assert len(parts.areas) == 6
    # both groups of a row stand on the same foot, in the colours of the cycle
    feet = [line.get_ydata()[0] for line in parts.lines]
    assert feet == pytest.approx([2, 2, 1, 1, 0, 0], abs=1e-3)
    assert [line.get_color() for line in parts.lines] == ["C0", "C1"] * 3
    assert ax.get_legend_handles_labels()[1] == ["a", "b"]
    assert parts.areas[0].get_alpha() == pytest.approx(1 - 0.4**0.5)


def test_hills_of_a_negative_height_hang_down_over_the_row_below(ax):
    x, densities = hills()
    parts = mck.ridge(ax, x, densities[:, 0], height=-1.5, peak=1)
    assert parts.lines[0].get_ydata().min() == pytest.approx(2 - 1.5)
    assert parts.areas[0].get_paths()[0].vertices[:, 1].min() == pytest.approx(0.5)
    assert parts.areas[0].get_zorder() > parts.areas[1].get_zorder()


def test_a_ridge_refuses_names_without_groups(ax):
    x, densities = hills()
    with pytest.raises(ValueError, match="groups need"):
        mck.ridge(ax, x, densities[:, 0], groups=["a", "b"])
    with pytest.raises(ValueError, match="columns"):
        mck.ridge(ax, x[1:], densities)


@pytest.mark.parametrize(("vmax", "end"), [(None, "neither"), (0.1, "max")])
def test_the_colorbar_of_a_heatmap_shows_a_density_above_vmax(ax, vmax, end):
    mesh = mck.heatmap(ax, [0, 1], [0, 1, 2], [[0.2, 0.8], [0.5, 0.5]], vmax=vmax)
    assert ax.figure.colorbar(mesh).extend == end


def test_heatmaps_in_rows_are_one_mesh_with_the_same_densities(ax):
    given = np.array([[0.2, 0.8], [0.5, 0.5]])
    whole = mck.heatmap(ax, [0, 1], [10, 12, 20], given)
    rows = mck.heatmap(ax, [0, 1], [10, 12, 20], [given, given], y=[2, 1], height=0.5)
    # the edge at 12 is a fifth of the way up
    sides = np.asarray(rows.get_coordinates())[:, 0, 1]
    np.testing.assert_allclose(sides, [0.75, 0.85, 1.25, 1.75, 1.85, 2.25])
    small = np.ma.asarray(rows.get_array())
    np.testing.assert_allclose(small[:2], whole.get_array())
    np.testing.assert_allclose(small[3:], whole.get_array())
    assert small.mask[2].all()  # nothing between the rows


def test_the_first_values_belong_to_the_first_place(ax):
    one, two = [[1.0, 0]], [[0, 1.0]]
    mesh = mck.heatmap(ax, [0], [0, 1, 2], [one, two], y=mck.set_rows(ax, "ab"))
    drawn = np.ma.asarray(mesh.get_array()).filled(0)[:, 0]
    assert drawn.tolist() == [0, 1, 0, 1, 0]  # from below: row b, the gap, row a


def test_rows_of_different_units_have_comparable_densities(ax):
    given = np.full((2, 1, 2), 0.5)
    mesh = mck.heatmap(ax, [0], [[0, 1, 2], [0, 100, 200]], given, y=[2, 1])
    # half of the values in half of the row
    assert np.ma.compressed(mesh.get_array()).tolist() == [1, 1, 1, 1]


@pytest.mark.parametrize(
    ("edges", "values", "y", "match"),
    [
        ([0, 1, 2], np.ones((2, 1, 2)), [2, 1.5], "overlap"),
        ([0, 1, 2], np.ones((3, 1, 2)), [2, 1], "shape"),
        ([[0, 1, 2]] * 2, np.ones((2, 1, 2)), None, "need a y"),
    ],
)
def test_wrong_heatmaps_in_rows_are_refused(ax, edges, values, y, match):
    with pytest.raises(ValueError, match=match):
        mck.heatmap(ax, [0], edges, values, y=y)


@pytest.mark.parametrize(
    ("pivot", "expected"),
    # shares of 0.25 and 0.75, a share of 1 is 0.8 high
    [(None, [(1.6, 1.8), (1.8, 2.4)]), (0, [(1.8, 2), (2, 2.6)])],
)
@pytest.mark.parametrize("kind", ["area", "bar"])
def test_shares_can_sit_in_a_row(ax, pivot, expected, kind):
    parts = mck.shares(
        ax, [0, 1], [-1, 0, 1], [[0.25, 0.75]] * 2, pivot=pivot, kind=kind, y=2
    )
    if kind == "bar":
        found = [bars[0].get_bbox().intervaly for bars in parts.bins]
        assert (parts.bins[0][0].get_height() < 0) == (pivot == 0)
    else:
        found = [area.get_paths()[0].get_extents().intervaly for area in parts.bins]
    np.testing.assert_allclose(np.sort(found), expected)


def test_a_fan_names_its_bands_by_what_they_hold(ax):
    mck.fan(ax, [0, 1], [0.05, 0.25, 0.5, 0.75, 0.95], [[1, 2, 3, 4, 5]] * 2)
    names = ax.get_legend_handles_labels()[1]
    assert names == ["Middle 90%", "Middle 50%", "Median"]


def test_the_legend_handles_of_a_fan_are_as_dark_as_its_bands(ax):
    parts = mck.fan(
        ax, [0, 1], [0.1, 0.25, 0.5, 0.75, 0.9], [[1, 2, 3, 4, 5]] * 2, alpha=0.5
    )
    outer, inner, median = parts.handles
    assert [outer.get_facecolor()[3], inner.get_facecolor()[3]] == [0.5, 0.75]
    assert median is parts.median


def test_a_ridge_marks_quantiles(ax):
    drawn = mck.ridge(ax, [0, 4], np.ones((2, 2)), height=0.5, quantiles=[0.5])
    segments = [lines.get_segments()[0].tolist() for lines in drawn.quantiles]
    assert segments == [[[2, 1], [2, 1.5]], [[2, 0], [2, 0.5]]]


def test_bars_and_cells_of_names_stand_around_their_tick(ax):
    parts = mck.shares(ax, ["a", "b"], [0, 1, 2], [[0.5, 0.5]] * 2, kind="bar")
    first = parts.bins[0][0]
    assert first.get_x() + first.get_width() / 2 == pytest.approx(0)
    mesh = mck.heatmap(ax, ["a", "b"], [0, 1, 2], [[0.5, 0.5]] * 2)
    assert mesh.get_coordinates()[0, :, 0].tolist() == [-0.5, 0.5, 1.5]


def test_bars_around_a_pivot_in_the_middle_of_a_bin_start_at_zero(ax):
    values = [[0.2, 0.6, 0.2]]
    parts = mck.shares(
        ax, [0], [0, 1, 2, 3], values, pivot=1.5, pivot_side="both", kind="bar"
    )
    bars = [(bar.get_y(), bar.get_height()) for bar in parts.bins[1]]
    assert np.allclose(bars, [(0, 0.3), (0, -0.3)])
    assert len(ax.get_legend_handles_labels()[1]) == 3


def test_a_heatmap_takes_a_count_of_numpy_and_points_beyond_its_levels(ax):
    look = {"levels": np.int64(3)}
    mesh = mck.heatmap(ax, [0, 1], [0, 1, 2], [[0.2, 0.8]] * 2, **look)
    assert mesh.norm.N == 4
    mesh = mck.heatmap(ax, [0, 1], [0, 1, 2], [[0.2, 0.8]] * 2, levels=[0, 0.1, 0.3])
    assert mesh.cmap.colorbar_extend == "max"


def test_narrow_hills_are_not_taller_than_their_row(ax):
    x = np.linspace(0, 1000, 1001)
    hills = [np.exp(-((x - middle) ** 2) / 2) for middle in (300, 600)]
    parts = mck.ridge(ax, x, hills, height=0.9)
    assert parts.lines[1].get_ydata().max() == pytest.approx(0.9)


def test_a_missing_density_leaves_the_line_on_its_hill(ax):
    parts = mck.ridge(ax, [0, 1, 2, 3], [[0, 1, np.nan, 0]], peak="each", height=0.8)
    assert parts.lines[0].get_ydata().tolist() == [0, 0.8, 0]


@pytest.mark.parametrize(
    ("draw", "message"),
    [
        (lambda ax: mck.heatmap(ax, [0], [2, 1, 0], [[0.5, 0.5]]), "ascend"),
        (lambda ax: mck.shares(ax, [], [0, 1], np.zeros((0, 1))), "no shares"),
        (lambda ax: mck.ridge(ax, [0, 1], [[1, 1]], labels=["a", "b"]), "labels"),
        (lambda ax: mck.fan(ax, [0], [-0.2, 0.5, 1.2], [[1, 2, 3]]), "levels"),
    ],
)
def test_the_new_errors_say_what_is_wrong(ax, draw, message):
    with pytest.raises(ValueError, match=message):
        draw(ax)
