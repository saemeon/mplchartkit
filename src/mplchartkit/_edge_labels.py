"""Labels at the right end of the edges between stacked areas."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import matplotlib as mpl
import numpy as np
from matplotlib.lines import Line2D

if TYPE_CHECKING:
    from collections.abc import Sequence

    from matplotlib.axes import Axes
    from numpy.typing import NDArray


def label_edges(
    ax: Axes,
    x: NDArray[np.float64],
    heights: NDArray[np.float64],
    labels: Sequence[str],
) -> Any:
    """Write a label beside the right end of each edge, a column of *heights*."""
    try:
        from mplfigurekit._line_labels import LineLabels
    except ImportError as error:
        raise ImportError(
            "edge_labels needs mplfigurekit: pip install mplchartkit[labels]"
        ) from error
    if len(labels) != heights.shape[1]:
        raise ValueError(
            f"{heights.shape[1]} edges need as many labels, not {len(labels)}"
        )
    # the edges are not drawn, they only lend their ends to the labels
    edges = [Line2D(x, height, transform=ax.transData) for height in heights.T]
    look = {
        "color": mpl.rcParams["text.color"],
        "fontsize": mpl.rcParams["legend.fontsize"],
    }
    made = LineLabels(edges, labels, pad=None, leader=True, **look)
    ax.add_artist(made)
    return made
