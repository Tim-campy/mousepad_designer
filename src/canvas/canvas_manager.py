"""Gerencia zoom, scroll e desenho base do canvas Tkinter."""
import tkinter as tk
from ..rendering.render_engine import MM_TO_PT

MOUSEPAD_WIDTH_MM = 800
MOUSEPAD_HEIGHT_MM = 300
BASE_CANVAS_WIDTH = 2400
BASE_CANVAS_HEIGHT = 900
SCALE = BASE_CANVAS_WIDTH / MOUSEPAD_WIDTH_MM   # 3 px/mm

class CanvasManager:
    def __init__(self, designer):
        self.designer = designer
        self.zoom_level = 1.0
        self.zoom_step = 0.1
        self.SCALE = SCALE

    def mm_to_px(self, mm_val):
        return mm_val * SCALE * self.zoom_level

    def px_to_mm(self, px_val, zoom=None):
        if zoom is None:
            zoom = self.zoom_level
        return px_val / (SCALE * zoom)

    def update_scrollregion(self, canvas):
        w = BASE_CANVAS_WIDTH * self.zoom_level
        h = BASE_CANVAS_HEIGHT * self.zoom_level
        canvas.config(scrollregion=(0, 0, w, h))

    def on_mousewheel(self, event, canvas):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def on_zoom(self, event, canvas):
        old_zoom = self.zoom_level
        if event.delta > 0:
            new_zoom = min(3.0, self.zoom_level + self.zoom_step)
        else:
            new_zoom = max(0.3, self.zoom_level - self.zoom_step)
        if new_zoom == old_zoom:
            return

        x = canvas.canvasx(event.x)
        y = canvas.canvasy(event.y)
        mm_x = self.px_to_mm(x, old_zoom)
        mm_y = self.px_to_mm(y, old_zoom)

        self.zoom_level = new_zoom
        self.update_scrollregion(canvas)
        self.designer.refresh_canvas()
        self.designer.invalidate_background()

        new_x = self.mm_to_px(mm_x)
        new_y = self.mm_to_px(mm_y)
        total_w = BASE_CANVAS_WIDTH * self.zoom_level
        total_h = BASE_CANVAS_HEIGHT * self.zoom_level
        if total_w > 0:
            canvas.xview_moveto((new_x - event.x) / total_w)
        if total_h > 0:
            canvas.yview_moveto((new_y - event.y) / total_h)

        self.designer.zoom_label.config(text=f"{int(self.zoom_level*100)}%")

    def draw_mousepad_outline(self, canvas, bg_color="#FFFFFF"):
        w = self.mm_to_px(MOUSEPAD_WIDTH_MM)
        h = self.mm_to_px(MOUSEPAD_HEIGHT_MM)
        canvas.create_rectangle(0, 0, w, h, fill=bg_color, outline="", tags="mousepad_bg")
        canvas.create_rectangle(0, 0, w, h, outline="#888888", width=4, dash=(10,5))