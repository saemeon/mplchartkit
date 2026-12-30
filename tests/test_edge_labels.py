import itertools

import matplotlib.pyplot as plt
import numpy as np
import pytest

import mplchartkit as mck

EDGES = [-np.inf, -1, 0, 1, np.inf]
SHARES = [[0.1, 0.2, 0.3, 0.4], [0.4, 0.3, 0.2, 0.1]]


@pytest.fixture
def ax():
    fig, ax = plt.subplots(layout="constrained")
    yield ax
    plt.close(fig)


def places(ax, labels):
    """Return the text and the height of each label, in units of the y axis."""
    ax.figure.canvas.draw()
    found = {}
    for text in labels.texts:
        box = text.get_window_extent()
        height = ax.transData.inverted().transform((0, (box.y0 + box.y1) / 2))[1]
        found[text.get_text()] = round(height, 2)
    return found


@pytest.mark.parametrize("kind", ["area", "step", "bar"])
def test_the_edges_are_written_where_the_last_bins_meet(ax, kind):
    parts = mck.shares(ax, [0, 1], EDGES, SHARES, kind=kind, edge_labels=True)
    assert places(ax, parts.labels) == {"-1": 0.4, "0": 0.7, "1": 0.9}


def test_the_pivot_is_written_at_zero(ax):
    parts = mck.shares(ax, [0, 1], EDGES, SHARES, pivot=0, edge_labels=True)
    assert places(ax, parts.labels) == {"-1": -0.3, "0": 0, "1": 0.2}


def test_finite_outer_edges_are_written_too(ax):
    parts = mck.shares(ax, [0, 1], [0, 5, 9], [[0.5, 0.5]] * 2, edge_labels=True)
    assert places(ax, parts.labels) == {"0": 0, "5": 0.5, "9": 1}


def test_labels_of_thin_bins_do_not_overlap(ax):
    thin = [[0.5, 0.001, 0.001, 0.498]] * 2
    parts = mck.shares(ax, [0, 1], EDGES, thin, edge_labels=True)
    ax.figure.canvas.draw()
    boxes = sorted(
        (t.get_window_extent() for t in parts.labels.texts), key=lambda b: b.y0
    )
    assert all(a.y1 <= b.y0 + 1e-6 for a, b in itertools.pairwise(boxes))


def test_a_fan_writes_its_levels(ax):
    levels = [0.1, 0.5, 0.9]
    parts = mck.fan(ax, [0, 1], levels, [[0, 1, 2], [0, 2, 6]], edge_labels=True)
    assert places(ax, parts.labels) == {"10%": 0, "50%": 2, "90%": 6}


def test_the_texts_can_be_given(ax):
    parts = mck.shares(ax, [0, 1], EDGES, SHARES, edge_labels=["a", "b", "c"])
    assert [text.get_text() for text in parts.labels.texts] == ["a", "b", "c"]
    with pytest.raises(ValueError, match="3 edges"):
        mck.shares(ax, [0, 1], EDGES, SHARES, edge_labels=["a"])


def test_no_labels_unless_asked_for(ax):
    assert mck.shares(ax, [0, 1], EDGES, SHARES).labels is None
