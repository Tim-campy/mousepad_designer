import io
import tkinter as tk
from PIL import Image, ImageTk
from tkinter import messagebox, filedialog
from ..models.panel import Panel
from ..canvas.canvas_manager import CanvasManager, MOUSEPAD_WIDTH_MM, MOUSEPAD_HEIGHT_MM, MM_TO_PT
from ..canvas.grid_guides import GridGuidesManager
from ..canvas.panels_ui import PanelsUIManager
from ..ui.property_panel import PropertyPanel
from ..ui.menu_bar import create_menu
from ..ui.preview_window import PreviewWindow
from ..ui.rich_editor import RichEditor
from ..controllers.events_handler import EventsHandler
from ..controllers.selection_manager import SelectionManager
from ..controllers.alignment_manager import AlignmentManager
from ..controllers.history_manager import HistoryManager
from ..controllers.shortcuts import bind_all, bind_canvas
from ..file_io.file_manager import save_to_file, load_from_file
from ..rendering.cairo_renderer import render_to_png, render_to_pdf


class CheatsheetDesigner:
    MOUSEPAD_WIDTH_MM = MOUSEPAD_WIDTH_MM
    MOUSEPAD_HEIGHT_MM = MOUSEPAD_HEIGHT_MM

    def __init__(self, root):
        self.root = root
        self.root.title("Design de Cheatsheet - Mousepad 800x300 mm")
        self.root.geometry("1400x800")

        self.panels = []
        self.canvas_bg = tk.StringVar(value="#FFFFFF")
        self.current_file = None

        # Gerenciadores
        self.canvas_manager = CanvasManager(self)
        self.grid_guides = GridGuidesManager(self)
        self.panels_ui = PanelsUIManager(self)
        self.resize_margin = 12
        self.selection = SelectionManager(self)
        self.alignment = AlignmentManager(self)
        self.history = HistoryManager(self)
        self.preview_window = PreviewWindow(self)

        # Controle de atualização do fundo
        self._needs_redraw = True
        self.bg_image_id = None   # será criado em _build_canvas_area
        self._bg_photo = None

        self._build_ui()
        self._bind_shortcuts()

        # Exemplo inicial
        self.add_panel(mm_x=50, mm_y=50, mm_w=200, mm_h=100,
                       text="Dicas rápidas:\nCtrl+C - Copiar\nCtrl+V - Colar")
        self.history.push()

    # ────── Construção da interface ──────
    def _build_ui(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self._build_canvas_area()
        self._build_properties_panel()
        create_menu(self.root, self)

    def _build_canvas_area(self):
        left_frame = tk.Frame(self.main_frame, bd=2, relief=tk.SUNKEN)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(left_frame, width=800, height=600,
                                bg='#f0f0f0', bd=0, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")

        # Criar imagem de fundo (inicialmente vazia)
        self.bg_image_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=None)

        h_scroll = tk.Scrollbar(left_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        h_scroll.grid(row=1, column=0, sticky="ew")
        v_scroll = tk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        v_scroll.grid(row=0, column=1, sticky="ns")
        self.canvas.config(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        self.canvas_manager.update_scrollregion(self.canvas)
        left_frame.grid_rowconfigure(0, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        self.zoom_label = tk.Label(left_frame, text="100%", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.zoom_label.grid(row=2, column=0, columnspan=2, sticky="ew")

        self.canvas.bind("<MouseWheel>", lambda e: self.canvas_manager.on_mousewheel(e, self.canvas))
        self.canvas.bind("<Control-MouseWheel>", lambda e: self.canvas_manager.on_zoom(e, self.canvas))

        self.events = EventsHandler(self)
        self.canvas.bind("<Button-1>", self.events.on_click)
        self.canvas.bind("<B1-Motion>", self.events.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.events.on_release)
        self.canvas.bind("<Motion>", self.events.on_mouse_move)
        self.canvas.bind("<Button-3>", self.events.on_right_click)

    def _build_properties_panel(self):
        right_frame = tk.Frame(self.main_frame, width=320, bd=2, relief=tk.GROOVE)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5,0))
        right_frame.pack_propagate(False)
        tk.Label(right_frame, text="Propriedades", font=("Segoe UI", 10, "bold")).pack(pady=(5,0))
        self.property_panel = PropertyPanel(right_frame, self)

    # ────── Atalhos ──────
    def _bind_shortcuts(self):
        bind_all(self.root, self)
        bind_canvas(self.canvas, self)

    # ────── Redraw do fundo e overlays ──────
    def invalidate_background(self):
        self._needs_redraw = True

    def refresh_canvas(self):
        """Redesenha tudo: fundo (se necessário), overlays, grade e guias."""
        if self._needs_redraw:
            self._update_background()
            self._needs_redraw = False

        # Limpa apenas elementos que são redesenhados
        self.canvas.delete("overlay")
        self._draw_selection_overlay()

        self.canvas.delete("grid", "guide")
        self.grid_guides.draw_grid(self.canvas)
        self.grid_guides.draw_guides(self.canvas)

    def _update_background(self):
        """Renderiza o design com Cairo e exibe como fundo do canvas, na escala correta."""

        surf = render_to_png(self.panels, self.MOUSEPAD_WIDTH_MM, self.MOUSEPAD_HEIGHT_MM,
                            self.canvas_bg.get())
        buf = io.BytesIO()
        surf.write_to_png(buf)
        buf.seek(0)
        pil_img = Image.open(buf)

        # Converte pontos -> pixels do canvas (considerando SCALE e zoom)
        zoom = self.zoom_level
        scale_factor = self.canvas_manager.SCALE * zoom / MM_TO_PT
        w = int(pil_img.width * scale_factor)
        h = int(pil_img.height * scale_factor)

        if w > 0 and h > 0:
            pil_img = pil_img.resize((w, h), Image.LANCZOS)
            self._bg_photo = ImageTk.PhotoImage(pil_img)
            self.canvas.itemconfig(self.bg_image_id, image=self._bg_photo)
            self.canvas.config(scrollregion=(0, 0, w, h))
        else:
            self.canvas.itemconfig(self.bg_image_id, image=None)

    def _draw_selection_overlay(self):
        """Desenha bordas azuis e alça de redimensionamento."""
        for p in self.selection.selected:
            x1 = self.mm_to_px(p.mm_x)
            y1 = self.mm_to_px(p.mm_y)
            x2 = self.mm_to_px(p.mm_x + p.mm_w)
            y2 = self.mm_to_px(p.mm_y + p.mm_h)
            self.canvas.create_rectangle(x1, y1, x2, y2, outline="blue", width=3, tags="overlay")
            r = 6
            self.canvas.create_rectangle(x2 - r, y2 - r, x2 + r, y2 + r, fill="blue", tags="overlay")

    # ────── Métodos de ação (todos chamam invalidate_background) ──────
    def add_panel(self, mm_x=None, mm_y=None, mm_w=100, mm_h=60, text="Novo"):
        if mm_x is None:
            mm_x = 100 + len(self.panels)*20
            mm_y = 100 + len(self.panels)*20
        if self.grid_guides.snap_to_grid.get():
            mm_x = self.grid_guides.snap(mm_x)
            mm_y = self.grid_guides.snap(mm_y)
        panel = Panel(mm_x, mm_y, mm_w, mm_h, text)
        self.panels.append(panel)
        self.selection.select(panel)
        self.invalidate_background()
        self.refresh_canvas()
        self.update_preview()
        self.history.push()

    def delete_selected(self):
        for p in self.selection.selected:
            self.panels.remove(p)
        self.selection.deselect_all()
        self.invalidate_background()
        self.refresh_canvas()
        self.update_preview()
        self.history.push()

    def duplicate_selected(self):
        if len(self.selection.selected) != 1:
            messagebox.showinfo("Duplicar", "Selecione um único painel.")
            return
        orig = self.selection.selected[0]
        new_p = Panel(orig.mm_x + 10, orig.mm_y + 10, orig.mm_w, orig.mm_h, orig.text)
        new_p.title = orig.title
        new_p.font_family = orig.font_family
        new_p.font_size = orig.font_size
        new_p.text_color = orig.text_color
        new_p.bg_color = orig.bg_color
        new_p.border_color = orig.border_color
        new_p.border_width = orig.border_width
        new_p.alignment = orig.alignment
        new_p.padding = orig.padding
        new_p.padding_v = orig.padding_v
        self.panels.append(new_p)
        self.selection.deselect_all()
        self.selection.selected.append(new_p)
        self.invalidate_background()
        self.refresh_canvas()
        self.property_panel.update_from_panel(new_p)
        self.update_preview()
        self.history.push()

    def move_selected(self, dx_mm, dy_mm):
        p = self.selection.single
        if not p:
            return
        p.mm_x = max(0, min(MOUSEPAD_WIDTH_MM - p.mm_w, p.mm_x + dx_mm))
        p.mm_y = max(0, min(MOUSEPAD_HEIGHT_MM - p.mm_h, p.mm_y + dy_mm))
        self.invalidate_background()
        self.refresh_canvas()
        self.property_panel.update_from_panel(p)
        self.update_preview()
        self.history.push()

    def on_text_change(self, event=None):
        if self.selection.single:
            self.property_panel.apply_to_panel(self.selection.single)
            self.invalidate_background()
            self.refresh_canvas()
            self.update_preview()
            self.history.push()

    def on_property_change(self, event=None):
        if self.selection.single:
            self.property_panel.apply_to_panel(self.selection.single)
            self.invalidate_background()
            self.refresh_canvas()
            self.update_preview()
            self.history.push()

    # ────── Alinhamento, histórico, etc. (delegam e invalidam) ──────
    def select_all(self):
        self.selection.select_all()
        self.refresh_canvas()

    def deselect_all(self):
        self.selection.deselect_all()
        self.refresh_canvas()

    def undo(self):
        self.history.undo()
        self.invalidate_background()
        self.refresh_canvas()
        self.update_preview()

    def redo(self):
        self.history.redo()
        self.invalidate_background()
        self.refresh_canvas()
        self.update_preview()

    def new_project(self):
        if self.panels and messagebox.askyesno("Novo Projeto", "Salvar antes de continuar?"):
            self.save_project()
        self.panels.clear()
        self.selection.deselect_all()
        self.grid_guides.guides.clear()
        self.history = HistoryManager(self)
        self.current_file = None
        self.root.title("Design de Cheatsheet - Novo projeto")
        self.invalidate_background()
        self.refresh_canvas()
        self.update_preview()
        self.property_panel.clear()
        self.history.push()

    def save_project(self):
        filename = filedialog.asksaveasfilename(defaultextension=".mouse",
                                                filetypes=[("Mousepad Design", "*.mouse")])
        if not filename:
            return
        grid_settings = {
            "show_grid": self.grid_guides.show_grid.get(),
            "snap_to_grid": self.grid_guides.snap_to_grid.get(),
            "grid_spacing_mm": self.grid_guides.grid_spacing_mm.get(),
            "show_guides": self.grid_guides.show_guides.get(),
            "canvas_bg": self.canvas_bg.get()
        }
        try:
            save_to_file(filename, self.panels, self.grid_guides.guides, grid_settings)
            self.current_file = filename
            self.root.title(f"Design de Cheatsheet - {filename}")
            messagebox.showinfo("Salvo", "Projeto salvo.")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))

    def load_project(self):
        filename = filedialog.askopenfilename(filetypes=[("Mousepad Design", "*.mouse")])
        if not filename:
            return
        default_grid = {"show_grid": True, "snap_to_grid": True, "grid_spacing_mm": 50.0,
                        "show_guides": True, "canvas_bg": "#FFFFFF"}
        try:
            panels, guides, grid_settings, canvas_bg = load_from_file(filename)
            if not isinstance(grid_settings, dict):
                grid_settings = default_grid
        except Exception as e:
            messagebox.showerror("Erro ao ler arquivo", str(e))
            return
        self.panels = panels
        self.grid_guides.guides = guides
        self.grid_guides.show_grid.set(grid_settings.get("show_grid", True))
        self.grid_guides.snap_to_grid.set(grid_settings.get("snap_to_grid", True))
        self.grid_guides.grid_spacing_mm.set(grid_settings.get("grid_spacing_mm", 50.0))
        self.grid_guides.show_guides.set(grid_settings.get("show_guides", True))
        self.canvas_bg.set(grid_settings.get("canvas_bg", "#FFFFFF"))
        self.selection.deselect_all()
        self.invalidate_background()
        self.refresh_canvas()
        self.current_file = filename
        self.root.title(f"Design de Cheatsheet - {filename}")
        self.history.push()
        self.update_preview()
        messagebox.showinfo("Carregado", "Projeto carregado.")

    def open_rich_editor(self, panel):
        def on_close():
            self.invalidate_background()
            self.refresh_canvas()
            self.update_preview()
            self.history.push()
        RichEditor(self.root, panel, on_close)

    # ────── Preview e exportações ──────
    def update_preview(self):
        self.preview_window.update_if_open()

    def open_preview(self):
        self.preview_window.open()

    def export_png(self):
        filename = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if not filename:
            return
        try:
            surf = render_to_png(self.panels, self.MOUSEPAD_WIDTH_MM, self.MOUSEPAD_HEIGHT_MM, self.canvas_bg.get())
            surf.write_to_png(filename)
            messagebox.showinfo("Sucesso", "PNG salvo.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def export_pdf(self):
        filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if not filename:
            return
        try:
            render_to_pdf(self.panels, filename, self.MOUSEPAD_WIDTH_MM, self.MOUSEPAD_HEIGHT_MM, self.canvas_bg.get())
            messagebox.showinfo("Sucesso", "PDF exportado.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    # ────── Propriedades delegadas ──────
    @property
    def selected_panel(self):
        return self.selection.single

    @property
    def selected_panels(self):
        return self.selection.selected

    @property
    def zoom_level(self):
        return self.canvas_manager.zoom_level

    def mm_to_px(self, mm_val):
        return self.canvas_manager.mm_to_px(mm_val)

    def px_to_mm(self, px_val, zoom=None):
        return self.canvas_manager.px_to_mm(px_val, zoom)