"""SVG backend with outlined or selectable text.

The default uses glyph paths for consistent rendering across machines.
Selectable text uses the viewer's fonts.
"""

from __future__ import annotations

from typing import Any

import numpy as np

import base64
from xml.sax.saxutils import escape as _xml_escape

from ..colormaps import rgb_to_hex
from ..io.png import encode_png, encode_png_rgba
from ..scene.nodes import Image, Markers, Polylines, Polygons, Rect, Rects, Texts
from ..text import glyph_contours, place_text

__all__ = ["SvgBackend"]

PT = 72.0


def _f(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def _hex(c) -> str:
    return rgb_to_hex(c)


def _esc_attr(value: str) -> str:
    return _xml_escape(value, {'"': "&quot;"})


def _points(pts: np.ndarray) -> str:
    return " ".join(f"{_f(x)},{_f(y)}" for x, y in np.asarray(pts))


def _path_d(contours: list[np.ndarray]) -> str:
    parts = []
    for c in contours:
        if len(c) < 3:
            continue
        parts.append("M" + "L".join(f"{_f(x)},{_f(y)}" for x, y in c) + "Z")
    return "".join(parts)


class SvgBackend:
    name = "svg"

    def __init__(self, *, text: str = "outline"):
        if text not in ("outline", "selectable"):
            raise ValueError("SVG text must be 'outline' or 'selectable'")
        self.text = text

    def render(self, scene) -> str:
        w = scene.width * PT
        h = scene.height * PT
        clip_ids: dict[tuple, str] = {}
        for element in scene.elements:
            clip = getattr(element, "clip", None)
            if clip is not None:
                key = (round(clip.x0, 4), round(clip.y0, 4), round(clip.x1, 4), round(clip.y1, 4))
                if key not in clip_ids:
                    clip_ids[key] = f"c{len(clip_ids)}"

        alt = scene.alt or "DDPlot chart"
        # An image role would hide the individual labels from assistive technology.
        role = "graphics-document document" if self.text == "selectable" else "img"
        out: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" role="{role}" '
            f'aria-label="{_esc_attr(alt)}" width="{_f(w)}" height="{_f(h)}" '
            f'viewBox="0 0 {_f(w)} {_f(h)}">',
            f"<title>{_xml_escape(alt)}</title>",
        ]
        if clip_ids:
            out.append("<defs>")
            for (x0, y0, x1, y1), cid in clip_ids.items():
                out.append(
                    f'<clipPath id="{cid}"><rect x="{_f(x0 * PT)}" y="{_f(y0 * PT)}" '
                    f'width="{_f((x1 - x0) * PT)}" height="{_f((y1 - y0) * PT)}"/></clipPath>'
                )
            out.append("</defs>")

        out.append(
            f'<rect x="0" y="0" width="{_f(w)}" height="{_f(h)}" '
            f'fill="{_hex(scene.background)}"/>'
        )

        for element in scene.elements:
            body = self._element(element)
            if not body:
                continue
            clip = getattr(element, "clip", None)
            if clip is not None:
                key = (round(clip.x0, 4), round(clip.y0, 4), round(clip.x1, 4), round(clip.y1, 4))
                out.append(f'<g clip-path="url(#{clip_ids[key]})">')
                out.append(body)
                out.append("</g>")
            else:
                out.append(body)

        out.append("</svg>")
        return "\n".join(out)

    # ------------------------------------------------------------------
    def _element(self, element: Any) -> str:
        if isinstance(element, Rect):
            return self._rect(element)
        if isinstance(element, Rects):
            return self._rects(element)
        if isinstance(element, Markers):
            return self._markers(element)
        if isinstance(element, Polylines):
            return self._polylines(element)
        if isinstance(element, Polygons):
            return self._polygons(element)
        if isinstance(element, Texts):
            return self._texts(element)
        if isinstance(element, Image):
            return self._image(element)
        return ""

    def _rect(self, el: Rect) -> str:
        x = min(el.x0, el.x1) * PT
        y = min(el.y0, el.y1) * PT
        w = abs(el.x1 - el.x0) * PT
        h = abs(el.y1 - el.y0) * PT
        stroke_w = el.linewidth * PT

        if h < 0.01 and el.fill is not None:
            return (
                f'<line x1="{_f(x)}" y1="{_f(y)}" x2="{_f(x + w)}" y2="{_f(y)}" '
                f'stroke="{_hex(el.fill)}" stroke-width="{_f(max(stroke_w, 0.5))}" '
                f'opacity="{_f(el.alpha)}"/>'
            )
        if w < 0.01 and el.fill is not None:
            return (
                f'<line x1="{_f(x)}" y1="{_f(y)}" x2="{_f(x)}" y2="{_f(y + h)}" '
                f'stroke="{_hex(el.fill)}" stroke-width="{_f(max(stroke_w, 0.5))}" '
                f'opacity="{_f(el.alpha)}"/>'
            )
        fill = _hex(el.fill) if el.fill is not None else "none"
        stroke = _hex(el.stroke) if el.stroke is not None else "none"
        sw = f' stroke-width="{_f(stroke_w)}"' if el.stroke is not None else ""
        return (
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" '
            f'fill="{fill}" stroke="{stroke}"{sw} opacity="{_f(el.alpha)}"/>'
        )

    def _rects(self, el: Rects) -> str:
        parts = []
        fills = np.asarray(el.fill)
        for i in range(len(el.x0)):
            x = min(el.x0[i], el.x1[i]) * PT
            y = min(el.y0[i], el.y1[i]) * PT
            w = abs(el.x1[i] - el.x0[i]) * PT
            h = abs(el.y1[i] - el.y0[i]) * PT
            if w < 0.01 or h < 0.01:
                continue
            parts.append(
                f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" '
                f'fill="{_hex(fills[i])}" opacity="{_f(float(el.alpha[i]))}"/>'
            )
        return "".join(parts)

    def _markers(self, el: Markers) -> str:
        parts = []
        shape = el.shape
        xs = np.asarray(el.x) * PT
        ys = np.asarray(el.y) * PT
        rs = np.asarray(el.diam) * PT / 2.0
        colours = np.asarray(el.colour)
        alphas = np.asarray(el.alpha)
        for i in range(len(xs)):
            r = max(float(rs[i]), 0.4)
            fill = _hex(colours[i])
            alpha = _f(float(alphas[i]))
            shp = shape[i] if isinstance(shape, np.ndarray) else shape
            if shp in ("square", "s"):
                parts.append(
                    f'<rect x="{_f(xs[i] - r)}" y="{_f(ys[i] - r)}" width="{_f(2 * r)}" '
                    f'height="{_f(2 * r)}" fill="{fill}" opacity="{alpha}"/>'
                )
            elif shp in ("triangle", "t"):
                pts = [(xs[i], ys[i] - r), (xs[i] - r, ys[i] + r), (xs[i] + r, ys[i] + r)]
                parts.append(
                    f'<polygon points="{_points(np.array(pts))}" fill="{fill}" opacity="{alpha}"/>'
                )
            elif shp in ("diamond", "d"):
                pts = [(xs[i], ys[i] - r), (xs[i] + r, ys[i]), (xs[i], ys[i] + r), (xs[i] - r, ys[i])]
                parts.append(
                    f'<polygon points="{_points(np.array(pts))}" fill="{fill}" opacity="{alpha}"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{_f(xs[i])}" cy="{_f(ys[i])}" r="{_f(r)}" '
                    f'fill="{fill}" opacity="{alpha}"/>'
                )
        return "".join(parts)

    def _polylines(self, el: Polylines) -> str:
        parts = []
        for line in el.lines:
            if len(line) < 2:
                continue
            parts.append(
                f'<polyline points="{_points(np.asarray(line) * PT)}" fill="none" '
                f'stroke="{_hex(el.colour)}" stroke-width="{_f(max(el.width * PT, 0.4))}" '
                f'stroke-linejoin="round" stroke-linecap="round" opacity="{_f(el.alpha)}"/>'
            )
        return "".join(parts)

    def _polygons(self, el: Polygons) -> str:
        parts = []
        stroke = _hex(el.stroke) if el.stroke is not None else "none"
        sw = f' stroke-width="{_f(el.linewidth * PT)}"' if el.stroke is not None else ""
        for poly in el.polys:
            if len(poly) < 3:
                continue
            parts.append(
                f'<polygon points="{_points(np.asarray(poly) * PT)}" fill="{_hex(el.fill)}" '
                f'stroke="{stroke}"{sw} opacity="{_f(el.alpha)}"/>'
            )
        return "".join(parts)

    def _image(self, el: Image) -> str:
        if el.rgba is None:
            return ""
        arr = np.asarray(el.rgba)
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        if arr.ndim == 2:
            arr = np.dstack([arr, arr, arr])
        if arr.shape[2] == 3:
            alpha = np.full(arr.shape[:2] + (1,), 255, dtype=np.uint8)
            arr = np.dstack([arr, alpha])
        payload = base64.b64encode(
            encode_png_rgba(arr) if arr.shape[2] == 4 else encode_png(arr[:, :, :3])
        ).decode("ascii")
        x0, x1 = sorted((el.x0, el.x1))
        y0, y1 = sorted((el.y0, el.y1))
        op = f' opacity="{_f(el.alpha)}"' if el.alpha < 1 else ""
        interp = "optimizeQuality" if el.interpolate else "optimizeSpeed"
        return (
            f'<image x="{_f(x0 * PT)}" y="{_f(y0 * PT)}" '
            f'width="{_f((x1 - x0) * PT)}" height="{_f((y1 - y0) * PT)}" '
            f'preserveAspectRatio="none" image-rendering="{interp}"{op} '
            f'href="data:image/png;base64,{payload}"/>'
        )

    def _texts(self, el: Texts) -> str:
        parts = []
        colour = _hex(el.colour)
        for i, text in enumerate(el.text):
            if text is None or text == "":
                continue
            glyphs, _ = place_text(
                str(text), float(el.x[i]), float(el.y[i]), el.size,
                bold=el.bold, hjust=el.hjust, vjust=el.vjust,
            )
            if self.text == "selectable":
                # Use the same baseline as outlined text. Let the viewer align its
                # own glyphs at standard anchors, even when a fallback font is used.
                _, left, baseline = glyphs[0]
                cx, cy = float(el.x[i]) * PT, float(el.y[i]) * PT
                anchor = {0.0: "start", 0.5: "middle", 1.0: "end"}.get(el.hjust)
                x = cx if anchor else left * PT
                rotation = (
                    f' transform="rotate({_f(el.angle)},{_f(cx)},{_f(cy)})"' if el.angle else ""
                )
                parts.append(
                    f'<text x="{_f(x)}" y="{_f(baseline * PT)}" text-anchor="{anchor or "start"}" '
                    f'font-family="DejaVu Sans, Arial, sans-serif" font-size="{_f(el.size)}" '
                    f'font-weight="{"bold" if el.bold else "normal"}" fill="{colour}" '
                    f'opacity="{_f(el.alpha)}" xml:space="preserve"{rotation}>'
                    f'{_xml_escape(str(text))}</text>'
                )
                continue
            contours = []
            for ch, pen_x, baseline in glyphs:
                for contour in glyph_contours(ch, el.size, bold=el.bold, dpi=PT):
                    c = contour.copy()
                    c[:, 0] += pen_x * PT
                    c[:, 1] += baseline * PT
                    contours.append(c)
            d = _path_d(contours)
            if not d:
                continue
            if el.angle:
                cx = float(el.x[i]) * PT
                cy = float(el.y[i]) * PT
                parts.append(
                    f'<g transform="rotate({_f(el.angle)},{_f(cx)},{_f(cy)})">'
                    f'<path d="{d}" fill="{colour}" opacity="{_f(el.alpha)}"/></g>'
                )
            else:
                parts.append(f'<path d="{d}" fill="{colour}" opacity="{_f(el.alpha)}"/>')
        return "".join(parts)
