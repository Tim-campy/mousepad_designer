"""Renderizador unificado usando Cairo (pycairo)."""
import cairo
import textwrap
from .render_engine import PanelLayout, MM_TO_PT, SLOPE_WIDTH

def surface_for_png(width_pt, height_pt):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(width_pt), int(height_pt))
    ctx = cairo.Context(surf)
    return surf, ctx

def surface_for_pdf(filename, width_pt, height_pt):
    surf = cairo.PDFSurface(filename, width_pt, height_pt)
    ctx = cairo.Context(surf)
    return surf, ctx

def draw_mousepad_bg(ctx, width_pt, height_pt, bg_color):
    ctx.set_source_rgb(*hex_to_rgb(bg_color))
    ctx.rectangle(0, 0, width_pt, height_pt)
    ctx.fill()

def draw_rounded_rect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + r, y + r, r, 3.14159, 3.14159 * 1.5)
    ctx.arc(x + w - r, y + r, r, 3.14159 * 1.5, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, 3.14159 * 0.5)
    ctx.arc(x + r, y + h - r, r, 3.14159 * 0.5, 3.14159)
    ctx.close_path()

def draw_panel(ctx, panel, layout):
    # Fundo
    if panel.rounded_corners:
        draw_rounded_rect(ctx, layout.x1, layout.y1, layout.w, layout.h, 10 * MM_TO_PT)
        ctx.set_source_rgb(*hex_to_rgb(panel.bg_color))
        ctx.fill_preserve()
        ctx.set_source_rgb(*hex_to_rgb(panel.border_color))
        ctx.set_line_width(panel.border_width * MM_TO_PT)
        ctx.stroke()
    else:
        ctx.set_source_rgb(*hex_to_rgb(panel.bg_color))
        ctx.rectangle(layout.x1, layout.y1, layout.w, layout.h)
        ctx.fill()
        ctx.set_source_rgb(*hex_to_rgb(panel.border_color))
        ctx.set_line_width(panel.border_width * MM_TO_PT)
        ctx.rectangle(layout.x1, layout.y1, layout.w, layout.h)
        ctx.stroke()

    # Título
    title = layout.get_title_params()
    if title:
        ctx.set_source_rgb(*hex_to_rgb(title["bg_color"]))
        ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(title["font_size_pt"])
        tab_w = ctx.text_extents(title["text"])[2] + 2 * title["pad"] + SLOPE_WIDTH
        p1 = (title["x1"], title["y1"])
        p2 = (title["x1"] + ctx.text_extents(title["text"])[2] + 2 * title["pad"], title["y1"])
        p3 = (p2[0] + SLOPE_WIDTH, title["y1"] + title["height"])
        p4 = (title["x1"], title["y1"] + title["height"])
        ctx.move_to(*p1)
        ctx.line_to(*p2)
        ctx.line_to(*p3)
        ctx.line_to(*p4)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(*hex_to_rgb(title["font_color"]))
        fascent, fdescent, fheight, fxadv, fyadv = ctx.font_extents()
        text_y = title["y1"] + (title["height"] - fheight) / 2 + fascent
        ctx.move_to(title["x1"] + title["pad"], text_y)
        ctx.show_text(title["text"])

    # Conteúdo (blocos ou legado)
    if panel.blocks:
        y_cursor = layout.text_area_y1
        for block in panel.blocks:
            if block["type"] == "text":
                y_cursor = _draw_text_block(ctx, block, layout, y_cursor)
            elif block["type"] == "table":
                y_cursor = _draw_table_block(ctx, block, layout, y_cursor)
            elif block["type"] == "subpanel":
                y_cursor = _draw_subpanel_block(ctx, block, layout, y_cursor)
    else:
        # Compatibilidade legada
        if panel.table_enabled:
            _draw_table_block(ctx, _legacy_table_block(panel), layout, layout.text_area_y1)
        elif panel.sub_panels_enabled:
            sp = layout.get_sub_panels_params()
            if sp:
                for i, text in enumerate(sp["texts"]):
                    _draw_subpanel_block(ctx, {"type": "subpanel", "text": text}, layout,
                                         layout.text_area_y1 + i * sp["sub_height"])
        else:
            text_params = layout.get_text_params()
            if text_params["area"][2] > 0 and text_params["area"][3] > 0:
                _draw_legacy_text(ctx, text_params)


def _draw_text_block(ctx, block, layout, y_start):
    spans = block.get("spans", [])
    if not spans:
        return y_start
    alignment = block.get("alignment", layout.panel.alignment)
    x0 = layout.text_area_x1
    max_width = layout.text_width

    # Calcular largura total
    total_width = 0
    for span in spans:
        weight = cairo.FONT_WEIGHT_BOLD if span.get("bold") else cairo.FONT_WEIGHT_NORMAL
        slant = cairo.FONT_SLANT_ITALIC if span.get("italic") else cairo.FONT_SLANT_NORMAL
        size = span.get("size", layout.panel.font_size)
        ctx.select_font_face(layout.panel.font_family, slant, weight)
        ctx.set_font_size(size)
        total_width += ctx.text_extents(span["text"]).width

    if alignment == "centro":
        x = x0 + (max_width - total_width) / 2
    elif alignment == "direita":
        x = x0 + max_width - total_width
    else:
        x = x0

    y = y_start + layout.panel.font_size * 1.2
    for span in spans:
        weight = cairo.FONT_WEIGHT_BOLD if span.get("bold") else cairo.FONT_WEIGHT_NORMAL
        slant = cairo.FONT_SLANT_ITALIC if span.get("italic") else cairo.FONT_SLANT_NORMAL
        size = span.get("size", layout.panel.font_size)
        ctx.select_font_face(layout.panel.font_family, slant, weight)
        ctx.set_font_size(size)
        ctx.set_source_rgb(*hex_to_rgb(span.get("color", layout.panel.text_color)))
        ctx.move_to(x, y)
        ctx.show_text(span["text"])
        x += ctx.text_extents(span["text"]).width

    return y_start + layout.panel.font_size * 1.5


def _draw_table_block(ctx, block, layout, y_start):
    data = block.get("data", [])
    cols = block.get("cols", len(data[0]) if data else 2)
    header = block.get("header", True)
    col_aligns = block.get("col_alignments", ["center"] * cols)
    if not data:
        return y_start
    row_h = layout.panel.font_size * 1.8
    col_w = layout.text_width / cols
    x = layout.text_area_x1
    y = y_start
    ctx.select_font_face(layout.panel.font_family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(layout.panel.font_size)
    for i, row in enumerate(data):
        for j, cell in enumerate(row):
            cell_x = x + j * col_w
            cell_y = y + i * row_h
            if i == 0 and header:
                ctx.set_source_rgb(*hex_to_rgb(layout.panel.border_color))
                ctx.rectangle(cell_x, cell_y, col_w, row_h)
                ctx.fill()
                ctx.set_source_rgb(1, 1, 1)
            else:
                ctx.set_source_rgb(*hex_to_rgb(layout.panel.text_color))
            ext = ctx.text_extents(cell)
            align = col_aligns[j] if j < len(col_aligns) else "center"
            if i == 0 and header and block.get("ignore_header_align", False):
                align = "center"    
            if align == "left":
                text_x = cell_x + 2
            elif align == "right":
                text_x = cell_x + col_w - ext.width - 2
            else:
                text_x = cell_x + (col_w - ext.width) / 2
            text_y = cell_y + (row_h + layout.panel.font_size * 0.8) / 2
            ctx.move_to(text_x, text_y)
            ctx.show_text(cell)
    # Grades
    ctx.set_source_rgb(*hex_to_rgb(layout.panel.border_color))
    ctx.set_line_width(layout.panel.border_width * MM_TO_PT)
    for i in range(len(data) + 1):
        ctx.move_to(x, y + i * row_h)
        ctx.line_to(x + layout.text_width, y + i * row_h)
        ctx.stroke()
    for j in range(cols + 1):
        ctx.move_to(x + j * col_w, y)
        ctx.line_to(x + j * col_w, y + len(data) * row_h)
        ctx.stroke()
    return y_start + len(data) * row_h


def _draw_subpanel_block(ctx, block, layout, y_start):
    spans = block.get("spans", [])
    if not spans:
        text = block.get("text", "")
        if text:
            spans = [{"text": text, "bold": False, "italic": False, "size": layout.panel.font_size}]
        else:
            return y_start
    alignment = block.get("alignment", layout.panel.alignment)
    pad = 5 * MM_TO_PT
    available_width = layout.text_width - 2 * pad
    font_size = layout.panel.font_size
    line_height = font_size * 1.4

    full_text = "".join(s["text"] for s in spans)
    char_width = font_size * 0.52
    max_chars = max(1, int(available_width / char_width))
    wrapped_lines = textwrap.wrap(full_text, width=max_chars, break_long_words=True)
    if not wrapped_lines:
        return y_start
    block_height = len(wrapped_lines) * line_height + 2 * pad
    x = layout.text_area_x1
    y = y_start

    radius = 5 * MM_TO_PT
    draw_rounded_rect(ctx, x, y, layout.text_width, block_height, radius)
    ctx.set_source_rgba(0.95, 0.95, 0.95, 0.5)
    ctx.fill_preserve()
    ctx.set_source_rgb(*hex_to_rgb(layout.panel.border_color))
    ctx.set_line_width(1 * MM_TO_PT)
    ctx.stroke()

    ctx.set_source_rgb(*hex_to_rgb(layout.panel.text_color))
    ctx.select_font_face(layout.panel.font_family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(font_size)
    text_y = y + pad + font_size * 0.8
    for line in wrapped_lines:
        ext = ctx.text_extents(line)
        if alignment == "centro":
            tx = x + (layout.text_width - ext.width) / 2
        elif alignment == "direita":
            tx = x + layout.text_width - ext.width - pad
        else:
            tx = x + pad
        ctx.move_to(tx, text_y)
        ctx.show_text(line)
        text_y += line_height
    return y_start + block_height


def _draw_legacy_text(ctx, text_params):
    ctx.set_source_rgb(*hex_to_rgb(text_params["text_color"]))
    ctx.select_font_face(text_params["font_family"], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(text_params["font_size_pt"])

    x = text_params["area"][0]
    y = text_params["area"][1] + text_params["line_height"]
    parsed = text_params.get("parsed_lines", [])
    for item in parsed:
        if y > text_params["area"][1] + text_params["area"][3]:
            break
        if item['type'] == 'empty':
            y += text_params["line_height"]
            continue
        elif item['type'] == 'bullet':
            ctx.save()
            ctx.set_source_rgb(*hex_to_rgb(text_params["text_color"]))
            ctx.arc(x + text_params["font_size_pt"] * 0.3, y - text_params["font_size_pt"] * 0.35,
                    text_params["font_size_pt"] * 0.2, 0, 2*3.14159)
            ctx.fill()
            ctx.restore()
            ctx.move_to(x + text_params["font_size_pt"] * 0.8, y)
            ctx.show_text(item['text'])
        elif item['type'] == 'numbered':
            num_text = f"{item['number']}."
            ctx.move_to(x, y)
            ctx.show_text(num_text)
            ctx.move_to(x + text_params["font_size_pt"] * 1.2, y)
            ctx.show_text(item['text'])
        else:
            ctx.move_to(x, y)
            ctx.show_text(item['text'])
        y += text_params["line_height"]


def _legacy_table_block(panel):
    return {
        "type": "table",
        "cols": panel.table_col_count,
        "header": panel.table_header,
        "data": panel.table_data
    }


def render_to_png(panels, width_mm, height_mm, bg_color="#FFFFFF"):
    w_pt = width_mm * MM_TO_PT
    h_pt = height_mm * MM_TO_PT
    surf, ctx = surface_for_png(w_pt, h_pt)
    draw_mousepad_bg(ctx, w_pt, h_pt, bg_color)
    for p in panels:
        layout = PanelLayout(p, bg_color)
        draw_panel(ctx, p, layout)
    return surf


def render_to_pdf(panels, filename, width_mm, height_mm, bg_color="#FFFFFF"):
    w_pt = width_mm * MM_TO_PT
    h_pt = height_mm * MM_TO_PT
    surf, ctx = surface_for_pdf(filename, w_pt, h_pt)
    draw_mousepad_bg(ctx, w_pt, h_pt, bg_color)
    for p in panels:
        layout = PanelLayout(p, bg_color)
        draw_panel(ctx, p, layout)
    surf.finish()


def hex_to_rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16)/255.0 for i in (0,2,4))