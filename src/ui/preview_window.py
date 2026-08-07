"""Janela de preview separada usando Cairo."""
import tkinter as tk
from PIL import Image, ImageTk
import io
from ..rendering.cairo_renderer import render_to_png

class PreviewWindow:
    def __init__(self, designer):
        self.designer = designer
        self.window = None
        self.label = None

    def open(self):
        if self.window is None or not self.window.winfo_exists():
            self.window = tk.Toplevel(self.designer.root)
            self.window.title("Preview do Mousepad")
            self.window.geometry("1200x700")
            self.label = tk.Label(self.window)
            self.label.pack(fill=tk.BOTH, expand=True)
            self._update()
            self.window.protocol("WM_DELETE_WINDOW", self._close)
        else:
            self.window.deiconify()
            self.window.lift()
            self._update()

    def _close(self):
        if self.window:
            self.window.withdraw()

    def update_if_open(self):
        if self.window and self.window.winfo_exists():
            self._update()

    def _update(self):
        surf = render_to_png(self.designer.panels,
                             self.designer.MOUSEPAD_WIDTH_MM,
                             self.designer.MOUSEPAD_HEIGHT_MM,
                             self.designer.canvas_bg.get())
        buf = io.BytesIO()
        surf.write_to_png(buf)
        buf.seek(0)
        pil_img = Image.open(buf)
        max_w, max_h = 1200, 700
        w_percent = min(max_w / pil_img.width, max_h / pil_img.height)
        new_w = int(pil_img.width * w_percent)
        new_h = int(pil_img.height * w_percent)
        pil_img = pil_img.resize((new_w, new_h), Image.LANCZOS)
        self._photo = ImageTk.PhotoImage(pil_img)
        if self.label:
            self.label.config(image=self._photo)