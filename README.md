<div align="center">

# DDPlot

**A grammar-of-graphics plotting library for Python — built from scratch.**

No matplotlib. No browser. No JavaScript. Just `numpy` and `fontTools`.

[![CI](https://github.com/Zul-Qarnain/ddplot/actions/workflows/ci.yml/badge.svg)](https://github.com/Zul-Qarnain/ddplot/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/runtime-numpy%20%2B%20fontTools-brightgreen.svg)](#installation)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Backends](https://img.shields.io/badge/backends-SVG%20%C2%B7%20PNG%20%C2%B7%20PDF%20%C2%B7%20HTML-orange.svg)](#backends)

<img src="docs/hero.png" alt="DDPlot gallery: scatter, box, 100% stacked bars and a date axis" width="100%">

</div>

DDPlot takes the good idea from ggplot2 — describe *what* the chart means, not
*how* to draw it — and pairs it with a two-word-per-layer API that is easy to
remember:

```python
import ddplot as dp

tips = {
    "total_bill": [16.99, 10.34, 21.01, 23.68, 24.59, 25.29],
    "tip": [1.01, 1.66, 3.50, 3.31, 3.61, 4.71],
    "day": ["Sun", "Sun", "Sun", "Sun", "Sun", "Sat"],
}

dp.chart(tips, x="total_bill", y="tip", color="day").points()
```

That is a complete chart. No figure, no axes object, no `plt.show()`.

```python
dp.chart(tips, x="total_bill", y="tip", color="day") \
    .points() \
    .smooth() \
    .title("Restaurant tips") \
    .xlabel("Total bill ($)") \
    .ylabel("Tip ($)") \
    .save("tips.png")
```

---

## Why DDPlot?

| | ggplot2 | matplotlib / seaborn | **DDPlot** |
|---|:---:|:---:|:---:|
| Grammar of graphics | ✅ | ❌ | **✅** |
| API that is quick to learn | ◐ | ❌ | **✅ verbs** |
| Own renderer | grid | Agg | **pure-Python rasteriser** |
| Vector SVG & PDF | ✅ | ✅ | **✅** |
| Text without font installs | ❌ | ❌ | **✅ glyph outlines** |
| Python-native | ❌ | ✅ | **✅** |
| Runtime dependencies | R + grid | numpy + many | **numpy + fontTools** |
| Batched, vectorised drawing | ❌ | partial | **✅** |

- **Tiny dependency surface.** `numpy` does the array math; `fontTools` reads
  the bundled DejaVu font. There is no plotting dependency at all.
- **Vectorised end to end.** A million points are a handful of array
  operations, not a million Python calls.
- **Deterministic output.** By default text is converted to glyph outlines, so an SVG or
  PNG looks identical on every machine — no "missing font" surprises.
- **Two APIs, one engine.** Friendly `chart(...)` verbs and the classic
  grammar (`ggplot() + geom_*()`) build the same immutable `Plot`.

---

## Installation

DDPlot requires **Python 3.11+**. Install it from PyPI as `pyddplot`
(the `ddplot` name on PyPI belongs to a different project); the import name
is `ddplot`:

```bash
pip install pyddplot
```

Or from a local clone, for development:

```bash
git clone https://github.com/Zul-Qarnain/ddplot.git
cd ddplot
pip install -e .
```

Optional extras:

```bash
pip install "pyddplot[pandas]"   # DataFrame input
pip install -e ".[pandas,test]"   # from a clone: DataFrame input + test suite
```

The only runtime packages are `numpy` and `fontTools`. A DejaVu Sans font is
bundled, so there is nothing to configure.

---

## Quick start

```python
import numpy as np
import ddplot as dp

rng = np.random.default_rng(7)
df = {
    "x": np.linspace(0, 10, 300),
    "y": np.sin(np.linspace(0, 10, 300)) + rng.normal(0, 0.25, 300),
    "group": rng.choice(["alpha", "beta", "gamma"], 300),
    "value": rng.normal(5, 2, 300),
}

# Scatter + trend line, coloured by group
dp.chart(df, x="x", y="y", color="group") \
    .points() \
    .smooth() \
    .title("Signal by group") \
    .save("scatter.png", dpi=144)
```

### Immutable charts

Every verb returns a **new** chart, so a base chart can be branched safely:

```python
base = dp.chart(df, x="x", y="y")
a = base.points()                    # scatter
b = base.line().points()             # line + points
c = base.line(color="tomato")        # different layer, different style
```

### The one rule for aesthetics

A string that names a column becomes a **mapping**. Any other string, number or
array is a **fixed value**.

```python
dp.chart(df, x="x", y="y", color="group").points()   # map colour to a column
dp.chart(df, x="x", y="y", color="tomato").points()  # constant colour
```

---

## The friendly API

Using the `df` from the quick start (plus `lo`/`hi` interval columns):

```python
df["lo"] = df["y"] - 0.5
df["hi"] = df["y"] + 0.5
df["name"] = ["p%d" % i for i in range(len(df["x"]))]

c = dp.chart(df, x="x", y="y")

c.points()                    # scatter plot
c.line()                      # line / path / step
c.smooth()                    # linear fit with confidence ribbon
c.bars()                      # bar chart (counts by default)
c.hist(bins=30)               # histogram
c.box()                       # box plot
c.violin()                    # violin plot
c.density()                   # KDE curve
c.area()                      # area chart
c.ribbon(ymin="lo", ymax="hi")  # interval band
c.errorbar(ymin="lo", ymax="hi")
c.text(label="name")          # labels
c.tile()                      # heat map
c.hex()                       # hexagonal binning
c.rug(sides="tblr")           # marginal tick marks
c.image(image=np.zeros((4, 4, 3), dtype=np.uint8))  # image in data coords
```

Compose them in any order:

```python
df["category"] = df["group"]
dp.chart(df, x="category", y="value") \
    .box() \
    .points(jitter=0.15, alpha=0.5) \
    .flip() \
    .title("Distribution by category")
```

### Labels, size and limits

```python
c.title("My chart").subtitle("A subtitle").caption("Source: me")
c.xlabel("Time").ylabel("Value")
c.labs(title="All at once", x="t", y="y")
c.size(8, 5)                  # inches
c.xlim(0, 100).ylim(-1, 1)
```

### Facets, coordinates and themes

```python
c.facet_wrap("group")                    # small multiples
df["sex"] = ["f", "m"] * 150
c.facet_grid(rows="sex", cols="group")   # 2-D grid
c.flip()                                 # horizontal bars / boxes
c.fixed(ratio=1.0)                       # equal aspect
c.polar(theta="x")                       # polar coordinates

c.theme_grey()                           # ggplot2-style default
c.theme_minimal()
c.theme_bw()
c.theme_void()
c.theme(grid_x=False, panel_background="white")
```

Free scales are supported for facets:

```python
c.facet_wrap("group", free="y")
c.facet_grid(rows="sex", cols="group", free="xy")
```

### Saving and inspecting

```python
svg  = c.to_svg()          # SVG string
png  = c.to_png(dpi=144)   # PNG bytes
pdf  = c.to_pdf()          # vector PDF bytes
html = c.to_html()         # interactive pan/zoom page
c.save("chart.pdf")        # format inferred from the extension
c.show()                   # save + display in Jupyter
c.explain()                # human-readable description of the chart
```

---

## The grammar API

If you already know ggplot2, this will feel familiar:

```python
p = (
    dp.ggplot(tips, dp.aes(x="total_bill", y="tip", colour="day"))
    + dp.geom_point(alpha=0.7)
    + dp.geom_smooth(method="lm")
    + dp.facet_wrap("day")
    + dp.theme_minimal()
)
dp.save(p, "tips.svg")
```

`dp.aes` accepts positional or keyword form, and `color` is an alias for
`colour`. Statistical mappings use `after_stat()` and `after_scale()`:

```python
dp.ggplot(df, dp.aes("x")) + dp.geom_histogram(dp.aes(y=dp.after_stat("count")))
```

Every geom is also a top-level function, so the two styles can be mixed:

```python
dp.chart(df, x="x", y="y").points() + dp.geom_hline(yintercept=0)
```

---

## Gallery

All images below are generated by [`examples/gallery.py`](examples/gallery.py)
with `python examples/gallery.py`.

| Scatter + legend | Lines + smooth |
|:---:|:---:|
| <img src="examples/output/scatter.png" width="440"> | <img src="examples/output/line_smooth.png" width="440"> |
| **Box plots** | **Violin plots** |
| <img src="examples/output/box.png" width="440"> | <img src="examples/output/violin.png" width="440"> |
| **Facets** | **100% stacked bars** |
| <img src="examples/output/facet_wrap.png" width="440"> | <img src="examples/output/percent_bars.png" width="440"> |
| **Rug marks** | **Automatic date axis** |
| <img src="examples/output/rug.png" width="440"> | <img src="examples/output/date_axis.png" width="440"> |

More examples: [flipped coordinates](examples/output/flipped.png),
[hex binning](examples/output/hex.png), [minimal theme](examples/output/minimal.png),
[void theme](examples/output/void.png),
[grammar API (SVG)](examples/output/grammar_api.svg).

---

### Cookbook

Run a recipe from the repository root with NumPy and ddplot installed.
For example, run `python examples/daily_visits.py`. Each script uses a fixed
random seed and writes both PNG and SVG files to `examples/output/`.

- [Plot daily visits](examples/daily_visits.py) with NumPy dates so the axis shows calendar dates.
- [Compare distributions](examples/compare_distributions.py) with side-by-side box plots of two packing lines.
- [Export a scatter plot for print](examples/print_scatter.py) as a 300 DPI PNG and a scalable SVG.

## Backends

One scene graph, four renderers. The grammar, statistics, layout and theming
are shared; only the final drawing step changes.

| Backend | Output | Text | Transparency | Notes |
|---|---|---|---|---|
| **SVG** | `str` / `.svg` | glyph outlines or selectable text | ✅ | resolution-independent, clip paths |
| **PNG** | `bytes` / `.png` | glyph outlines | ✅ | own coverage rasteriser + zlib encoder |
| **PDF** | `bytes` / `.pdf` | glyph outlines | ✅ | true vector paths, Bézier circles, images as XObjects |
| **HTML** | `str` / `.html` | glyph outlines | ✅ | SVG embedded with pan / wheel-zoom controls |

```python
c.save("figure.svg")
c.save("figure.png", dpi=300)
c.save("figure.pdf")
c.save("figure.html")
```

PDF output is **real vector graphics** — no rasterised page images. Lines,
rectangles, circles and text outlines are written as PDF path operators, alpha
uses `/ExtGState`, and clipped elements are wrapped in `q … re W n … Q`.

SVG uses the bundled font's outlines by default. To let readers select, copy
and search titles, axis labels, tick labels and legends, export native SVG text.

```python
svg = c.to_svg(text="selectable")
c.save("selectable.svg", text="selectable")
```

The grammar API accepts the same option via `dp.render(plot, text="selectable")`.
Selectable SVG uses the viewer's fonts, preferring DejaVu Sans, so letter shapes
and widths can vary across machines. PDF continues to use glyph outlines.

---

## What is implemented

| Area | Support |
|---|---|
| **Geoms** | point, line, path, step, area, ribbon, bar, col, histogram, density, smooth, text, label, tile, rect, segment, rule, hline, vline, boxplot, violin, errorbar, pointrange, hex, pie, image, rug |
| **Stats** | identity, count, bin, smooth (polynomial + SE), density (Gaussian KDE), boxplot, violin (KDE profile), hexbin |
| **Positions** | identity, stack, dodge, jitter, fill (100% stacks) |
| **Scales** | continuous, discrete, date/time, colour (continuous + discrete), size, alpha; log10, log2, ln, sqrt, reverse |
| **Colour maps** | viridis, plasma, magma, inferno, cividis, Blues, Reds, Greens, Greys, rainbow |
| **Facets** | none, wrap, grid; fixed, free, free-x, free-y |
| **Coordinates** | Cartesian, flip, fixed aspect, polar |
| **Themes** | grey, minimal, bw, void, plus per-element overrides |
| **Legends** | right, left, bottom; discrete and continuous colour bars |
| **Input** | dict of arrays, lists, numpy arrays, pandas DataFrames |

---

## Performance

DDPlot batches drawing primitives and downsamples dense layers automatically.
Timings below are best-of-three on a 2-vCPU Linux machine, Python 3.13,
6.4 × 4 in figure at 96 dpi, single-colour points:

| Rows | Build | Scene | Draw | **Total** |
|---:|---:|---:|---:|---:|
| 1 000 | 0.5 ms | 0.4 ms | 47 ms | **48 ms** |
| 10 000 | 0.9 ms | 0.7 ms | 77 ms | **78 ms** |
| 100 000 | 3.8 ms | 3.6 ms | 389 ms | **0.40 s** |
| 1 000 000 | 69 ms | 12 ms | 683 ms | **0.79 s** |

With per-row colour mappings and a legend, a full PNG save is ~0.47 s for
100k rows and ~1.4 s for 1M rows. `dp.benchplot(chart)` reports each phase
separately.

---

## How it works

```
 user spec            build               scene              backend
 ─────────            ─────               ─────              ───────
 Plot          →   BuiltPlot      →     Scene       →    SVG string
 (immutable)      (19-stage            (batched           RGBA array → PNG
                   pipeline)            primitives)        PDF operators
                                                           HTML page
```

1. **`Plot`** is an immutable description: data, mappings, layers, scales,
   facets, coordinates, theme and labels.
2. **`build()`** follows the ggplot2 pipeline order: scale transform →
   position → stat → `after_stat` → geom setup → position adjustment → final
   scale training → mapping → `after_scale`. Training happens *after*
   statistics, so a histogram's y-axis is trained on counts rather than raw
   values.
3. **`emit_scene()`** turns the built plot into a flat list of batched
   primitives (`Rects`, `Markers`, `Polylines`, `Polygons`, `Texts`, `Image`)
   in inches. There is no per-row scene node.
4. **Backends** consume only the scene. Adding another output format means
   implementing one `render(scene)` method — the grammar, statistics, layout
   and theming stay untouched.

### The rasteriser

- Horizontal coverage is analytic; vertical edges are supersampled 4×.
- Axis-aligned rectangles (panels, bars, tiles, heat maps) use an exact
  separable coverage formula: fast and seam-free.
- Markers are stamped in chunks with `np.bincount`; a million points take a
  handful of vectorised passes.
- Strokes expand to quads with round joins and fill under a nonzero winding
  rule.
- Text is flattened from TrueType outlines by `fontTools` and filled by the
  same path rasteriser.
- PNG is encoded with `zlib` and `struct` from the standard library.

Read more in [`ARCHITECTURE.md`](ARCHITECTURE.md) and
[`BACKEND_BLUEPRINT.md`](BACKEND_BLUEPRINT.md).

---

## API reference

### Chart verbs

| Verb | Purpose |
|---|---|
| `.points()` | scatter / strip plot |
| `.line()` / `.path()` / `.step()` | connected series |
| `.bars()` / `.hist()` / `.pie()` | categorical and binned counts |
| `.area()` / `.ribbon()` | filled series and intervals |
| `.density()` / `.smooth()` | KDE curves and fitted trends |
| `.box()` / `.violin()` | distributions |
| `.errorbar()` / `.pointrange()` | uncertainty |
| `.text()` / `.tile()` / `.rect()` / `.segment()` | annotations and layers |
| `.hex()` / `.image()` / `.rug()` | binned density, images, marginal marks |
| `.hline()` / `.vline()` | reference lines |
| `.facet_wrap()` / `.facet_grid()` / `.flip()` / `.fixed()` / `.polar()` | layout |
| `.xlim()` / `.ylim()` / `.size()` | ranges and figure size |
| `.theme_grey()` / `.theme_minimal()` / `.theme_bw()` / `.theme_void()` | styling |
| `.title()` / `.subtitle()` / `.caption()` / `.xlabel()` / `.ylabel()` / `.labs()` | labels |
| `.to_svg()` / `.to_png()` / `.to_pdf()` / `.to_html()` / `.save()` | output |

### Top-level helpers

```python
# dp.chart(data, x=..., y=...)     kid-friendly entry point
# dp.ggplot(data, dp.aes(...))     classic grammar entry point
# dp.scatter / dp.line / dp.bar / dp.hist / dp.box / dp.density / dp.area / dp.pie
# dp.save(plot, path)              alias: dp.ggsave
dp.render(c.points(), backend="png", dpi=144)   # raster array
dp.benchplot(c.points())                        # phase-by-phase timing
```

`Chart` is a thin immutable wrapper around `Plot`; call `.plot()` to hand the
underlying specification to `dp.save`, `dp.render` or `dp.benchplot`.

---

## Project layout

```
src/ddplot/
  _api.py        chart/ggplot entry points and Chart verbs
  core/          Plot, Layer, Aes, data handling, 19-stage build pipeline
  geoms/         geom constructors
  stats/         identity, count, bin, smooth, density, box, violin, hexbin
  positions/     identity, stack, dodge, jitter, fill
  scales/        continuous, discrete, date, colour, size, alpha, transforms
  colormaps/     palettes and continuous colour maps
  facets/        wrap and grid layout
  coords/        Cartesian, flip, fixed aspect, polar
  theme/         themes and element overrides
  layout/        measure → solve → place
  scene/         batched primitives and the emitter
  text/          font loading, outlines, measurement
  raster/        coverage rasteriser
  io/            PNG encoder
  backends/      SVG, PNG, PDF and HTML renderers
tests/           grammar, pipeline order, scales, backends, performance
examples/        runnable gallery
```

---

## Testing

```bash
pip install -e ".[test]"
python -m pytest tests -q
```

The suite covers immutability, build-stage ordering, scale behaviour, valid
PNG/SVG/PDF output, vector-PDF assertions, PDF-vs-PNG pixel parity, every
backend including image placement, and a 100k-point performance smoke test.

---

## Limitations & roadmap

- PDF text is outlined. SVG text is selectable with `text="selectable"`.
- No animation or 3-D plots yet.
- HTML backend is pan/zoom only; no hover tooltips yet.
- GPU backend is designed for but not implemented.

Contributions and issue reports are welcome! If this project helps you, a
star ⭐ means a lot and helps others find it — please star before merging,
thank you! (The Star Requirement check verifies it.) See
[`CONTRIBUTING.md`](CONTRIBUTING.md) and the
[open issues](https://github.com/Zul-Qarnain/ddplot/issues)
(`good first issue` / `help wanted` are a friendly place to start).
Release history is in [`CHANGELOG.md`](CHANGELOG.md).

---

## Contributors

Thank you to everyone who has contributed to ddplot:

- [@faizmd26](https://github.com/faizmd26) — cookbook examples for date
  axes, box plots and print export
- [@ciweilanqiu](https://github.com/ciweilanqiu) — accessible
  name/description for SVG and HTML output
- [@Elw1ngL0ve](https://github.com/Elw1ngL0ve) — opt-in selectable
  text in SVG exports

---

## License

MIT — see [`LICENSE`](LICENSE). Bundled DejaVu fonts are redistributable
under their own licence (see `src/ddplot/data/fonts/LICENSE_DEJAVU`).
