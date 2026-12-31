"""Accessibility: SVG/HTML output carries an accessible name and description.

Regression tests for issue #6: generated SVGs had no ``<title>``/``<desc>`` and
no ARIA role, and the HTML page title was always the generic "DDPlot".
"""

from __future__ import annotations

import re
from xml.etree import ElementTree as ET

import pytest

import ddplot as dp


def _chart(**kw):
    rng = __import__("numpy").random.default_rng(0)
    df = {"x": rng.normal(size=20), "y": rng.normal(size=20)}
    return dp.chart(df, x="x", y="y", **kw).points()


def test_svg_default_has_role_and_generic_label():
    svg = _chart().to_svg()
    assert 'role="img"' in svg
    assert 'aria-label="DDPlot chart"' in svg
    assert "<title>DDPlot chart</title>" in svg


def test_svg_label_falls_back_to_title():
    svg = _chart().title("Sales Q3").to_svg()
    assert 'aria-label="Sales Q3"' in svg
    assert "<title>Sales Q3</title>" in svg


def test_svg_alt_override_via_labs():
    svg = _chart().labs(alt="Scatter of visits by day").to_svg()
    assert 'aria-label="Scatter of visits by day"' in svg
    assert "<title>Scatter of visits by day</title>" in svg


def test_svg_alt_override_via_alt_method():
    svg = _chart().alt("Revenue against ad spend").to_svg()
    assert 'aria-label="Revenue against ad spend"' in svg
    assert "<title>Revenue against ad spend</title>" in svg


def test_svg_alt_is_escaped():
    svg = _chart().alt('A & <b>"quoted"</b> label').to_svg()
    # ampersand and angle brackets are escaped in the attribute and title
    assert "&amp;" in svg
    assert "&lt;b&gt;" in svg
    assert "&quot;" in svg  # double quote escaped in the aria-label attribute


def test_html_title_reflects_chart_title():
    html = _chart().title("Sales Q3").to_html()
    assert re.search(r"<title>Sales Q3</title>", html)


def test_html_title_reflects_alt_override():
    html = _chart().alt("Revenue against ad spend").to_html()
    assert re.search(r"<title>Revenue against ad spend</title>", html)


def test_render_alt_override():
    plot = _chart().plot
    svg = dp.render(plot, backend="svg", alt="Rendered override")
    assert 'aria-label="Rendered override"' in svg
    assert "<title>Rendered override</title>" in svg


def test_svg_text_defaults_to_outlines():
    chart = _chart().title("Outlined")
    svg = chart.to_svg()
    assert svg == chart.to_svg(text="outline")
    assert "<path " in svg
    assert "<text " not in svg


def test_selectable_svg_preserves_labels_and_placement(tmp_path):
    data = {"x": [1, 2, 3], "y": [3, 1, 2], "group": ["North", "South", "North"]}
    title = 'Sales & returns <Q1> "2026"'
    chart = (dp.chart(data, x="x", y="y", color="group").points()
             .labs(title=title, x="Week", y="Units"))
    svg = chart.to_svg(text="selectable")
    root = ET.fromstring(svg)
    labels = {node.text: node for node in root.findall(".//{http://www.w3.org/2000/svg}text")}
    assert {title, "Week", "Units", "North", "South"} <= labels.keys()
    assert any(label and label[0].isdigit() for label in labels)  # numeric ticks
    assert labels[title].get("font-weight") == "bold"
    assert labels["Week"].get("text-anchor") == "middle"
    assert labels["Units"].get("transform", "").startswith("rotate(90,")
    assert "Sales &amp; returns &lt;Q1&gt;" in svg
    assert root.get("aria-label") == title
    assert dp.render(chart.plot, text="selectable") == svg
    path = tmp_path / "chart.svg"
    chart.save(str(path), text="selectable")
    assert path.read_text(encoding="utf-8") == svg


def test_unknown_svg_text_mode_is_rejected():
    with pytest.raises(ValueError, match="selectable"):
        _chart().to_svg(text="unknown")
