import mplchartkit as mck


def test_every_public_name_exists():
    for name in mck.__all__:
        assert getattr(mck, name).__doc__
