"""Write the first page of the docs from the README, and its picture.

Run it after a change of the README: ``uv run python docs/make_index.py``.
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

DOCS = Path(__file__).parent
RAW = "https://raw.githubusercontent.com/saemeon/mplchartkit/main/docs/"
MORE = """## Where next

- The [gallery](auto_examples/index.rst) shows which chart answers which question, as code to copy.
- The [plotly gallery](plotly.md) shows each chart as an interactive one, exported with matplotlylib.
- The [API reference](api.md) lists every name.

```{toctree}
:hidden:

Gallery <auto_examples/index>
plotly
api
```
"""


def make_index(readme: str) -> str:
    """Return the text of the first page."""
    body = readme[readme.index("# mplchartkit") : readme.index("## Works with")]
    start, end = body.index("**Full documentation"), body.index("## Installation")
    return (body[:start] + body[end:]).replace(RAW, "") + MORE


if __name__ == "__main__":
    readme = (DOCS.parent / "README.md").read_text("utf-8")
    (DOCS / "index.md").write_text(make_index(readme), "utf-8")
    code = re.findall(r"```python\n(.*?)```", readme, re.DOTALL)[0]
    save = f"fig.savefig({str(DOCS / 'assets/showcase.png')!r}, dpi=200)"
    exec(code.replace("plt.show()", save))
