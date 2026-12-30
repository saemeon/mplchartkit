"""Write the first page of the docs from the README, and its pictures.

Run it after a change of the README: ``uv run python docs/make_index.py``.
"""

import io
import os
import re
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

DOCS = Path(__file__).parent
RAW = "https://raw.githubusercontent.com/saemeon/mplchartkit/main/docs/"
# the charts of the first picture
CHARTS = [
    "0_groups/plot_0_rainclouds",
    "1_today/plot_1_rows_with_markers",
    "2_time/plot_1_fan",
    "2_time/plot_2_shares_around_a_pivot",
    "2_time/plot_4_ridgeline",
    "3_parts/plot_4_waterfall",
    "3_parts/plot_6_contributions_over_time",
    "5_places/plot_0_violins_on_a_map",
]
MORE = """## Where next

- The [gallery](auto_examples/index.rst) shows which chart answers which question, as code to copy.
- [Charts for dashboards](dashboards.md) shows the main charts drawn with plotly.
- The [plotly gallery](plotly.md) shows each chart as an interactive one, exported with matplotlylib.
- The [API reference](api.md) lists every name.

```{toctree}
:hidden:

Gallery <auto_examples/index>
dashboards
plotly
api
```
"""


def make_index(readme: str) -> str:
    """Return the text of the first page."""
    body = readme[readme.index("# mplchartkit") : readme.index("## Works with")]
    start, end = body.index("**Full documentation"), body.index("## What you can draw")
    return (body[:start] + body[end:]).replace(RAW, "") + MORE


def draw_overview() -> None:
    """Draw some charts of the gallery in one picture."""
    pictures = []
    start, show = Path.cwd(), plt.show
    plt.show = lambda *args, **kwargs: None
    for name in CHARTS:
        folder, file = name.split("/")
        os.chdir(DOCS.parent / "examples" / folder)
        plt.close("all")
        runpy.run_path(f"{file}.py")
        picture = io.BytesIO()
        plt.savefig(picture, dpi=110)
        picture.seek(0)
        pictures.append(plt.imread(picture))
    os.chdir(start)
    plt.close("all")
    plt.show = show
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.4), layout="constrained")
    for ax, picture in zip(axes.flat, pictures, strict=True):
        ax.imshow(picture, interpolation="antialiased")
        ax.axis("off")
    fig.savefig(DOCS / "assets/overview.png", dpi=140)


if __name__ == "__main__":
    draw_overview()
    readme = (DOCS.parent / "README.md").read_text("utf-8")
    (DOCS / "index.md").write_text(make_index(readme), "utf-8")
    code = re.findall(r"```python\n(.*?)```", readme, re.DOTALL)[0]
    save = f"fig.savefig({str(DOCS / 'assets/showcase.png')!r}, dpi=200)"
    exec(code.replace("plt.show()", save))
