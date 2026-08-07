"""Gerencia grade, guias e snap."""
import tkinter as tk
from tkinter import messagebox, simpledialog
from .canvas_manager import MOUSEPAD_WIDTH_MM, MOUSEPAD_HEIGHT_MM

class GridGuidesManager:
    def __init__(self, designer):
        self.designer = designer
        self.guides = []

        self.show_grid = tk.BooleanVar(value=True)
        self.snap_to_grid = tk.BooleanVar(value=True)
        self.grid_spacing_mm = tk.DoubleVar(value=50.0)
        self.show_guides = tk.BooleanVar(value=True)

    def snap(self, value_mm):
        if not self.snap_to_grid.get():
            return value_mm
        spacing = self.grid_spacing_mm.get()
        if spacing <= 0:
            return value_mm
        return round(value_mm / spacing) * spacing

    def draw_grid(self, canvas):
        if not self.show_grid.get():
            return
        spacing_mm = self.grid_spacing_mm.get()
        if spacing_mm <= 0:
            return
        mm_to_px = self.designer.mm_to_px

        mm = 0
        while mm <= MOUSEPAD_WIDTH_MM:
            x = mm_to_px(mm)
            canvas.create_line(x, 0, x, mm_to_px(MOUSEPAD_HEIGHT_MM),
                               fill="#999999", tags="grid")
            mm += spacing_mm

        mm = 0
        while mm <= MOUSEPAD_HEIGHT_MM:
            y = mm_to_px(mm)
            canvas.create_line(0, y, mm_to_px(MOUSEPAD_WIDTH_MM), y,
                               fill="#d0d0d0", tags="grid")
            mm += spacing_mm

    def draw_guides(self, canvas):
        if not self.show_guides.get():
            return
        mm_to_px = self.designer.mm_to_px

        for g in self.guides:
            pos_px = mm_to_px(g['pos_mm'])
            if g['orientation'] == 'v':
                canvas.create_line(pos_px, 0, pos_px, mm_to_px(MOUSEPAD_HEIGHT_MM),
                                   fill="cyan", width=3, tags="guide")
            else:
                canvas.create_line(0, pos_px, mm_to_px(MOUSEPAD_WIDTH_MM), pos_px,
                                   fill="cyan", width=3, tags="guide")

    def add_guide(self, orientation):
        max_mm = MOUSEPAD_WIDTH_MM if orientation == 'v' else MOUSEPAD_HEIGHT_MM
        pos_str = simpledialog.askstring("Nova Guia", f"Posição em mm (0-{max_mm}):")
        if not pos_str:
            return
        try:
            pos = float(pos_str)
            pos = max(0, min(max_mm, pos))
            self.guides.append({'orientation': orientation, 'pos_mm': pos})
            self.designer.refresh_canvas()
        except ValueError:
            messagebox.showerror("Erro", "Valor inválido.")

    def clear_guides(self):
        self.guides.clear()
        self.designer.refresh_canvas()

    def find_guide_at(self, x_canvas, y_canvas):
        if not self.show_guides.get():
            return None
        px_to_mm = self.designer.px_to_mm
        hit_tolerance_mm = 2.0

        for i, g in enumerate(self.guides):
            if g['orientation'] == 'v':
                dist = abs(px_to_mm(x_canvas) - g['pos_mm'])
            else:
                dist = abs(px_to_mm(y_canvas) - g['pos_mm'])
            if dist < hit_tolerance_mm:
                return i
        return None