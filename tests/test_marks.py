import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.collections import FillBetweenPolyCollection, PathCollection
from matplotlib.colors import to_rgba
from matplotlib.dates import date2num
from matplotlib.lines import Line2D

import mplchartkit as mck
from mplchartkit import _marks


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


@pytest.fixture
def sample():
    return np.random.default_rng(1).normal(size=80)


def extent(artist):
    """Return x0, x1, y0, y1 of an area."""
    points = artist.get_paths()[0].vertices
    return (
        *points[:, 0][[points[:, 0].argmin(), points[:, 0].argmax()]],
        *points[:, 1][[points[:, 1].argmin(), points[:, 1].argmax()]],
    )


def test_a_band_spans_its_values_and_its_height(ax):
    assert extent(mck.band(ax, 2, 1, 4, height=0.5)) == (1, 4, 1.75, 2.25)


def test_a_band_takes_dates(ax):
    low, high = dt.date(2024, 1, 1), dt.date(2024, 3, 1)
    assert extent(mck.band(ax, 0, low, high))[:2] == (date2num(low), date2num(high))


def test_a_box_of_five_numbers_has_whiskers(ax):
    parts = mck.box(ax, 1, [0, 2, 3, 5, 9], height=1)
    assert extent(parts.box) == (2, 5, 0.5, 1.5)
    assert [list(line.get_xdata()) for line in parts.whiskers] == [[0, 2], [5, 9]]
    assert list(parts.median.get_xdata()) == [3, 3]


def test_a_box_of_three_numbers_has_no_whiskers(ax):
    assert mck.box(ax, 1, [2, 3, 5]).whiskers == []


@pytest.mark.parametrize("numbers", [[1, 2], [3, 2, 1], [1, np.nan, 3]])
def test_a_box_refuses_wrong_numbers(ax, numbers):
    with pytest.raises(ValueError, match="box"):
        mck.box(ax, 1, numbers)


@pytest.mark.parametrize(
    ("side", "low", "high"), [("both", 1, 3), ("low", 0, 2), ("high", 2, 4)]
)
def test_a_violin_is_as_thick_as_its_height_at_the_peak(ax, side, low, high):
    curve = [0, 1, 2], [0, 5, 0]
    area = mck.violin(ax, 2, curve=curve, side=side, height=2).violin
    assert extent(area) == (0, 2, low, high)


def test_violins_with_the_same_peak_can_be_compared(ax):
    area = mck.violin(
        ax, 0, curve=([0, 1, 2], [0, 5, 0]), side="high", height=1, peak=10
    ).violin
    assert extent(area)[3] == 0.5


def test_the_density_of_a_sample_ends_at_its_values(ax, sample):
    area = mck.violin(ax, 0, [*sample, np.nan]).violin
    assert extent(area)[:2] == pytest.approx((sample.min(), sample.max()))


def test_a_density_of_zero_is_flat(ax):
    assert extent(mck.violin(ax, 1, curve=([0, 1], [0, 0])).violin)[2:] == (1, 1)


def test_a_violin_refuses_one_value(ax):
    with pytest.raises(ValueError, match="two different values"):
        mck.violin(ax, 0, [1, 1, 1])


def test_a_violin_takes_a_sample_or_a_curve(ax):
    with pytest.raises(TypeError):
        mck.violin(ax, 0)
    with pytest.raises(TypeError):
        mck.violin(ax, 0, [1, 2], curve=([0, 1], [1, 1]))


def test_a_heat_strip_is_darkest_at_the_highest_count(ax):
    strip = mck.heat_strip(ax, 0, histogram=([1, 0, 4], [0, 1, 2, 3]), label="n")
    assert [extent(bin_)[:2] for bin_ in strip] == [(0, 1), (2, 3)]  # no empty bin
    assert [bin_.get_alpha() for bin_ in strip] == [0.3, 0.9]
    assert ax.get_legend_handles_labels()[1] == ["n"]


def test_a_heat_strip_counts_a_sample(ax):
    strip = mck.heat_strip(ax, 0, [0.1, 0.2, 1.5], bins=[0, 1, 2])
    assert [bin_.get_alpha() for bin_ in strip] == [0.9, 0.5]


def test_jitter_stays_in_the_row_and_repeats(ax, sample):
    first, second = (mck.dots(ax, 3, sample, spread="jitter", height=1) for _ in "ab")
    places = first.get_offsets()
    assert np.all(np.abs(places[:, 1] - 3) <= 0.5)
    np.testing.assert_array_equal(places, second.get_offsets())


def test_given_distances_belong_to_their_values(ax):
    dots = mck.dots(ax, 1, [5, np.nan, 7], spread=[0.1, 0.2, 0.3])
    np.testing.assert_allclose(dots.get_offsets(), [[5, 1.1], [7, 1.3]])
    with pytest.raises(ValueError, match="distances"):
        mck.dots(ax, 1, [5, 6], spread=[0.1])


def pixel_gaps(ax, dots):
    """Return the smallest distance between two dots, in their diameters."""
    places = ax.transData.transform(dots.get_offsets())
    apart = np.linalg.norm(places[:, None] - places[None], axis=2)
    diameter = np.sqrt(dots.get_sizes()[0]) * ax.figure.dpi / 72
    return apart[np.triu_indices(len(places), 1)].min() / diameter


def test_the_dots_of_a_swarm_touch_but_do_not_overlap(ax, sample):
    ax.set_ylim(-1, 1)
    dots = mck.dots(ax, 0, sample, spread="swarm", height=2)
    assert pixel_gaps(ax, dots) == pytest.approx(1, abs=1e-6)
    np.testing.assert_allclose(np.sort(dots.get_offsets()[:, 0]), np.sort(sample))


def test_a_swarm_follows_the_size_and_the_limits(ax, sample):
    ax.set_ylim(-1, 1)
    dots = mck.dots(ax, 0, sample, spread="swarm", height=9)
    ax.figure.set_size_inches(4, 9)
    ax.set(xlim=(-9, 9), ylim=(-3, 3))
    assert pixel_gaps(ax, dots) == pytest.approx(1, abs=1e-6)


def test_the_places_of_a_swarm_are_final_before_the_figure_is_drawn(ax, sample):
    ax.set_ylim(-1, 1)
    dots = mck.dots(ax, 0, sample, spread="swarm")
    before = np.array(dots.get_offsets())
    ax.figure.canvas.draw()
    np.testing.assert_allclose(dots.get_offsets(), before)


def test_a_crowded_swarm_stays_in_its_row(ax):
    ax.set_ylim(-5, 5)
    dots = mck.dots(ax, 0, np.zeros(200) + 1, spread="swarm", height=0.5)
    assert np.abs(dots.get_offsets()[:, 1]).max() == pytest.approx(0.25)


def test_an_empty_sample_draws_no_dots(ax):
    for spread in (None, "jitter", "swarm"):
        assert len(mck.dots(ax, 0, [], spread=spread).get_offsets()) == 0
    ax.figure.canvas.draw()


def test_dots_refuse_an_unknown_spread(ax):
    with pytest.raises(ValueError, match="spread"):
        mck.dots(ax, 0, [1, 2], spread="bees")


def test_a_raincloud_fills_its_row(ax, sample):
    ax.set_ylim(0, 2)
    parts = mck.raincloud(ax, 1, sample, height=1)
    assert extent(parts.violin)[2:] == (1, 1.5)
    assert extent(parts.box.box)[:2] == pytest.approx(np.quantile(sample, [0.25, 0.75]))
    assert parts.dots.get_offsets()[:, 1].min() >= 0.5
    assert parts.dots.get_offsets()[:, 1].max() < extent(parts.box.box)[2]


def test_each_call_takes_one_colour_of_the_cycle(ax, sample):
    def color(artist):
        return tuple(artist.get_facecolor()[0][:3])

    draw = [
        lambda: mck.band(ax, 0, 0, 1),
        lambda: mck.box(ax, 0, [1, 2, 3, 4, 5]).box,
        lambda: mck.violin(ax, 0, sample).violin,
        lambda: mck.heat_strip(ax, 0, sample)[0],
        lambda: mck.dots(ax, 0, sample),
        lambda: mck.dots(ax, 0, sample, spread="swarm"),
        lambda: mck.raincloud(ax, 0, sample).violin,
    ]
    expected = [plt.matplotlib.colors.to_rgb(f"C{i}") for i in range(len(draw))]
    assert [color(f()) for f in draw] == expected


def test_only_areas_lines_and_dots_are_drawn(ax, sample):
    """Other programs read these artists; an area has no gaps and runs along x."""
    mck.band(ax, 0, 0, 1)
    mck.raincloud(ax, 1, sample)
    mck.heat_strip(ax, 2, sample)
    for artist in [*ax.collections, *ax.lines, *ax.patches, *ax.texts, *ax.images]:
        assert isinstance(artist, FillBetweenPolyCollection | PathCollection | Line2D)
        if isinstance(artist, FillBetweenPolyCollection):
            assert artist.t_direction == "x"
            assert len(artist.get_paths()) == 1


def test_a_smaller_bandwidth_shows_more_detail(ax):
    sample = np.concatenate([np.linspace(0, 1, 30), np.linspace(2.5, 3.5, 30)])
    smooth, sharp = (
        mck.violin(ax, 0, sample, side="high", bw_adjust=b) for b in (1, 0.3)
    )
    low = [a.violin.get_paths()[0].vertices for a in (smooth, sharp)]
    middle = [
        v[(np.abs(v[:, 0] - 1.75) < 0.05) & (v[:, 1] > 0)][:, 1].max() for v in low
    ]
    assert middle[1] < 0.1 * middle[0]


def test_a_violin_marks_its_quantiles(ax):
    sample = np.arange(101.0)
    lines = mck.violin(ax, 2, sample, height=1, quantiles=[0.5]).quantiles
    ((x0, low), (x1, high)) = lines.get_segments()[0]
    assert (x0, x1) == (50, 50)
    assert (low, high) == pytest.approx((1.5, 2.5), abs=0.01)
    # the area of a flat curve from 0 to 4 is halved at 2
    lines = mck.violin(
        ax, 0, curve=([0, 4], [1, 1]), side="high", height=1, quantiles=[0.5]
    ).quantiles
    assert lines.get_segments()[0].tolist() == [[2, 0], [2, 1]]


def test_a_part_of_a_violin_keeps_the_scale_of_the_whole(ax):
    curve = ([0, 2, 4], [0, 1, 0])
    tail = mck.violin(ax, 0, curve=curve, side="high", height=1, part=(3, None)).violin
    assert extent(tail) == pytest.approx((3, 4, 0, 0.5))
    middle = mck.violin(ax, 0, curve=curve, height=1, part=(1, 3), quantiles=[0.5, 1])
    assert extent(middle.violin) == pytest.approx((1, 3, -0.5, 0.5))
    assert len(middle.quantiles.get_segments()) == 1  # the other one lies outside
    nothing = mck.violin(ax, 0, curve=curve, part=(5, None)).violin
    assert not len(nothing.get_paths()) or not len(nothing.get_paths()[0].vertices)


@pytest.mark.parametrize(("side", "sign"), [("high", 1), ("low", -1)])
@pytest.mark.parametrize("spread", ["swarm", "jitter"])
def test_dots_stand_on_their_line(ax, sample, side, sign, spread):
    ax.set(xlim=(-4, 4), ylim=(-1, 1))
    drawn = mck.dots(ax, 0, np.round(sample), spread=spread, side=side, height=0.8)
    away = sign * drawn.get_offsets()[:, 1]
    assert away.min() >= 0
    assert 0.1 < away.max() <= 0.8 + 1e-9


def test_dots_of_a_one_sided_swarm_do_not_overlap(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    drawn = mck.dots(ax, 0, [0.5] * 4, spread="swarm", side="high", height=1, s=25)
    y = np.sort(ax.transData.transform(drawn.get_offsets())[:, 1])
    dot = 5 * ax.figure.dpi / 72
    assert np.diff(y) == pytest.approx([dot] * 3)
    assert y[0] - ax.transData.transform((0, 0))[1] == pytest.approx(dot / 2)


def test_a_marker_without_a_face_can_be_seen(ax):
    assert mck.dots(ax, 0, [1, 2], marker="|").get_linewidth()[0] > 0
    assert mck.dots(ax, 0, [1, 2]).get_linewidth()[0] == 0


@pytest.mark.parametrize("spread", [None, "swarm"])
def test_colours_stay_with_their_dots(ax, spread):
    drawn = mck.dots(ax, 0, [1, np.nan, 3], spread=spread, color=["r", "g", "b"])
    assert drawn.get_facecolor()[:, :3].tolist() == [[1, 0, 0], [0, 0, 1]]


@pytest.mark.parametrize("bins", [10, np.int64(10), "auto", [-3, 0, 3]])
def test_a_heat_strip_takes_the_bins_of_numpy(ax, sample, bins):
    edges = np.histogram_bin_edges(sample, bins)
    strips = mck.heat_strip(ax, 0, sample, bins=bins)
    assert extent(strips[0])[0] == pytest.approx(edges[0])
    assert extent(strips[-1])[1] == pytest.approx(edges[-1])


def test_one_alpha_of_a_heat_strip_is_that_of_the_highest_count(ax):
    strips = mck.heat_strip(ax, 0, histogram=([1, 2], [0, 1, 2]), alpha=0.5)
    assert [strip.get_alpha() for strip in strips] == pytest.approx([0.3, 0.5])


def test_masked_values_are_left_out(ax):
    masked = np.ma.masked_equal([1.0, 2, 3, 4, -999], -999)
    assert extent(mck.violin(ax, 0, masked).violin)[:2] == (1, 4)
    assert len(mck.dots(ax, 0, masked).get_offsets()) == 4


def test_missing_densities_of_a_curve_are_left_out(ax):
    curve = ([0, 1, 2, 3], [0, 1, np.nan, 0])
    body = mck.violin(ax, 0, curve=curve, height=0.8).violin
    assert extent(body) == pytest.approx((0, 3, -0.4, 0.4))
    assert len(body.get_paths()) == 1
    mck.violin(ax, 0, curve=([0, 1], [np.nan, np.nan]))
    with pytest.raises(ValueError, match="ascend"):
        mck.violin(ax, 0, curve=([3, 2, 1], [0, 1, 0]))


def test_hollow_marks_keep_their_edge(ax, sample):
    hollow = {"facecolor": "none", "edgecolor": "r"}
    assert mck.dots(ax, 0, sample, **hollow).get_linewidth()[0] > 0
    parts = mck.box(ax, 0, [1, 2, 3, 4, 5], **hollow)
    assert parts.box.get_linewidth()[0] > 0
    assert parts.whiskers[0].get_color() == (1, 0, 0)
    assert mck.boxes(ax, [0], [[1, 2, 3]], **hollow).boxes[0].get_linewidth()[0] > 0


def test_a_swarm_takes_a_marker_but_one_size(ax, sample):
    square = mck.dots(ax, 0, sample, spread="swarm", marker="s")
    assert len(square.get_paths()[0].vertices) == 5
    for wrong in ({"c": sample}, {"s": np.ones(len(sample))}):
        with pytest.raises(TypeError, match="one size s"):
            mck.dots(ax, 0, sample, spread="swarm", **wrong)


def test_a_swarm_appears_in_a_legend(ax, sample):
    mck.dots(ax, 0, sample, spread="swarm", label="Days", color="C3")
    legend = ax.legend()
    ax.get_figure().canvas.draw()
    assert [text.get_text() for text in legend.get_texts()] == ["Days"]
    (handle,) = legend.legend_handles
    assert len(handle.get_offsets()) > 0
    assert np.allclose(handle.get_facecolor()[0], to_rgba("C3"))


def test_numbers_of_polars_are_read():
    polars = pytest.importorskip("polars")
    table = polars.DataFrame({"a": [1, None], "b": [2, 3]})
    expected = [[1, 2], [np.nan, 3]]
    np.testing.assert_array_equal(_marks.as_floats(table), expected)
    np.testing.assert_array_equal(_marks.as_floats(table["a"]), [1, np.nan])
