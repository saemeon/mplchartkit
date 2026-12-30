"""Export of a figure to plotly."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    import plotly.graph_objects as go
    from matplotlib.figure import Figure


def to_plotly(
    fig: Figure,
    *,
    hover: Mapping[Any, Sequence[Any]] | None = None,
    keys: Mapping[Any, Sequence[Any]] | None = None,
) -> go.Figure:
    """Turn a figure into an interactive one of plotly.

    This is ``mpl_to_plotly`` of matplotlylib, the converter of the plotly team, with a few
    additions that charts of the kit need: small axes at places, bars that do not start at
    zero, lines in front of areas, texts and colorbars. Details can differ from the figure:
    polar and secondary axes, tables, images and ``hexbin`` are left out, bars lie behind
    everything else, and over a stacked area plotly shows its upper end, not its height. The
    legend has the labels of the artists, not names given to ``legend`` alone.

    Parameters
    ----------
    fig : `~matplotlib.figure.Figure`
        Figure to export.
    hover : mapping of artist to sequence of str, optional
        Texts to show under the mouse, in plotly's HTML: one for each point of a line or a
        scatter, each bar of a `~matplotlib.container.BarContainer`, each shape of a
        collection, or each cell of a mesh, in rows. If None, plotly's own texts.
    keys : mapping of artist to sequence, optional
        Values that a click gives back, as many as for *hover*, e.g. the names of the
        countries of a map. They are plotly's ``customdata``; for a shape, a list with the
        key. Dash leaves them out for a mesh, but gives *x*, *y* and the value of the cell.

    Returns
    -------
    plotly.graph_objects.Figure
    """
    try:
        from mplchartkit._bridge import export
    except ImportError as error:
        raise ImportError(
            "to_plotly needs matplotlylib: pip install mplchartkit[plotly]"
        ) from error
    return export(fig, hover or {}, keys or {})
