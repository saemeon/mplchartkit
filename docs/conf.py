"""Sphinx configuration for the mplchartkit documentation."""

import logging
import sys
from importlib.metadata import version as _version
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

project = "mplchartkit"
author = "Simon Niederberger"
copyright = "2026, Simon Niederberger"
release = _version("mplchartkit")
version = ".".join(release.split(".")[:2])

extensions = [
    "myst_parser",
    "numpydoc",
    "sphinx.ext.autodoc",
    "sphinx_gallery.gen_gallery",
    "sphinx_llm.txt",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

# API pages: numpydoc renders the docstrings; members are listed by hand in api.md
autodoc_typehints = "none"
numpydoc_show_class_members = False
numpydoc_xref_param_type = False

sphinx_gallery_conf = {
    "examples_dirs": "../examples",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/plot_",
    "within_subsection_order": "FileNameSortKey",
    "download_all_examples": False,
    "copyfile_regex": r".*\.json",  # data that examples read
    # a call's return value as the last line of a cell is not printed
    "capture_repr": (),
}

html_theme = "pydata_sphinx_theme"
html_title = "mplchartkit"
html_theme_options = {
    "github_url": "https://github.com/saemeon/mplchartkit",
    "navbar_align": "left",
    "show_toc_level": 2,
}

# llms.txt (llmstxt.org): an index and a Markdown copy of each page for agents;
# llms-full.txt holds all pages in one file
llms_txt_full_build = True
llms_txt_exclude = ["sg_execution_times", "**/sg_execution_times", "genindex", "search"]
llms_txt_description = (
    "Charts for comparing with matplotlib: in rows, over time, by parts or at places"
)
llms_txt_details = (
    "Import it as `import mplchartkit as mck`. Every function takes the axes first. "
    "`band`, `box`, `violin`, `heat_strip`, `dots` and `raincloud` draw one thing at a "
    "height `y`. `boxes`, `fan`, `shares`, `heatmap` and `ridge` take finished numbers "
    "as an array with one row per time. `fig.colorbar(mck.fan(...).scale, ax=ax)` adds "
    "a colorbar; for `heatmap`, pass its result. `contributions` and `waterfall` show "
    "the parts of a total, and `axes_at` puts a small axes at each place of a map."
)


class _MarkdownNodeFilter(logging.Filter):
    """Drop "unknown node type" warnings of the Markdown copy for llms.txt.

    sphinx-llm builds the Markdown pages with sphinx-markdown-builder, which skips
    nodes it cannot write (gallery images, abbreviations, numpydoc classifiers)
    with a warning. The HTML build is unaffected, so the strict build drops only
    these.
    """

    def filter(self, record):
        return "unknown node type" not in record.getMessage()


def setup(app):
    from make_plotly import write_gallery

    app.connect("build-finished", write_gallery)
    logging.getLogger("sphinx.sphinx.util.docutils").addFilter(_MarkdownNodeFilter())
