"""Apenas hit-test (detecção de clique) no canvas."""
class PanelsUIManager:
    def __init__(self, designer):
        self.designer = designer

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