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

def draw_panel(ctx, panel, layout):
    # Fundo
    ctx.set_source_rgb(*hex_to_rgb(panel.bg_color))
    ctx.rectangle(layout.x1, layout.y1, layout.w, layout.h)
    ctx.fill()

    # Borda
    ctx.set_source_rgb(*hex_to_rgb(panel.border_color))
    ctx.set_line_width(panel.border_width * MM_TO_PT)
    ctx.rectangle(layout.x1, layout.y1, layout.w, layout.h)
    ctx.stroke()

    # Título (aba estilizada)
    title = layout.get_title_params()
    if title:
        # Configura a fonte
        ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(title["font_size_pt"])

        # Mede a largura real do texto
        text_ext = ctx.text_extents(title["text"])
        text_w = text_ext.width

        # Dimensões da aba
        pad = title["pad"]
        tab_h = title["height"]
        x1 = title["x1"]
        y1 = title["y1"]

        # Polígono da aba (com chanfro direito)
        p1 = (x1, y1)                                          # canto superior esquerdo
        p2 = (x1 + text_w + 2 * pad, y1)                       # canto superior direito (fim do texto)
        p3 = (x1 + text_w + 2 * pad + SLOPE_WIDTH, y1 + tab_h) # canto inferior direito estendido
        p4 = (x1, y1 + tab_h)                                  # canto inferior esquerdo

        ctx.set_source_rgb(*hex_to_rgb(title["bg_color"]))
        ctx.move_to(*p1)
        ctx.line_to(*p2)
        ctx.line_to(*p3)
        ctx.line_to(*p4)
        ctx.close_path()
        ctx.fill()

        # Texto do título (centralizado verticalmente)
        ctx.set_source_rgb(*hex_to_rgb(title["font_color"]))
        fascent, fdescent, fheight, fxadv, fyadv = ctx.font_extents()
        text_y = y1 + (tab_h - fheight) / 2 + fascent
        ctx.move_to(x1 + pad, text_y)
        ctx.show_text(title["text"])

    # Texto principal
    text_params = layout.get_text_params()
    if text_params["area"][2] > 0 and text_params["area"][3] > 0:
        ctx.set_source_rgb(*hex_to_rgb(text_params["text_color"]))
        ctx.select_font_face(text_params["font_family"], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(text_params["font_size_pt"])

        x = text_params["area"][0]
        y = text_params["area"][1] + text_params["line_height"]
        for line in text_params["wrap_lines"]:
            if y > text_params["area"][1] + text_params["area"][3]:
                break
            ext = ctx.text_extents(line)
            if text_params["alignment"] == "centro":
                tx = x + (text_params["area"][2] - ext.width) / 2
            elif text_params["alignment"] == "direita":
                tx = x + text_params["area"][2] - ext.width
            else:
                tx = x
            ctx.move_to(tx, y)
            ctx.show_text(line)
            y += text_params["line_height"]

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