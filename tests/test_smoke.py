import mplchartkit as mck
import mplchartkit.plotly as mcp


def test_every_public_name_exists():
    for module in (mck, mcp):
        for name in module.__all__:
            assert getattr(module, name).__doc__
