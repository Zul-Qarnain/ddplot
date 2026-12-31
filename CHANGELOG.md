# Changelog

All notable changes to DDPlot are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Optional `text="selectable"` for SVG rendering and export so readers can
  search and copy chart labels. The default still uses glyph outlines.

## [0.1.0] - 2026-12-29

First public release.

### Added
- Grammar-of-graphics plotting built from scratch: friendly `chart()` verb API
  and classic `ggplot() + geom_*()` API over one immutable `Plot`.
- Geoms: point, line, path, step, area, ribbon, bar/col, histogram, density,
  smooth, text, label, tile, rect, segment, rule, hline/vline, boxplot,
  violin, errorbar, pointrange, hex, pie, image, rug.
- Stats (count, bin, smooth, KDE density, boxplot, violin, hexbin), positions
  (stack, dodge, jitter, fill), facets (wrap/grid, free scales), coordinates
  (Cartesian, flip, fixed, polar) and themes (grey, minimal, bw, void).
- Scales: continuous, discrete, date/time, colour, size, alpha, and
  log10/log2/ln/sqrt/reverse transforms.
- Four backends from one scene graph: SVG, PNG (own rasteriser + encoder),
  vector PDF, and HTML with pan/zoom. Text is rendered as glyph outlines from
  the bundled DejaVu font, so output is identical on every machine.
- Input from dicts of columns, lists of records, numpy arrays and pandas
  DataFrames. Runtime dependencies: `numpy` and `fontTools` only.
- CI on Python 3.11–3.13, issue/PR templates, and this changelog.

### Fixed
- Test suite no longer fails when optional pandas is not installed.
- Clear errors for unknown x/y columns, mismatched column lengths, and
  `ribbon()`/`text()` called without their required columns.

### Known limitations
- Text is outlined, not selectable, in SVG/PDF output.
- No animation or 3-D plots; HTML backend is pan/zoom only (no hover tooltips).
- PyPI distribution name is `pyddplot` (`pip install pyddplot`, import name
  `ddplot`); the `ddplot` name on PyPI belongs to a different project.

[Unreleased]: https://github.com/Zul-Qarnain/ddplot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Zul-Qarnain/ddplot/releases/tag/v0.1.0
