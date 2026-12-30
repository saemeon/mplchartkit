import matplotlib.pyplot as plt
import pytest

import mplchartkit as mck


@pytest.fixture
def ax():
    fig, ax = plt.subplots()
    yield ax
    plt.close(fig)


def test_the_first_name_is_at_the_top(ax):
    assert list(mck.set_rows(ax, ["a", "b", "c"])) == [3, 2, 1]
    assert [label.get_text() for label in ax.get_yticklabels()] == ["a", "b", "c"]
    assert ax.get_ylim() == (0.5, 3.5)


def test_the_spacing_moves_the_rows_and_the_limits(ax):
    assert list(mck.set_rows(ax, "ab", spacing=2)) == [4, 2]
    assert ax.get_ylim() == (1, 5)


def test_the_room_can_differ_at_the_top(ax):
    mck.set_rows(ax, "ab", pad=(0.5, 2))
    assert ax.get_ylim() == (0.5, 4)


@pytest.mark.parametrize("align", ["left", "right"])
def test_the_names_are_in_line_and_beside_the_axes(ax, align):
    mck.set_rows(ax, ["a", "a long name"], align=align)
    ax.figure.canvas.draw()
    boxes = [label.get_window_extent() for label in ax.get_yticklabels()]
    edge = {"left": "x0", "right": "x1"}[align]
    assert getattr(boxes[0], edge) == pytest.approx(getattr(boxes[1], edge), abs=1)
    gap = (ax.bbox.x0 - boxes[1].x1) * 72 / ax.figure.dpi
    assert gap == pytest.approx(3.5, abs=1)


def test_the_rows_have_no_marks_and_no_grid(ax):
    ax.grid(visible=True)
    mck.set_rows(ax, "ab", color="red")
    for tick in ax.yaxis.get_major_ticks():
        assert not tick.gridline.get_visible()
        assert tick.tick1line.get_markersize() == 0
        assert tick.label1.get_color() == "red"


def test_wrong_input_is_refused(ax):
    with pytest.raises(ValueError, match="no rows"):
        mck.set_rows(ax, [])
    with pytest.raises(ValueError, match="align"):
        mck.set_rows(ax, "ab", align="center")


def test_values_find_their_places_in_a_row():
    places = mck.to_row([[0, 5], [10, 20]], 3, limits=(0, 10), height=0.5)
    assert places.tolist() == [[2.75, 3], [3.25, 3.75]]
    with pytest.raises(ValueError, match="ascend"):
        mck.to_row([1], 3, limits=(1, 1))
