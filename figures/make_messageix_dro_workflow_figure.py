# -*- coding: utf-8 -*-
"""
Create a manuscript-ready workflow figure for the revised research frame.
The figure keeps the preferred three-stage layout, but the wording is aligned
with the revised paper: robust cost-risk assessment is the main theme, while
sample-wise integrated assessment modelling is the method.
"""
from __future__ import annotations

from pathlib import Path
import textwrap
import svgwrite
import cairosvg

OUT_DIR = Path(__file__).resolve().parent
SVG_PATH = OUT_DIR / "messageix_dro_workflow_refined.svg"
PDF_PATH = OUT_DIR / "messageix_dro_workflow_refined.pdf"
PNG_PATH = OUT_DIR / "messageix_dro_workflow_refined.png"

# Landscape canvas; same overall layout as the previous workflow figure.
W, H = 1700, 1030
FONT = "Arial, Helvetica, sans-serif"

COLORS = {
    "ink": "#182433",
    "muted": "#5d6b78",
    "line": "#52606d",
    "dash": "#9aa6b2",
    "stage1": "#eaf3f8",
    "stage2": "#fbf2ea",
    "stage3": "#edf7f1",
    "blue_fill": "#f3f9fd",
    "blue_stroke": "#73a8c9",
    "orange_fill": "#fff6ec",
    "orange_stroke": "#d9a06a",
    "green_fill": "#f4fbf5",
    "green_stroke": "#85b994",
    "gray_fill": "#fbfbfa",
    "gray_stroke": "#9aa6ad",
    "pill_fill": "#e7f2fa",
    "pill_stroke": "#7aa8c3",
    "pill2_fill": "#fff0df",
    "pill2_stroke": "#d4a16f",
    "pill3_fill": "#eaf6ed",
    "pill3_stroke": "#89b996",
    "purple_fill": "#f4effa",
    "purple_stroke": "#a99ac7",
    "red_fill": "#fff3f2",
    "red_stroke": "#cf8c86",
}


def add_marker_defs(dwg: svgwrite.Drawing):
    for name, color in [("arrow", COLORS["line"]), ("arrowLight", "#7b8794")]:
        marker = dwg.marker(id=name, insert=(10, 5), size=(10, 10), orient="auto", markerUnits="strokeWidth")
        marker.add(dwg.path(d="M 0 0 L 10 5 L 0 10 z", fill=color))
        dwg.defs.add(marker)


def panel(dwg, x, y, w, h, label, fill):
    dwg.add(dwg.rect((x, y), (w, h), rx=30, ry=30, fill=fill,
                     stroke=COLORS["dash"], stroke_width=3.0, stroke_dasharray="12,9"))
    dwg.add(dwg.text(label, insert=(x + 36, y + 48), fill=COLORS["ink"],
                     font_family=FONT, font_size=28, font_weight="bold"))


def wrap_lines(text: str, width: int):
    lines = []
    for part in text.split("\n"):
        if part.strip():
            lines.extend(textwrap.wrap(part, width=width, break_long_words=False, replace_whitespace=False))
        else:
            lines.append("")
    return lines


def draw_text_block(dwg, x, y, w, title, body, title_size=24, body_size=19, body_wrap=28):
    dwg.add(dwg.text(title, insert=(x + w/2, y), text_anchor="middle",
                     fill=COLORS["ink"], font_family=FONT, font_size=title_size,
                     font_weight="bold"))
    lines = wrap_lines(body, body_wrap)
    ty = y + 28
    for i, line in enumerate(lines):
        dwg.add(dwg.text(line, insert=(x + w/2, ty + i*(body_size+5)),
                         text_anchor="middle", fill=COLORS["ink"],
                         font_family=FONT, font_size=body_size))


def box(dwg, x, y, w, h, title, body, fill, stroke, body_wrap=28,
        title_size=24, body_size=19):
    dwg.add(dwg.rect((x, y), (w, h), rx=24, ry=24, fill=fill,
                     stroke=stroke, stroke_width=2.2))
    draw_text_block(dwg, x + 12, y + 36, w - 24, title, body,
                    title_size=title_size, body_size=body_size, body_wrap=body_wrap)


def pill(dwg, x, y, w, h, text, fill, stroke, size=18):
    dwg.add(dwg.rect((x, y), (w, h), rx=h/2, ry=h/2, fill=fill,
                     stroke=stroke, stroke_width=1.9))
    dwg.add(dwg.text(text, insert=(x + w/2, y + h/2 + size/3), text_anchor="middle",
                     fill=COLORS["ink"], font_family=FONT, font_size=size,
                     font_weight="bold"))


def arrow(dwg, start, end, points=None, dashed=False, light=False):
    color = "#7b8794" if light else COLORS["line"]
    marker = "url(#arrowLight)" if light else "url(#arrow)"
    coords = [start] + (points or []) + [end]
    d = "M" + f"{coords[0][0]},{coords[0][1]}" + "".join([f" L{p[0]},{p[1]}" for p in coords[1:]])
    attrs = dict(d=d, fill="none", stroke=color, stroke_width=2.4,
                 marker_end=marker, stroke_linecap="round", stroke_linejoin="round")
    if dashed:
        attrs["stroke_dasharray"] = "8,7"
    dwg.add(dwg.path(**attrs))


def connector(dwg, start, end, points=None):
    coords = [start] + (points or []) + [end]
    d = "M" + f"{coords[0][0]},{coords[0][1]}" + "".join([f" L{p[0]},{p[1]}" for p in coords[1:]])
    dwg.add(dwg.path(d=d, fill="none", stroke="#8a96a3", stroke_width=1.7,
                     opacity=0.75, stroke_linecap="round", stroke_linejoin="round"))


def main():
    dwg = svgwrite.Drawing(str(SVG_PATH), size=(W, H), viewBox=f"0 0 {W} {H}")
    add_marker_defs(dwg)
    dwg.add(dwg.rect((0, 0), (W, H), fill="white"))

    # Title block aligned with the revised manuscript title logic.
    dwg.add(dwg.text("Robust Cost-Risk Assessment of Power-System Transition",
                     insert=(W/2, 52), text_anchor="middle",
                     fill="#111827", font_family=FONT, font_size=38, font_weight="bold"))
    dwg.add(dwg.text("A sample-wise integrated assessment modelling approach",
                     insert=(W/2, 85), text_anchor="middle", fill=COLORS["muted"],
                     font_family=FONT, font_size=22))

    # Stage panels
    panel(dwg, 38, 112, 1624, 260, "Stage 1. Research framing and scenario construction", COLORS["stage1"])
    panel(dwg, 38, 398, 1624, 280, "Stage 2. Sample-wise integrated assessment loop", COLORS["stage2"])
    panel(dwg, 38, 705, 1624, 255, "Stage 3. Risk interpretation and planning insights", COLORS["stage3"])

    # Stage 1 nodes: align with Section 3.1 research frame.
    y1, bw, bh = 182, 315, 120
    xs = [90, 485, 880, 1275]
    box(dwg, xs[0], y1, bw, bh, "Public data & calibration",
        "Yearbook; NEA/CEC\nIRENA; NREL ATB\n2024 capacity anchors",
        COLORS["green_fill"], COLORS["green_stroke"], body_wrap=26, title_size=23, body_size=18)
    box(dwg, xs[1], y1, bw, bh, "Assessment model core",
        "MESSAGEix-based\nChina power sector\n2025-2030; 6 technologies",
        COLORS["gray_fill"], COLORS["gray_stroke"], body_wrap=26, title_size=23, body_size=18)
    box(dwg, xs[2], y1, bw, bh, "Assessment focus",
        "Cost-risk exposure\nDigitalization channels\nEmission response",
        COLORS["red_fill"], COLORS["red_stroke"], body_wrap=26, title_size=23, body_size=18)
    box(dwg, xs[3], y1, bw, bh, "Scenario design",
        "Digitalization cases\ncarbon-price pathways\nshared uncertainty samples",
        COLORS["blue_fill"], COLORS["blue_stroke"], body_wrap=26, title_size=23, body_size=18)

    for i in range(3):
        arrow(dwg, (xs[i]+bw, y1+60), (xs[i+1], y1+60), light=True)

    pill(dwg, 320, 324, 1060, 38,
         "Common calibrated inputs and shared uncertainty samples ensure comparable scenario evaluation",
         COLORS["pill_fill"], COLORS["pill_stroke"], size=17)
    # No drop-lines from the Stage 1 boxes to the shared ribbon; the ribbon itself
    # is sufficient to indicate common calibrated inputs.

    # Stage 2 nodes
    y2, w2, h2 = 470, 300, 126
    x2 = [95, 490, 885, 1280]
    box(dwg, x2[0], y2, w2, h2, "Scenario-sample matrix",
        "4 digitalization cases\n3 carbon-price paths\n100 samples each",
        COLORS["blue_fill"], COLORS["blue_stroke"], body_wrap=26, title_size=22, body_size=17)
    box(dwg, x2[1], y2, w2, h2, "Repeated model solves",
        "Update demand\nand renewable costs\napply carbon price",
        COLORS["gray_fill"], COLORS["gray_stroke"], body_wrap=26, title_size=22, body_size=17)
    box(dwg, x2[2], y2, w2, h2, "Sample-wise outputs",
        "System-cost indicator\ngeneration mix\nCO2 indicator",
        COLORS["green_fill"], COLORS["green_stroke"], body_wrap=26, title_size=22, body_size=17)
    box(dwg, x2[3], y2, w2, h2, "Robust risk metrics",
        "Mean; empirical p95\nmaximum; standard\ndeviation",
        COLORS["purple_fill"], COLORS["purple_stroke"], body_wrap=26, title_size=22, body_size=17)

    arrow(dwg, (850, 362), (850, 405), light=True)
    for i in range(3):
        arrow(dwg, (x2[i]+w2, y2+h2/2), (x2[i+1], y2+h2/2), light=False)

    pill(dwg, 510, 630, 680, 36,
         "Calibration check and one-way sensitivity analysis (S1-S2)",
         COLORS["pill2_fill"], COLORS["pill2_stroke"], size=15)
    # Keep the calibration/sensitivity ribbon clean, without extra drop-lines.

    # Stage 3 nodes
    y3, w3, h3 = 775, 370, 118
    x3 = [130, 665, 1200]
    box(dwg, x3[0], y3, w3, h3, "Cost-risk profile",
        "Lower mean, p95,\nmaximum and dispersion",
        COLORS["blue_fill"], COLORS["blue_stroke"], body_wrap=32, title_size=24, body_size=19)
    box(dwg, x3[1], y3, w3, h3, "Channel separation",
        "eta lowers cost level\nkappa compresses\ntail-risk dispersion",
        COLORS["orange_fill"], COLORS["orange_stroke"], body_wrap=32, title_size=24, body_size=18)
    box(dwg, x3[2], y3, w3, h3, "Emission-response diagnosis",
        "Fossil-baseload persistence\nkeeps CO2 stable\nemissions respond weakly",
        COLORS["gray_fill"], COLORS["gray_stroke"], body_wrap=32, title_size=23, body_size=18)

    # Downward flow from the assessment layer to the interpretation layer.
    # Keep the main vertical arrow and use short side arrows between boxes to avoid stray lines.
    arrow(dwg, (850, 666), (x3[1] + w3/2, y3), light=True)
    arrow(dwg, (x3[1], y3 + h3/2), (x3[0] + w3, y3 + h3/2), light=True)
    arrow(dwg, (x3[1] + w3, y3 + h3/2), (x3[2], y3 + h3/2), light=True)

    pill(dwg, 315, 925, 1070, 38,
         "Planning implication: risk-aware planning should separate cost robustness from emission response",
         COLORS["pill3_fill"], COLORS["pill3_stroke"], size=17)
    # Keep the final implication ribbon visually clean without extra vertical stubs.

    # Notes
    dwg.add(dwg.text("Notes: LowCP = low carbon-price pathway; p95 = empirical 95th percentile.",
                     insert=(W/2, 1000), text_anchor="middle", fill=COLORS["muted"],
                     font_family=FONT, font_size=17, font_style="italic"))

    dwg.save()
    cairosvg.svg2pdf(url=str(SVG_PATH), write_to=str(PDF_PATH), output_width=W, output_height=H)
    cairosvg.svg2png(url=str(SVG_PATH), write_to=str(PNG_PATH), output_width=W*2, output_height=H*2)


if __name__ == "__main__":
    main()
    print(f"Saved {SVG_PATH}")
    print(f"Saved {PDF_PATH}")
    print(f"Saved {PNG_PATH}")
