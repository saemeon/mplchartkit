# API reference

Every name is importable from `mplchartkit`.

```{eval-rst}
.. currentmodule:: mplchartkit
```

## Rows

```{eval-rst}
.. autofunction:: set_rows
.. autofunction:: to_row
.. autoclass:: Rows
   :members:
.. autoclass:: Row
   :members: has_own_scale
```

## Elements of a row

```{eval-rst}
.. autofunction:: band
.. autofunction:: box
.. autofunction:: violin
.. autofunction:: heat_strip
.. autofunction:: dots
.. autofunction:: raincloud
```

## Distributions over time

```{eval-rst}
.. autofunction:: boxes
.. autofunction:: fan
.. autofunction:: shares
.. autofunction:: heatmap
.. autofunction:: ridge
```

## Parts of a total

```{eval-rst}
.. autofunction:: contributions
.. autofunction:: waterfall
```

## Places

```{eval-rst}
.. autofunction:: axes_at
```

## Drawn with plotly

These are in `mplchartkit.plotly`; see [Charts for dashboards](dashboards.md).

```{eval-rst}
.. currentmodule:: mplchartkit.plotly
.. autofunction:: fan
.. autofunction:: shares
.. autofunction:: heatmap
.. autofunction:: ridge
.. autofunction:: boxes
.. autofunction:: contributions
.. autofunction:: waterfall
.. currentmodule:: mplchartkit
```

## Export

```{eval-rst}
.. autofunction:: to_plotly
```

## What the functions return

```{eval-rst}
.. autoclass:: BoxParts
.. autoclass:: ViolinParts
.. autoclass:: RaincloudParts
.. autoclass:: BoxesParts
.. autoclass:: FanParts
.. autoclass:: SharesParts
.. autoclass:: RidgeParts
.. autoclass:: ContributionsParts
.. autoclass:: WaterfallParts
.. autoclass:: Swarm
   :members: get_offsets
```
