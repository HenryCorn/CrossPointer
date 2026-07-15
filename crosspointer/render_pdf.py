"""Render a Pattern to a printable PDF: cover with preview, DMC thread
legend, and a tiled symbol chart.

Uses only PDF core fonts, so symbols are drawn from a latin-1-safe set.
Chart cells are filled with the stitch color and overlaid with the color's
symbol in black or white (whichever contrasts), so the chart works both in
color and as pure symbols.
"""

import io

from fpdf import FPDF
from PIL import Image

from crosspointer.pattern import Pattern
from crosspointer.render_png import render_preview

# Latin-1-safe, visually distinct symbols (Courier-Bold). Order matters:
# most distinct first, since early entries go to the most-used colors.
SYMBOLS = (
    "X O + # % = / \\ * @ & ? 3 5 8 A B C D E F G H J K L M N P R S T U V W "
    "Y Z a b c d e f g h k m n p r s t u v w x y z 0 2 4 6 7 9 < > ^ ~ ! $ ."
).split()

PAGE_W, PAGE_H = 210, 297  # A4 mm
MARGIN = 15
CELL = 2.5  # mm per stitch on chart pages
COLS_PER_PAGE = int((PAGE_W - 2 * MARGIN - 8) // CELL)  # 8mm for row labels
ROWS_PER_PAGE = int((PAGE_H - 2 * MARGIN - 14) // CELL)  # 14mm for the page title

AIDA_14_STITCHES_PER_CM = 14 / 2.54

# DMC color names (e.g. "Salmon Very Light") are the official product names
# printed on the floss skeins worldwide and are left untranslated on purpose
# — stitchers shop for thread by these names regardless of language.
_STRINGS = {
    "en": {
        "default_title": "My Cross-Stitch Pattern",
        "meta": "{w} x {h} stitches   |   {n} DMC colors   |   about {wcm:.0f} x {hcm:.0f} cm on 14-count aida",
        "legend_heading": "Thread list (DMC floss)",
        "stitches_suffix": "stitches",
        "chart_part": " (part {i} of {n})",
        "chart_heading": "Chart{part} - columns {x0}-{x1}, rows {y0}-{y1}",
    },
    "es": {
        "default_title": "Mi Patrón de Punto de Cruz",
        "meta": "{w} x {h} puntos   |   {n} colores DMC   |   aprox. {wcm:.0f} x {hcm:.0f} cm en tela aida de 14 puntos",
        "legend_heading": "Lista de hilos (DMC)",
        "stitches_suffix": "puntos",
        "chart_part": " (parte {i} de {n})",
        "chart_heading": "Gráfico{part} - columnas {x0}-{x1}, filas {y0}-{y1}",
    },
}


def _luminance(rgb):
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def render_pdf(pattern: Pattern, title: str | None = None, lang: str = "en") -> bytes:
    if len(pattern.colors) > len(SYMBOLS):
        raise ValueError(f"pattern has {len(pattern.colors)} colors; max {len(SYMBOLS)}")
    strings = _STRINGS.get(lang, _STRINGS["en"])
    if title is None:
        title = strings["default_title"]

    # Assign the most distinct symbols to the most-used colors.
    counts = pattern.stitch_counts()
    by_usage = sorted(range(len(pattern.colors)), key=lambda i: -counts[i])
    symbol_of = {}
    for rank, color_idx in enumerate(by_usage):
        symbol_of[color_idx] = SYMBOLS[rank]

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    _cover_page(pdf, pattern, title, strings)
    _legend_pages(pdf, pattern, symbol_of, counts, strings)
    _chart_pages(pdf, pattern, symbol_of, strings)
    return bytes(pdf.output())


def _cover_page(pdf: FPDF, pattern: Pattern, title: str, strings: dict):
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 14, title, align="C", new_x="LMARGIN", new_y="NEXT")

    w_cm = pattern.width / AIDA_14_STITCHES_PER_CM
    h_cm = pattern.height / AIDA_14_STITCHES_PER_CM
    pdf.set_font("Helvetica", "", 13)
    pdf.cell(
        0, 9,
        strings["meta"].format(w=pattern.width, h=pattern.height, n=len(pattern.colors), wcm=w_cm, hcm=h_cm),
        align="C", new_x="LMARGIN", new_y="NEXT",
    )
    pdf.ln(4)

    preview = Image.open(io.BytesIO(render_preview(pattern, max_px=1200)))
    avail_w, avail_h = PAGE_W - 2 * MARGIN, PAGE_H - pdf.get_y() - MARGIN
    scale = min(avail_w / preview.width, avail_h / preview.height)
    img_w, img_h = preview.width * scale, preview.height * scale
    pdf.image(preview, x=(PAGE_W - img_w) / 2, y=pdf.get_y(), w=img_w, h=img_h)


def _legend_pages(pdf: FPDF, pattern: Pattern, symbol_of: dict, counts: list, strings: dict):
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, strings["legend_heading"], new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    row_h = 8
    by_usage = sorted(range(len(pattern.colors)), key=lambda i: -counts[i])
    for color_idx in by_usage:
        if pdf.get_y() + row_h > PAGE_H - MARGIN:
            pdf.add_page()
        color = pattern.colors[color_idx]
        y = pdf.get_y()
        # symbol cell
        pdf.set_font("Courier", "B", 11)
        pdf.set_draw_color(0)
        pdf.rect(MARGIN, y, row_h, row_h)
        pdf.set_xy(MARGIN, y)
        pdf.cell(row_h, row_h, symbol_of[color_idx], align="C")
        # color swatch
        pdf.set_fill_color(*color.rgb)
        pdf.rect(MARGIN + row_h + 2, y, 14, row_h, style="DF")
        # text
        pdf.set_font("Helvetica", "", 11)
        pdf.set_xy(MARGIN + row_h + 20, y)
        pdf.cell(24, row_h, f"DMC {color.code}")
        pdf.cell(80, row_h, color.name)
        pdf.cell(0, row_h, f"{counts[color_idx]} {strings['stitches_suffix']}", new_x="LMARGIN", new_y="NEXT")


def _chart_pages(pdf: FPDF, pattern: Pattern, symbol_of: dict, strings: dict):
    grid = pattern.grid
    h, w = grid.shape
    pages_x = (w + COLS_PER_PAGE - 1) // COLS_PER_PAGE
    pages_y = (h + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE

    for py in range(pages_y):
        for px in range(pages_x):
            x0, y0 = px * COLS_PER_PAGE, py * ROWS_PER_PAGE
            x1, y1 = min(x0 + COLS_PER_PAGE, w), min(y0 + ROWS_PER_PAGE, h)
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 12)
            part = (
                strings["chart_part"].format(i=py * pages_x + px + 1, n=pages_x * pages_y)
                if pages_x * pages_y > 1 else ""
            )
            pdf.cell(
                0, 8,
                strings["chart_heading"].format(part=part, x0=x0 + 1, x1=x1, y0=y0 + 1, y1=y1),
                new_x="LMARGIN", new_y="NEXT",
            )
            ox, oy = MARGIN + 8, pdf.get_y() + 6

            # cells
            sym_size = CELL * 2.6  # pt; CELL mm cell -> ~65% fill
            pdf.set_font("Courier", "B", sym_size)
            for gy in range(y0, y1):
                for gx in range(x0, x1):
                    color = pattern.colors[grid[gy, gx]]
                    cx, cy = ox + (gx - x0) * CELL, oy + (gy - y0) * CELL
                    pdf.set_fill_color(*color.rgb)
                    pdf.rect(cx, cy, CELL, CELL, style="F")
                    pdf.set_text_color(*((0, 0, 0) if _luminance(color.rgb) > 110 else (255, 255, 255)))
                    pdf.set_xy(cx, cy)
                    pdf.cell(CELL, CELL, symbol_of[grid[gy, gx]], align="C")
            pdf.set_text_color(0)

            # grid lines: thin every stitch, bold every 10 (absolute coords)
            chart_w, chart_h = (x1 - x0) * CELL, (y1 - y0) * CELL
            for gx in range(x0, x1 + 1):
                bold = gx % 10 == 0 or gx in (x0, x1)
                pdf.set_line_width(0.5 if bold else 0.1)
                pdf.set_draw_color(0 if bold else 120)
                lx = ox + (gx - x0) * CELL
                pdf.line(lx, oy, lx, oy + chart_h)
            for gy in range(y0, y1 + 1):
                bold = gy % 10 == 0 or gy in (y0, y1)
                pdf.set_line_width(0.5 if bold else 0.1)
                pdf.set_draw_color(0 if bold else 120)
                ly = oy + (gy - y0) * CELL
                pdf.line(ox, ly, ox + chart_w, ly)

            # coordinate labels every 10 stitches
            pdf.set_font("Helvetica", "", 7)
            for gx in range(x0, x1 + 1):
                if gx % 10 == 0 and gx > 0:
                    pdf.set_xy(ox + (gx - x0) * CELL - 5, oy - 4)
                    pdf.cell(10, 3, str(gx), align="C")
            for gy in range(y0, y1 + 1):
                if gy % 10 == 0 and gy > 0:
                    pdf.set_xy(ox - 9, oy + (gy - y0) * CELL - 1.5)
                    pdf.cell(8, 3, str(gy), align="R")
