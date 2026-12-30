"""Make the live charts of the pages "Plotly gallery" and "Charts for dashboards".

The build of the docs runs it. `plotly_notes.json` says what is wrong in an export; look at
the page after an update of matplotlylib and correct it.
"""

import json
import os
import re
import runpy
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import plotly

import mplchartkit as mck

DOCS = Path(__file__).parent
EXAMPLES = DOCS.parent / "examples"


def make_gallery():
    """Return the sections of the page, each with its charts."""
    notes = json.loads((DOCS / "plotly_notes.json").read_text("utf-8"))
    sections = []
    start = Path.cwd()
    show, plt.show = plt.show, lambda *args, **kwargs: None
    try:
        for folder in sorted(EXAMPLES.glob("[0-9]_*")):
            charts = []
            for file in sorted(folder.glob("plot_*.py")):
                name = f"{folder.name}/{file.stem}"
                plt.close("all")
                os.chdir(folder)
                with warnings.catch_warnings(), plt.rc_context():
                    warnings.simplefilter("ignore")
                    runpy.run_path(file.name)
                    fig = plt.gcf()
                    exported = mck.to_plotly(fig)
                charts.append(
                    {
                        "name": name,
                        "title": file.read_text("utf-8").split("\n")[1],
                        "note": notes.pop(name, ""),
                        "figure": json.loads(exported.to_json()),
                    }
                )
            title = (folder / "GALLERY_HEADER.rst").read_text("utf-8").split("\n")[0]
            sections.append({"title": title, "charts": charts})
    finally:
        os.chdir(start)
        plt.close("all")
        plt.show = show
    if notes:
        raise ValueError(f"plotly_notes.json has notes for no chart: {list(notes)}")
    return sections


def make_dashboard_charts():
    """Run the code on the page and return the charts it draws."""
    page = (DOCS / "dashboards.md").read_text("utf-8")
    names, charts = {}, []
    for code in re.findall(r"```python\n(.*?)```", page, re.DOTALL):
        exec(code, names)
        if "fig = " in code:
            charts.append(json.loads(names["fig"].to_json()))
    return charts


def write_gallery(app, exception):
    """Write the charts and plotly's own script beside the HTML pages."""
    if exception or app.builder.name != "html":
        return
    static = Path(app.outdir) / "_static"
    sections = json.dumps(make_gallery(), separators=(",", ":"))
    (static / "plotly_charts.js").write_text(f"const SECTIONS={sections};", "utf-8")
    charts = json.dumps(make_dashboard_charts(), separators=(",", ":"))
    (static / "dashboard_charts.js").write_text(f"const CHARTS={charts};", "utf-8")
    (static / "plotly.min.js").write_text(plotly.offline.get_plotlyjs(), "utf-8")
