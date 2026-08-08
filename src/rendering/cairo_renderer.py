"""Renderizador unificado usando Cairo (pycairo)."""
import cairo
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

    # Título (mantido igual)
    title = layout.get_title_params()
    if title:
        ctx.set_source_rgb(*hex_to_rgb(title["bg_color"]))
        ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(title["font_size_pt"])
        tab_w = ctx.text_extents(title["text"])[2] + 2 * title["pad"] + SLOPE_WIDTH
        # Polígono da aba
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
        # Texto do título
        ctx.set_source_rgb(*hex_to_rgb(title["font_color"]))
        fascent, fdescent, fheight, fxadv, fyadv = ctx.font_extents()
        text_y = title["y1"] + (title["height"] - fheight) / 2 + fascent
        ctx.move_to(title["x1"] + title["pad"], text_y)
        ctx.show_text(title["text"])

    # Conteúdo
    if panel.blocks:
        # Novo sistema de blocos
        y_cursor = layout.text_area_y1
        for block in panel.blocks:
            if block["type"] == "text":
                y_cursor = _draw_text_block(ctx, block, layout, y_cursor)
            elif block["type"] == "table":
                y_cursor = _draw_table_block(ctx, block, layout, y_cursor)
            elif block["type"] == "subpanel":
                y_cursor = _draw_subpanel_block(ctx, block, layout, y_cursor)
    else:
        # Compatibilidade com modo legado (tabela antiga, sub‑painéis antigos, texto simples)
        if panel.table_enabled:
            _draw_table_block(ctx, _legacy_table_block(panel), layout, layout.text_area_y1)
        elif panel.sub_panels_enabled:
            # sub‑painéis antigos
            sp = layout.get_sub_panels_params()
            if sp:
                for i, text in enumerate(sp["texts"]):
                    _draw_subpanel_block(ctx, {"type": "subpanel", "text": text}, layout,
                                         layout.text_area_y1 + i * sp["sub_height"])
        else:
            # Texto normal (antigo)
            text_params = layout.get_text_params()
            if text_params["area"][2] > 0 and text_params["area"][3] > 0:
                _draw_legacy_text(ctx, text_params)

def _draw_text_block(ctx, block, layout, y_start):
    """Desenha um bloco de texto formatado (uma linha por bloco)."""
    spans = block.get("spans", [])
    if not spans:
        return y_start
    x = layout.text_area_x1
    y = y_start + layout.panel.font_size * 1.2  # baseline
    for span in spans:
        weight = cairo.FONT_WEIGHT_BOLD if span.get("bold") else cairo.FONT_WEIGHT_NORMAL
        slant = cairo.FONT_SLANT_ITALIC if span.get("italic") else cairo.FONT_SLANT_NORMAL
        size = span.get("size", layout.panel.font_size)
        ctx.select_font_face(layout.panel.font_family, slant, weight)
        ctx.set_font_size(size)
        ctx.set_source_rgb(*hex_to_rgb(span.get("color", layout.panel.text_color)))
        text = span["text"]
        # Quebra de linha forçada? O editor já coloca \n em novo bloco, então não deve ocorrer aqui.
        ctx.move_to(x, y)
        ctx.show_text(text)
        x += ctx.text_extents(text).width
    return y_start + layout.panel.font_size * 1.5

def _draw_table_block(ctx, block, layout, y_start):
    """Desenha uma tabela."""
    data = block.get("data", [])
    cols = block.get("cols", len(data[0]) if data else 2)
    header = block.get("header", True)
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
    """Desenha um subpainel (faixa horizontal)."""
    text = block.get("text", "")
    sub_h = layout.panel.font_size * 2.5   # altura fixa simples
    x = layout.text_area_x1
    y = y_start
    # Fundo levemente diferente
    ctx.set_source_rgba(0.95, 0.95, 0.95, 0.3)
    ctx.rectangle(x, y, layout.text_width, sub_h)
    ctx.fill()
    # Texto centralizado
    ctx.set_source_rgb(*hex_to_rgb(layout.panel.text_color))
    ctx.select_font_face(layout.panel.font_family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(layout.panel.font_size)
    ext = ctx.text_extents(text)
    text_x = x + (layout.text_width - ext.width) / 2
    text_y = y + (sub_h + layout.panel.font_size * 0.8) / 2
    ctx.move_to(text_x, text_y)
    ctx.show_text(text)
    # Borda inferior
    ctx.set_source_rgb(*hex_to_rgb(layout.panel.border_color))
    ctx.set_line_width(layout.panel.border_width * MM_TO_PT)
    ctx.move_to(x, y + sub_h)
    ctx.line_to(x + layout.text_width, y + sub_h)
    ctx.stroke()
    return y_start + sub_h

def _draw_legacy_text(ctx, text_params):
    """Texto simples antigo (com bullets, etc.)."""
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
    """Converte dados da tabela antiga para o formato de bloco."""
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