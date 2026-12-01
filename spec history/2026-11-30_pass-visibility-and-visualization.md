# Pass Selection, Nighttime Visibility, and Visualization Refinements

**Date:** November 30, 2026  
**Record status:** Reconstructed from the project discussion on this date; prompt summaries are paraphrased, not verbatim.

## Specification changes

### Pass reporting

The analysis should avoid printing every pass when a long date range produces many results. It should display a maximum of three passes per satellite. When more than three passes are available, passes with possible nighttime viewing should be prioritized. If there are fewer than three passes, all available passes should be displayed. When the selected passes are drawn from a larger set, they should be spread across the date range rather than simply showing the first few.

### Nighttime viewing estimate

A pass should be flagged as a possible nighttime viewing opportunity only when the following conditions overlap in the sampled data:

- The satellite is above the minimum elevation angle for the selected city.
- The Sun is below the configured solar-altitude threshold.
- The satellite is estimated to be illuminated rather than inside Earth's shadow.

The terminal output should explain why a pass was not classified as a possible nighttime viewing opportunity. The analysis should distinguish between the city not being dark enough, the satellite being in Earth's shadow, and the conditions not overlapping.

### Visualization

The 3D plot should be easier to read. It should show a small number of distinct satellite paths instead of many overlapping orbital revolutions, retain a start marker for each displayed satellite path, and keep a marker for the selected city. The Earth sphere should be drawn smaller for visual clarity while preserving the plotted satellite coordinates. The plot should retain interactive rotation and zoom controls.

## Prompt summaries (paraphrased, not verbatim)

- Asked to limit the pass report to three representative passes per satellite, prioritizing passes that have a nighttime viewing opportunity.
- Asked how the program decides whether a satellite can be visible at night and why a nighttime pass might still be reported as not visible.
- Asked to keep each satellite's starting location visible while simplifying the 3D plot to distinct, easy-to-follow orbital paths rather than a dense, force-field appearance.
- Asked where the Sun-altitude and Earth-shadow information comes from, clarifying that NASA provides satellite location data while the program calculates solar geometry and shadow status.

## Files affected

`analysis.py` for pass selection, nighttime checks, and reporting; `visualization.py` for trajectory display and start markers; `config.py` for the elevation and solar-altitude thresholds.

## Implementation notes and limitations

The satellite's GEO coordinates and timestamps come from NASA SSCWeb. The selected city coordinates come from the project's city table. Solar altitude is calculated from timestamps and city coordinates. Earth's shadow is estimated using satellite position, Sun direction, and Earth's radius. These are local calculations, not fields returned by the satellite-location API.

The visibility result is an estimate based on sampled data and a simplified cylindrical-shadow model. The plot is intended for visual explanation and is not a physically exact scale drawing.
