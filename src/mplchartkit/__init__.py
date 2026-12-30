"""Charts for comparing with matplotlib: in rows, over time, by parts or at places."""

from mplchartkit._marks import (
    BoxParts,
    RaincloudParts,
    ViolinParts,
    band,
    box,
    dots,
    heat_strip,
    raincloud,
    violin,
)
from mplchartkit._over_time import (
    BoxesParts,
    FanParts,
    RidgeParts,
    SharesParts,
    boxes,
    fan,
    heatmap,
    ridge,
    shares,
)
from mplchartkit._parts import (
    ContributionsParts,
    WaterfallParts,
    contributions,
    waterfall,
)
from mplchartkit._places import axes_at
from mplchartkit._rows import Row, Rows, set_rows, to_row
from mplchartkit._swarm import Swarm
from mplchartkit._to_plotly import to_plotly

try:
    from mplchartkit._version import __version__
except ImportError:  # a source tree without a build
    __version__ = "0+unknown"

__all__ = [
    "BoxParts",
    "BoxesParts",
    "ContributionsParts",
    "FanParts",
    "RaincloudParts",
    "RidgeParts",
    "Row",
    "Rows",
    "SharesParts",
    "Swarm",
    "ViolinParts",
    "WaterfallParts",
    "axes_at",
    "band",
    "box",
    "boxes",
    "contributions",
    "dots",
    "fan",
    "heat_strip",
    "heatmap",
    "raincloud",
    "ridge",
    "set_rows",
    "shares",
    "to_plotly",
    "to_row",
    "violin",
    "waterfall",
]
