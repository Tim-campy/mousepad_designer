"""Desenho simplificado dos painéis no canvas Tkinter (apenas para edição)."""
import tkinter as tk

class PanelsUIManager:
    def __init__(self, designer):
        self.designer = designer

    def draw_panel(self, panel):
        canvas = self.designer.canvas
        mm_to_px = self.designer.mm_to_px
        x1, y1 = mm_to_px(panel.mm_x), mm_to_px(panel.mm_y)
        x2, y2 = mm_to_px(panel.mm_x + panel.mm_w), mm_to_px(panel.mm_y + panel.mm_h)

        outline_color = "blue" if panel in self.designer.selection.selected else panel.border_color
        canvas.create_rectangle(x1, y1, x2, y2, fill=panel.bg_color,
                                outline=outline_color, width=2)
        # Mostra apenas a primeira linha do texto como referência
        first_line = panel.text.split('\n')[0][:30]
        canvas.create_text((x1+x2)//2, (y1+y2)//2, text=first_line,
                           fill=panel.text_color, font=("Helvetica", 10))

    def find_panel_at(self, x_canvas, y_canvas):
        for p in reversed(self.designer.panels):
            mm_to_px = self.designer.mm_to_px
            x1 = mm_to_px(p.mm_x)
            y1 = mm_to_px(p.mm_y)
            x2 = mm_to_px(p.mm_x + p.mm_w)
            y2 = mm_to_px(p.mm_y + p.mm_h)
            if x1 <= x_canvas <= x2 and y1 <= y_canvas <= y2:
                margin = self.designer.resize_margin
                if (x2 - x_canvas) < margin and (y2 - y_canvas) < margin:
                    return p, "resize"
                else:
                    return p, "move"
        return None, None