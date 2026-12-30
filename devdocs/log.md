# Log

Append-only. Format: `## [YYYY-MM-DD] decision|done|finding|revisit | title`.

## [2026-12-29] decision | A local trial of a plot kit
Scope (owner): several distributions or parts of them, side by side in rows or over time; perhaps aligned y axes. Written new; the charts over time follow earlier ones of the owner.

## [2026-12-29] finding | Same numbers as the owner's earlier charts
Fan, shares (stacked and around a pivot), heatmap in classes and ridgeline have the same geometry as those, up to rounding (1e-16).

## [2026-12-29] decision | A swarm works out its places when they are read
`Swarm.get_offsets` places the dots for the current size and limits. So they fit after a resize, and a program that reads the figure before it is drawn gets the final places.

## [2026-12-29] decision | The name mpldistkit, and what belongs in it
The kit shows distributions, or a value within one (owner). So the aligned y axes went out; they are in the first commit.

## [2026-12-29] decision | `set_rows` places the rows, the centre stays outside
The kit has the places and names of the rows, and the elements in them. Numbers beside a value and markers are one call of matplotlib each.

## [2026-12-29] decision | `Rows` with an optional center
Revises the entry before (owner): a center is generic, 0 for changes or 100 for an index. `Rows` has the limits, markers, numbers, drawing anew, the center and a scale per row. Arrows and other decoration belong in a subclass with its own `draw_frame`.

## [2026-12-29] decision | Groups only in ridgelines
Groups side by side in shares were overengineered (owner); in a ridgeline, hills can overlap. `ridge` got groups, hills that hang down, and 0.9 as height, so that hills stay within their row.

## [2026-12-29] decision | A heatmap can sit in a row
Asked for by the owner: rows that show a small heatmap over time. `heatmap` got *y* and *height* instead of a new function. It draws all rows as one mesh, so that they share a scale, and because converters of figures often take only one. One coloured cell per date for a single value is one call of `pcolormesh`, so it stays out.

## [2026-12-29] decision | `to_row` puts any chart into a row
Asked for by the owner: a chart over time for each category. One pure function serves `fan`, `boxes` and lines. `shares` stacks from zero, so it takes *y* itself, and `heatmap` takes all rows in one call. A grid of axes stays out: `plt.subplots(n, sharex=True)`.

## [2026-12-29] decision | Equal areas in `Rows`, and names of bands by what they hold
From a review of good practice: violins that each fill their row cannot be compared, so `Rows` gives them one scale. "Middle 90%" says more than "0.05 to 0.95". A legend of overlapping bands needs `FanParts.handles`, since one band alone is as pale as the outer one.

## [2026-12-29] decision | Like its siblings
README, docs, setup and words follow mplfigurekit and mpltablekit (owner). `docs/make_index.py` writes the first page of the docs from the README.

## [2026-12-29] finding | A review of 109 chart types: no function is missing
Read: the distribution pages of r-charts.com and python-charts.com, the index pages of other galleries, and published charts. 42 types are examples of what exists. Four small options came out of it: `violin(part=...)`, `dots(side=...)`, `ridge(quantiles=...)` and markers without a face. One bug: colours of `dots` did not follow a missing value.

## [2026-12-30] finding | Four reviews before 0.1.0
Four models reviewed the package on their own. Repaired, each with a test that fails on the code before: masked values drawn as data, a missing density that lost the scale, bins as a NumPy number or a rule, marks without a face or with only an edge, a number on top of another, numbers outside narrow axes, dates as day numbers, names at the edge of their bar, a bar across zero, and densities worked out again for each row (20 violins of 5,000 values took 12 s, now 0.1 s). `Rows` refuses a log or inverted x axis.

Left as they are: two markers with close values can overlap, a swarm of more than 10,000 dots is slow, and `violin` on a log axis draws the density of the values, not of their logs.

## [2026-12-30] finding | The narrow scope is right
All four reviewers advise against a wider kit. A waterfall and contributions show how parts add up to a total: a package of their own, once two such functions are needed elsewhere. Years on top of each other are a pivot and `plot`; the range of earlier years is a gallery page with `fan`.

## [2026-12-30] decision | Everyday examples only
The docs use weather, transport and the like, without terms of one field (owner). The gallery has six more examples: a fan over age, bars as wide as their group, many lines as a heatmap, predictions and what happened, the months of a year, and the hours of a week.

## [2026-12-30] finding | A legend makes its entry with the class of the artist
A swarm with a *label* broke `ax.legend()`: matplotlib calls the class of the artist with the arguments of a `PathCollection`. `Swarm` now takes those, and `Swarm.from_values` makes one from values.

## [2026-12-30] decision | The gallery is sorted by the question a chart answers
Owner: sort it by question, with an overview, and add examples. One chart per example, so that the first page of the gallery shows all of them with a picture: groups, a value of today, over time, parts, chances, with a table. Seven examples are new: violins with a box, how exact a mean is, then and now, answers from no to yes, few times as bars, the chance beyond a limit, and errors by days ahead.

## [2026-12-30] decision | From mpldistkit to mplchartkit, with parts and places
Owner: "i think i like the direction. widen and rename". The name of a package cannot change later on PyPI, and waterfall, contributions and charts on maps are no distributions. The package is now `mplchartkit`, imported as `mck`. The scope is in CLAUDE.md. New: `contributions`, `waterfall`, `axes_at`. This replaces the finding "The narrow scope is right".

## [2026-12-30] decision | A total of a waterfall must agree with its changes
A number at a total that the changes do not reach is refused, with the difference named. A chart that hides a rest would be wrong without anyone seeing it. NaN stands for the sum so far.

## [2026-12-30] finding | A review of the three new functions
Repaired, each with a test that fails on the code before: axes out of view that blew up a tight picture, centred bars that overlap at uneven places, numbers of a waterfall outside the axes, totals refused or shown as a rest of rounding, names that are there twice, *facecolor* without effect, short names such as *lw*, and missing values of pandas. Left as it is: `Rows` and `set_rows` set the limits of shared small axes, so the last call counts (documented).

## [2026-12-30] decision | A map of Europe in the examples
`examples/5_places/europe.json` holds the borders and a place inside each country, in km (EPSG:3035, rounded). Source: Natural Earth 1:110m, public domain, from the test data of pyogrio. Cut at 6000 km east. The examples read it without geopandas, so the kit gets no new dependency. It is only in the examples, not in the package. All numbers on the maps are made up, and the text says so.

## [2026-12-30] decision | From mplchartkit to mplychartkit
Owner: "rename and move", for a kit with plotly versions of the charts.

## [2026-12-30] finding | Export with matplotlylib, no mirror in plotly
Owner: "or export them ideally". The plotly team moved the converter out of plotly.py into `matplotlylib` (0.2.0 on PyPI, MIT, first commit 2026-12-01, active). Tested with its ancestor in plotly 7.3.0 on all 45 examples: 42 convert, 3 stop at the colorbar ("Unknown axis scale: function"). Eight were compared by eye. Good: rows, violins, boxes, swarms, ridgelines, tails, the map itself. Wrong: stacked bars lose their foot and their dates, areas cover lines, legends are lost or have other names, axes in axes and texts at the ends of lines are missing. Open pull requests there: order (#28), axes in axes (#26), texts of the figure (#17). None seen for stacked bars. Not tested: matplotlylib itself.

## [2026-12-30] revisit | Back to mplchartkit
Owner: "so lets pivot back". The kit draws with matplotlib only; the plotly versions come from matplotlylib. The name `mplychartkit` was never published.

## [2026-12-30] decision | A plotly gallery shows the export of every chart
Owner: "i would still like to have a plotly gallery that shows the export of all our charts", "since this bridge is important". The page is built with the docs (`docs/make_plotly.py`), the faults are in `docs/plotly_notes.json`. With matplotlylib 0.2.0, 10 of 45 charts come through without a visible fault. The causes are in `devdocs/matplotlylib.md`.

## [2026-12-30] decision | to_plotly: matplotlylib as far as possible, extended where needed
Owner: "maybe we should actually have plotly support and just state that we kind of try to leverage the bridge as good as possible but extend where needed", and "keep it simple and stupid. i.e. we dont want too complex bridges for some small errors". A first draft drew everything itself (over 800 lines) and was dropped. `_bridge.py` now subclasses the exporter and the renderer of matplotlylib 0.2 for: axes in axes, bars, order, names in the legend, texts, words at ticks, patches and colorbars. 47 of 56 charts of the gallery come through without a visible fault, before 10 of 45. Texts are placed where matplotlib draws them, tied to the values inside the axes; one rule covers titles, numbers and labels at the ends of lines.

## [2026-12-30] finding | A zorder of a trace takes the frame of the axes away
Plotly draws all bars behind all lines and areas. The *zorder* of traces would change that, but with any value other than 0 plotly drops the lines around the axes (7.3.0). So bars stay behind.

## [2026-12-30] decision | More plot types in the gallery
Owner: "we kind of want all the plot types of binstats in the gallery". Eleven examples are new: cumulative curves, uneven bins, change in each bin, level and change, change along the distribution, Lorenz curves, flows from parts to parts, and on places colours, circles, flows and a matrix. They need no new function of the kit.

## [2026-12-30] done | Repairs of to_plotly after a review
A review ran about 75 small figures. Repaired, each with a test: horizontal colorbars, colorbars of contour lines and without ticks, any function as tick formatter, units of `EngFormatter`, own ticks on a log axis, dates on y, names on minor ticks, the colour of grid lines, subfigures, hidden and unfilled bars, texts with an arrow, colours of dots, hidden legends. Left out on purpose and named in the docstring: secondary axes, images, `hexbin`, names given to `legend` alone. Texts around the chart need no perfect place (owner: "its totally ok if the title and subtitle dont export").

## [2026-12-30] decision | The gallery is also a lab
Owner: "this here is also a bit a lab to test and explore new plot types, new ways to viz informaiton", and all plot types on maps should be there. A new way to show something may be an example first; it becomes a function only when it earns it. New: bars by group, a panel for each, and on maps shares, classes, the difference from one place, and who gains from the flows.

## [2026-12-30] decision | Hover texts and click keys in to_plotly, no second set of charts
Owner: "can we also support the plotly one ? or can we support clicking and hovering ?", then "Yes, add them". *hover* and *keys* map an artist to one value per point, bar, shape or cell. A plotly version of each chart would be written and kept up twice. Tried in a Dash app: a click on a country gives `["France"]`, on a bar its key, on a cell of a heatmap *x*, *y* and the value (Dash drops the key of a cell). A straight mesh coloured by its values is now one heatmap instead of a shape per cell; others (own cell colours, black lines, `gouraud`) stay shapes.

## [2026-12-30] decision | The first version is 0.0.1
Owner: "lets start with v0.0.1". The repository on GitHub starts with one commit, from the branch `release`; push only that branch, as `release:main`. The older commits stay local.

## [2026-12-30] done | 0.0.1 is on PyPI
Published by the owner with a release on GitHub. A fresh install works on Python 3.11 and 3.13.

## [2026-12-30] decision | The README is for users
Owner: "make the readme more userfacing. what does it offer. keep the language simple". It opens with a picture of eight gallery charts and a table of questions. The center of `Rows` and subclasses for a house style are in the API reference only. `docs/make_index.py` also draws the first picture, `overview.png`.

## [2026-12-30] decision | The main charts also in plotly
Owner: "i was just wondering if the roundtrip through matplotlib is worth it or if we would better just offer all the functions also for plotly", "i dont care if the kit is complex. but i want to provide a tool and functions that make life easier for users", then "ok do it". This reverses "no second set of charts" of the same day. A project with a dashboard had to repair the export for its hover, legend, ticks and dates; drawing 60 months of contributions took 90 ms through matplotlib and 1 ms in plotly. `mplchartkit.plotly` has seven functions. The matplotlib versions and the plotly ones share their calculations, so that a number is computed once. `to_plotly` stays, for finished figures.

## [2026-12-30] decision | The kit draws finished numbers, also in plotly
Owner: "accepting tables would require a data model. i.e. how contributions are calculated. i think that more belongs to binstats". So no tables with column names, and no drilldown: a click gives back a key, and the app decides what to show.

## [2026-12-30] finding | What plotly needs around these charts
An area over a missing value closes the gap, so each stretch is a trace of its own. A box calls the ends of its whiskers minimum and maximum, so an invisible bar has the text under the mouse. In a shared label (`x unified`) a text of its own would repeat the date in each line, so *hovermode* must be set before the chart is drawn. Dash drops `customdata` of the cells of a heatmap; *x* and *y* arrive.

## [2026-12-30] done | Repairs after a review by four models
Owner: "start review agents for all models to review the package: cleanliness, quality, modularity, docstrings, separation of concerns, value added, overlap with other tools", then "Yes, fix them". Each fault was reproduced first and has a test in `tests/test_inputs.py`; 25 of the 28 fail on the code before. All 62 charts of the gallery are the same pixel for pixel. The shared calculations are now in `_calc.py`.

## [2026-12-30] decision | A missing share empties its whole time
The two versions differed: matplotlib dropped all bins from the missing one on, plotly only that one, so that its stack looked complete. A stack without one part misleads, so neither draws it. An empty bin is 0, not a missing value.

## [2026-12-30] decision | Kept after the review
Reviewers would drop `band` and `to_row` (thin), and move `to_plotly` to a package of its own. All stay: the examples use the first two, and no other package needs the third yet. Bars at dates start at the date in matplotlib, so that a monthly bar covers its month; in plotly they are centred, as usual there.
