"""Public API: the kid-friendly ``chart()`` verbs and the grammar entry point.

Both APIs produce the same immutable :class:`~ddplot.core.plot.Plot`.  ``Chart``
is a thin wrapper so method names such as ``.theme()`` never collide with the
dataclass fields.
"""

from __future__ import annotations

import os
import time
from dataclasses import replace
from typing import Any

import numpy as np

from .backends import HtmlBackend, PdfBackend, RasterBackend, SvgBackend
from .core.aes import Aes, aes, after_scale, after_stat, normalize_aes
from .core.build import build
from .core.data import to_columns
from .core.layer import Layer
from .core.plot import Plot
from .io.png import encode_png, write_png
from .scene.emit import emit_scene
from .theme import Theme, theme as theme_factory, theme_bw, theme_grey, theme_minimal, theme_void

__all__ = [
    "Chart", "chart", "ggplot", "save", "render", "benchplot",
    "scatter", "line", "bar", "hist", "box", "density", "area", "quick",
]


def _has_columns(data: Any) -> set[str]:
    if data is None:
        return set()
    try:
        return set(to_columns(data).keys())
    except Exception:
        return set()


class Chart:
    """A chainable, immutable chart builder (the primary API)."""

    def __init__(self, plot: Plot) -> None:
        self._plot = plot

    # -- construction ---------------------------------------------------
    def _replace(self, **changes: Any) -> "Chart":
        return Chart(replace(self._plot, **changes))

    def _layer(self, layer: Layer) -> "Chart":
        return Chart(self._plot + layer)

    def __add__(self, other: Any) -> "Chart":
        return Chart(self._plot + other)

    def __radd__(self, other: Any) -> "Chart":
        if isinstance(other, Plot):
            return Chart(other + self._plot)
        return NotImplemented

    @property
    def plot(self) -> Plot:
        return self._plot

    # -- geoms ----------------------------------------------------------
    def points(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_point

        return self._layer(geom_point(mapping, data, **kw))

    def line(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_line

        return self._layer(geom_line(mapping, data, **kw))

    def path(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_path

        return self._layer(geom_path(mapping, data, **kw))

    def step(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_step

        return self._layer(geom_step(mapping, data, **kw))

    def area(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_area

        return self._layer(geom_area(mapping, data, **kw))

    def ribbon(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_ribbon

        return self._layer(geom_ribbon(mapping, data, **kw))

    def bars(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_bar, geom_col

        y_mapped = (
            "y" in kw
            or (mapping is not None and "y" in mapping.mapping)
            or "y" in self._plot.mapping.mapping
        )
        if y_mapped and "stat" not in kw:
            return self._layer(geom_col(mapping, data, **kw))
        return self._layer(geom_bar(mapping, data, **kw))

    def hist(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_histogram

        return self._layer(geom_histogram(mapping, data, **kw))

    def pie(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .coords import coord_polar

        if "fill" not in kw and "fill" not in self._plot.mapping.mapping:
            xmap = self._plot.mapping.mapping.get("x")
            if isinstance(xmap, str):
                kw = {**kw, "fill": xmap}
        chart = self.bars(mapping, data, **kw)
        return chart._replace(coord=coord_polar("y"))

    def density(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_density

        return self._layer(geom_density(mapping, data, **kw))

    def smooth(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_smooth

        return self._layer(geom_smooth(mapping, data, **kw))

    def text(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_text

        return self._layer(geom_text(mapping, data, **kw))

    def tile(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_tile

        return self._layer(geom_tile(mapping, data, **kw))

    def box(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_boxplot

        return self._layer(geom_boxplot(mapping, data, **kw))

    def violin(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_violin

        return self._layer(geom_violin(mapping, data, **kw))

    def segment(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_segment

        return self._layer(geom_segment(mapping, data, **kw))

    def errorbar(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_errorbar

        return self._layer(geom_errorbar(mapping, data, **kw))

    def pointrange(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_pointrange

        return self._layer(geom_pointrange(mapping, data, **kw))

    def rect(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_rect

        return self._layer(geom_rect(mapping, data, **kw))

    def hex(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        from .geoms import geom_hex

        return self._layer(geom_hex(mapping, data, **kw))

    def image(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        """Place raster images (annotations, backgrounds, icons).

        ``chart(...).image(image=arr, x=..., y=..., width_frac=0.2)`` puts an
        ``(H, W, 3|4)`` uint8 array at a data position; with no coordinates the
        image covers the whole panel.
        """
        from .geoms import geom_image

        return self._layer(geom_image(mapping, data, **kw))

    def rug(self, mapping: Aes | None = None, data: Any = None, **kw: Any) -> "Chart":
        """Add marginal tick marks showing every observation.

        ``sides`` is any combination of ``"tblr"`` (default ``"bl"``) and
        ``length`` is the tick length as a fraction of the panel (default
        ``0.03``).
        """
        from .geoms import geom_rug

        return self._layer(geom_rug(mapping, data, **kw))

    def hline(self, y: float = 0.0, **kw: Any) -> "Chart":
        from .geoms import geom_hline

        return self._layer(geom_hline(None, None, yintercept=y, **kw))

    def vline(self, x: float = 0.0, **kw: Any) -> "Chart":
        from .geoms import geom_vline

        return self._layer(geom_vline(None, None, xintercept=x, **kw))

    # -- labels ---------------------------------------------------------
    def title(self, text: str) -> "Chart":
        return self._replace(labels={**self._plot.labels, "title": text})

    def subtitle(self, text: str) -> "Chart":
        return self._replace(labels={**self._plot.labels, "subtitle": text})

    def caption(self, text: str) -> "Chart":
        return self._replace(labels={**self._plot.labels, "caption": text})

    def xlabel(self, text: str) -> "Chart":
        return self._replace(labels={**self._plot.labels, "x": text})

    def ylabel(self, text: str) -> "Chart":
        return self._replace(labels={**self._plot.labels, "y": text})

    def labs(self, **kwargs: Any) -> "Chart":
        return self._replace(labels={**self._plot.labels, **kwargs})

    def alt(self, text: str) -> "Chart":
        """Set the accessible description (SVG ``aria-label``/``<title>`` and HTML page title)."""
        return self._replace(labels={**self._plot.labels, "alt": text})

    # -- structure ------------------------------------------------------
    def facet_wrap(self, fields: Any, ncol: int | None = None, free: str = "fixed") -> "Chart":
        from .facets import facet_wrap

        return self._replace(facet=facet_wrap(fields, ncol, free))

    def facet_grid(self, rows: Any = None, cols: Any = None, free: str = "fixed") -> "Chart":
        from .facets import facet_grid

        return self._replace(facet=facet_grid(rows, cols, free))

    def flip(self) -> "Chart":
        from .coords import coord_flip

        return self._replace(coord=coord_flip())

    def fixed(self, ratio: float = 1.0) -> "Chart":
        from .coords import coord_fixed

        return self._replace(coord=coord_fixed(ratio))

    def polar(self, theta: str = "x", start: float = 0.0, direction: int = 1) -> "Chart":
        from .coords import coord_polar

        return self._replace(coord=coord_polar(theta, start, direction))

    def xlim(self, lo: float, hi: float) -> "Chart":
        from .coords import coord_cartesian

        coord = self._plot.coord
        ylim = getattr(coord, "ylim", None)
        return self._replace(coord=coord_cartesian((lo, hi), ylim))

    def ylim(self, lo: float, hi: float) -> "Chart":
        from .coords import coord_cartesian

        coord = self._plot.coord
        xlim = getattr(coord, "xlim", None)
        return self._replace(coord=coord_cartesian(xlim, (lo, hi)))

    def size(self, width: float, height: float) -> "Chart":
        return self._replace(width=float(width), height=float(height))

    # -- scale shortcuts ---------------------------------------------------
    def _scale(self, scale: Any) -> "Chart":
        return Chart(self._plot + scale)

    def xlog10(self) -> "Chart":
        from .scales import scale_x_log10

        return self._scale(scale_x_log10())

    def ylog10(self) -> "Chart":
        from .scales import scale_y_log10

        return self._scale(scale_y_log10())

    def xlog2(self) -> "Chart":
        from .scales import scale_x_log2

        return self._scale(scale_x_log2())

    def ylog2(self) -> "Chart":
        from .scales import scale_y_log2

        return self._scale(scale_y_log2())

    def xln(self) -> "Chart":
        from .scales import scale_x_ln

        return self._scale(scale_x_ln())

    def yln(self) -> "Chart":
        from .scales import scale_y_ln

        return self._scale(scale_y_ln())

    def xsqrt(self) -> "Chart":
        from .scales import scale_x_sqrt

        return self._scale(scale_x_sqrt())

    def ysqrt(self) -> "Chart":
        from .scales import scale_y_sqrt

        return self._scale(scale_y_sqrt())

    def xreverse(self) -> "Chart":
        from .scales import scale_x_reverse

        return self._scale(scale_x_reverse())

    def yreverse(self) -> "Chart":
        from .scales import scale_y_reverse

        return self._scale(scale_y_reverse())

    def theme(self, **overrides: Any) -> "Chart":
        base = self._plot.theme
        existing = dict(base.overrides) if isinstance(base, Theme) else {}
        name = base.name if isinstance(base, Theme) else "grey"
        return self._replace(theme=Theme(name, {**existing, **overrides}))

    def theme_grey(self) -> "Chart":
        return self._replace(theme=theme_grey())

    def theme_minimal(self) -> "Chart":
        return self._replace(theme=theme_minimal())

    def theme_bw(self) -> "Chart":
        return self._replace(theme=theme_bw())

    def theme_void(self) -> "Chart":
        return self._replace(theme=theme_void())

    # -- rendering ------------------------------------------------------
    def render(self, backend: str = "svg", dpi: float = 96.0, *, text: str = "outline"):
        return render(self._plot, backend=backend, dpi=dpi, text=text)

    def to_svg(self, *, text: str = "outline") -> str:
        """Return SVG with glyph outlines or searchable labels via ``text="selectable"``."""
        return render(self._plot, backend="svg", text=text)

    def to_html(self) -> str:
        return render(self._plot, backend="html")

    def to_pdf(self, dpi: float = 144.0) -> bytes:
        return render(self._plot, backend="pdf", dpi=dpi)

    def to_png(self, dpi: float = 96.0) -> bytes:
        return encode_png(render(self._plot, backend="raster", dpi=dpi))

    def save(self, path: str, dpi: float = 144.0, **kwargs: Any) -> str:
        return save(self._plot, path, dpi=dpi, **kwargs)

    def show(self, path: str | None = None, dpi: float = 144.0) -> str:
        target = path or "ddplot.png"
        self.save(target, dpi=dpi)
        try:
            from IPython import get_ipython
            from IPython.display import Image, display

            if get_ipython() is not None:
                display(Image(filename=target))
        except Exception:
            pass
        return target

    def explain(self) -> "Chart":
        lines = [f"DDPlot chart with {len(self._plot.layers)} layer(s):"]
        for i, layer in enumerate(self._plot.layers, 1):
            lines.append(f"  {i}. {layer.geom} (stat={layer.stat or 'identity'}, position={layer.position})")
        if self._plot.facet is not None:
            lines.append(f"  facet: {type(self._plot.facet).__name__}")
        if self._plot.labels:
            lines.append(f"  labels: {self._plot.labels}")
        print("\n".join(lines))
        return self

    def __repr__(self) -> str:
        return f"<DDPlot chart: {len(self._plot.layers)} layer(s)>"


def chart(data: Any = None, x: Any = None, y: Any = None, **kwargs: Any) -> Chart:
    """Kid-friendly entry point.

    Strings that match a column name become mappings; anything else becomes a
    fixed style::

        chart(tips, x="total_bill", y="tip", color="day").points()
        chart(tips, x="total_bill", y="tip", color="red").points()
    """
    columns = _has_columns(data)
    for axis, value in (("x", x), ("y", y)):
        if isinstance(value, str) and columns and value not in columns:
            available = ", ".join(sorted(columns))
            raise ValueError(
                f"{axis}={value!r} is not a column in the data; "
                f"available columns: {available}"
            )
    mapping: dict[str, Any] = {}
    defaults: dict[str, Any] = {}
    items = [("x", x), ("y", y), *kwargs.items()]
    for key, value in items:
        key = normalize_aes(key)
        if value is None:
            continue
        if isinstance(value, str) and value in columns:
            mapping[key] = value
        elif isinstance(value, np.ndarray) and len(value) == 0:
            continue
        else:
            defaults[key] = value
    return Chart(Plot(data=data, mapping=Aes(mapping), defaults=defaults))


def ggplot(data: Any = None, mapping: Aes | None = None) -> Plot:
    """The grammar API: ``ggplot(df, aes(x, y)) + geom_point()``."""
    return Plot(data=data, mapping=mapping or Aes())


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------


def render(
    plot: Any, backend: str = "svg", dpi: float = 96.0, alt: str | None = None,
    *, text: str = "outline",
):
    """Build and render ``plot`` with the requested backend.

    ``alt`` overrides the chart's accessible description (used as the SVG
    ``aria-label``/``<title>`` and the HTML page title).
    For SVG, ``text="selectable"`` emits native text instead of glyph outlines.
    """
    if backend != "svg" and text != "outline":
        raise ValueError("Selectable text is only available for SVG output")
    if isinstance(plot, Chart):
        plot = plot.plot
    if alt is not None:
        plot = replace(plot, labels={**plot.labels, "alt": alt})
    built = build(plot)
    scene = emit_scene(built)
    if backend in ("svg",):
        return SvgBackend(text=text).render(scene)
    if backend in ("raster", "png"):
        return RasterBackend(dpi).render(scene)
    if backend in ("html",):
        return HtmlBackend().render(scene)
    if backend in ("pdf",):
        return PdfBackend(dpi).render(scene)
    raise ValueError(f"unknown backend {backend!r}")


def save(plot: Any, path: str, dpi: float = 144.0, **kwargs: Any) -> str:
    """Render ``plot`` to ``path`` (``.svg`` or ``.png``).

    ``alt`` (keyword) overrides the chart's accessible description.
    Use ``text="selectable"`` for searchable SVG labels.
    """
    if isinstance(plot, Chart):
        plot = plot.plot
    alt = kwargs.pop("alt", None)
    text = kwargs.pop("text", "outline")
    ext = os.path.splitext(path)[1].lower()
    if ext != ".svg" and text != "outline":
        raise ValueError("Selectable text is only available for SVG output")
    if ext == ".svg":
        svg = render(plot, backend="svg", alt=alt, text=text)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(svg)
    elif ext in (".png", ".PNG"):
        write_png(path, render(plot, backend="raster", dpi=dpi, alt=alt))
    elif ext in (".html", ".HTML", ".htm"):
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(render(plot, backend="html", alt=alt))
    elif ext in (".pdf", ".PDF"):
        data = render(plot, backend="pdf", dpi=dpi, alt=alt)
        with open(path, "wb") as handle:
            handle.write(data)
    else:
        raise ValueError(f"unsupported extension {ext!r}; use .svg, .png, .html or .pdf")
    return path


ggsave = save



# ---------------------------------------------------------------------------
# one-liners
# ---------------------------------------------------------------------------


def scatter(data: Any, x: Any, y: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).points()


def line(data: Any, x: Any, y: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).line()


def bar(data: Any, x: Any, y: Any = None, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).bars()


def hist(data: Any, x: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, **kwargs).hist()


def pie(data: Any, x: Any, y: Any = None, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).pie()


def box(data: Any, x: Any, y: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).box()


def density(data: Any, x: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, **kwargs).density()


def area(data: Any, x: Any, y: Any, **kwargs: Any) -> Chart:
    return chart(data, x=x, y=y, **kwargs).area()


def quick(data: Any, **kwargs: Any) -> Chart:
    """Guess a sensible chart from the column dtypes."""
    cols = to_columns(data)
    names = list(cols.keys())
    numeric = [n for n in names if np.asarray(cols[n]).dtype.kind in "iuf"]
    categorical = [n for n in names if n not in numeric]
    if len(numeric) >= 2:
        return chart(data, x=numeric[0], y=numeric[1], **kwargs).points()
    if numeric and categorical:
        return chart(data, x=categorical[0], y=numeric[0], **kwargs).box()
    if numeric:
        return chart(data, x=numeric[0], **kwargs).hist()
    raise ValueError("quick() needs at least one numeric column")


# ---------------------------------------------------------------------------
# benchmarking
# ---------------------------------------------------------------------------


def benchplot(plot: Any, n: int = 3, dpi: float = 96.0) -> dict[str, Any]:
    """Time the four phases: build, render-tree, draw, total (median of ``n``)."""
    if isinstance(plot, Chart):
        plot = plot.plot
    build_times, tree_times, draw_times, totals = [], [], [], []
    for _ in range(max(n, 1)):
        start = time.perf_counter()
        built = build(plot)
        t_build = time.perf_counter()
        scene = emit_scene(built)
        t_tree = time.perf_counter()
        RasterBackend(dpi).render(scene)
        t_draw = time.perf_counter()
        build_times.append(t_build - start)
        tree_times.append(t_tree - t_build)
        draw_times.append(t_draw - t_tree)
        totals.append(t_draw - start)
    median = lambda xs: float(np.median(xs))
    return {
        "construct": 0.0,
        "build": median(build_times),
        "render_tree": median(tree_times),
        "draw": median(draw_times),
        "total": median(totals),
        "dpi": dpi,
    }
