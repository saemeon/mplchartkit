import io

import matplotlib.pyplot as plt
import numpy as np
import pytest

import mplchartkit as mck


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def get_middle(small):
    box = small.get_window_extent()
    return (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2


def test_axes_stay_at_their_places_and_keep_their_size(ax):
    places = {"a": (1, 2), "b": (3, 5)}
    found = mck.axes_at(ax, places, size=(36, 18))
    fig = ax.get_figure()
    for change in (
        lambda: None,
        lambda: ax.set(xlim=(-5, 9), ylim=(0, 20)),
        lambda: fig.set_size_inches(9, 3),
        lambda: fig.set_dpi(50),
        lambda: ax.set_yscale("log"),
    ):
        change()
        fig.canvas.draw()
        for name, small in found.items():
            assert np.allclose(
                get_middle(small), ax.transData.transform(places[name]), atol=0.01
            )
            box = small.get_window_extent()
            size = box.width * 72 / fig.dpi, box.height * 72 / fig.dpi
            assert size == pytest.approx((36, 18))


def test_a_tight_picture_keeps_the_axes_at_their_places(ax):
    ax.scatter([0, 1], [0, 1], s=1)
    ax.axis("off")
    small = mck.axes_at(ax, {"a": (0.5, 0.5)}, size=(40, 40))["a"]
    small.axhspan(0, 1, color="red")
    small.set(xlim=(0, 1), ylim=(0, 1))
    file = io.BytesIO()
    ax.get_figure().savefig(file, bbox_inches="tight", dpi=72)
    file.seek(0)
    red = np.all(plt.imread(file)[..., :3] == (1, 0, 0), axis=2)
    rows, columns = np.nonzero(red)
    assert np.ptp(rows) + 1 == pytest.approx(40, abs=2)
    assert np.mean(columns) == pytest.approx(red.shape[1] / 2, abs=3)


def test_axes_share_their_limits_and_the_places_are_inside(ax):
    found = mck.axes_at(ax, {"a": (10, 20), "b": (30, 50)})
    found["a"].plot([0, 1], [0, 1])
    found["b"].plot([0, 5], [0, 9])
    assert found["a"].get_xlim() == found["b"].get_xlim()
    assert found["a"].get_ylim()[1] > 9
    assert ax.get_xlim()[0] < 10 < 30 < ax.get_xlim()[1]
    own = mck.axes_at(ax, {"a": (10, 20), "b": (30, 50)}, sharex=False, sharey=False)
    own["b"].plot([0, 5], [0, 9])
    assert own["a"].get_xlim() != own["b"].get_xlim()


def test_places_can_be_names_or_dates(ax):
    ax.scatter(["x", "y"], np.array(["2025-01", "2025-06"], "datetime64[D]"))
    found = mck.axes_at(ax, {"a": ("y", np.datetime64("2025-06-01"))})
    ax.get_figure().canvas.draw()
    dot = ax.transData.transform(ax.collections[0].get_offsets()[1])
    assert np.allclose(get_middle(found["a"]), dot, atol=0.01)


def test_wrong_places_are_refused(ax):
    with pytest.raises(ValueError, match="place of 'a'"):
        mck.axes_at(ax, {"a": (np.nan, 1)})
    with pytest.raises(ValueError, match="size"):
        mck.axes_at(ax, {"a": (0, 1)}, size=(0, 10))
    assert mck.axes_at(ax, {}) == {}


@pytest.mark.parametrize("scale", ["linear", "log"])
def test_axes_out_of_view_neither_draw_nor_take_room(ax, scale):
    found = mck.axes_at(ax, {"a": (1, 1), "b": (2, 2), "c": (60, 2), "d": (-1, 1)})
    for small in found.values():
        small.axhspan(0, 1, color="red")
    ax.set_xscale(scale)
    ax.set_xlim(0.5, 3)
    fig = ax.get_figure()
    fig.canvas.draw()
    assert found["a"].get_tightbbox() is not None
    assert found["c"].get_tightbbox() is None
    assert found["d"].get_tightbbox() is None
    file = io.BytesIO()
    fig.savefig(file, bbox_inches="tight", dpi=100)
    file.seek(0)
    assert plt.imread(file).shape[1] < 660
    ax.set_xlim(0.5, 100)
    fig.canvas.draw()
    assert found["c"].get_tightbbox() is not None  # back in view


def test_a_facecolor_shows_without_the_lines(ax):
    plain = mck.axes_at(ax, {"a": (0, 0)})["a"]
    filled = mck.axes_at(ax, {"a": (0, 0)}, facecolor="red")["a"]
    assert not plain.axison
    assert filled.axison and filled.patch.get_facecolor() == (1, 0, 0, 1)
    assert not any(spine.get_visible() for spine in filled.spines.values())
    assert len(filled.get_xticks()) == 0
