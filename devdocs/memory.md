# Memory

Gotchas, quirks and "deliberate, not a bug". Curated: rewrite entries as things change.

- Opacities of a heat strip are rounded to three decimals, so that a program that writes the colours of a figure to a file gets short numbers.
- Bars below the pivot in `shares` have a negative height, from the edge near zero outwards.
- Reading the limits of an axes can make matplotlib ask a collection for its offsets again; `Swarm` guards against that loop.
