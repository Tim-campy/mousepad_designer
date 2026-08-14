"""Painel de propriedades à direita – versão simplificada."""
import tkinter as tk
from tkinter import ttk, colorchooser
from .icon_loader import load_icon

class CollapsibleFrame(tk.LabelFrame):
    def __init__(self, parent, text="", *args, **kwargs):
        super().__init__(parent, text="", *args, **kwargs)
        self.columnconfigure(0, weight=1)
        self.toggle_btn = tk.Button(self, text="[-]", width=2, command=self._toggle)
        self.toggle_btn.grid(row=0, column=0, sticky='e', padx=2, pady=0)
        self.title_label = tk.Label(self, text=text, font=("Segoe UI", 9, "bold"))
        self.title_label.grid(row=0, column=0, sticky='w', padx=4, pady=0)
        self.interior = tk.Frame(self)
        self.interior.grid(row=1, column=0, sticky='nsew')
        self.is_open = True

    def _toggle(self):
        if self.is_open:
            self.interior.grid_remove()
            self.toggle_btn.config(text="[+]")
        else:
            self.interior.grid()
            self.toggle_btn.config(text="[-]")
        self.is_open = not self.is_open
        self.event_generate("<<CollapseToggle>>")


class PropertyPanel:
    def __init__(self, parent, designer):
        self.designer = designer
        self.frame = tk.Frame(parent, width=320)
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.frame.pack_propagate(False)

        self.canvas = tk.Canvas(self.frame, highlightthickness=0, width=300)
        self.scrollbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=300)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.scrollable_frame.bind("<Configure>", self._update_scrollregion)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

        self.icons = {
            'align_horizontal_left': load_icon('align_horizontal_left', size=24),
            'align_horizontal_right': load_icon('align_horizontal_right', size=24),
            'align_vertical_top': load_icon('align_vertical_top', size=24),
            'align_vertical_bottom': load_icon('align_vertical_bottom', size=24),
            'centralize_horizontal': load_icon('centralize_horizontal', size=24),
            'centralize_vertical': load_icon('centralize_vertical', size=24),
            'distribute_horizontal': load_icon('distribute_horizontal', size=24),
            'distribute_vertical': load_icon('distribute_vertical', size=24),
        }

        self._build_widgets()

    def _bind_mousewheel(self, event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, event):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _update_scrollregion(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _build_widgets(self):
        d = self.designer

        # ── Canvas ──
        canvas_sec = CollapsibleFrame(self.scrollable_frame, text="Canvas")
        canvas_sec.pack(fill=tk.X, padx=5, pady=2)
        tk.Label(canvas_sec.interior, text="Cor de fundo:").grid(row=0, column=0, sticky='w')
        self.canvas_bg_btn = tk.Button(canvas_sec.interior, bg=d.canvas_bg.get(), width=4,
                                       command=self._choose_canvas_bg)
        self.canvas_bg_btn.grid(row=0, column=1, padx=5, sticky='w')
        d.canvas_bg.trace_add('write', lambda *a: self.canvas_bg_btn.config(bg=d.canvas_bg.get()))

        # ── Alinhamento ──
        align_sec = CollapsibleFrame(self.scrollable_frame, text="Alinhar/Distribuir")
        align_sec.pack(fill=tk.X, padx=5, pady=2)
        af = align_sec.interior
        row1 = tk.Frame(af)
        row1.pack(pady=1)
        tk.Button(row1, image=self.icons['align_horizontal_left'], command=d.alignment.left,).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, image=self.icons['align_horizontal_right'], command=d.alignment.right).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, image=self.icons['align_vertical_top'], command=d.alignment.top).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, image=self.icons['align_vertical_bottom'], command=d.alignment.bottom).pack(side=tk.LEFT, padx=1)
        row2 = tk.Frame(af)
        row2.pack(pady=1)
        tk.Button(row2, image=self.icons['centralize_horizontal'], command=d.alignment.center_horizontal).pack(side=tk.LEFT, padx=1)
        tk.Button(row2, image=self.icons['centralize_vertical'], command=d.alignment.center_vertical).pack(side=tk.LEFT, padx=1)
        row3 = tk.Frame(af)
        row3.pack(pady=1)
        tk.Button(row3, image=self.icons['distribute_horizontal'], command=d.alignment.distribute_horizontal).pack(side=tk.LEFT, padx=1)
        tk.Button(row3, image=self.icons['distribute_vertical'], command=d.alignment.distribute_vertical).pack(side=tk.LEFT, padx=1)

        # ── Grade e Guias ──
        grid_sec = CollapsibleFrame(self.scrollable_frame, text="Grade e Guias")
        grid_sec.pack(fill=tk.X, padx=5, pady=2)
        gf = grid_sec.interior
        gg = d.grid_guides
        tk.Checkbutton(gf, text="Mostrar grade", variable=gg.show_grid,
                       command=d.refresh_canvas).grid(row=0, column=0, sticky='w')
        tk.Checkbutton(gf, text="Snap à grade", variable=gg.snap_to_grid).grid(row=1, column=0, sticky='w')
        tk.Label(gf, text="Espaçamento (mm):").grid(row=2, column=0, sticky='w')
        tk.Spinbox(gf, from_=5, to=200, increment=5,
                   textvariable=gg.grid_spacing_mm, width=5,
                   command=d.refresh_canvas).grid(row=2, column=1, sticky='w')
        tk.Checkbutton(gf, text="Mostrar guias", variable=gg.show_guides,
                       command=d.refresh_canvas).grid(row=3, column=0, columnspan=2, sticky='w')
        gbtn_frame = tk.Frame(gf)
        gbtn_frame.grid(row=4, column=0, columnspan=2, pady=2)
        tk.Button(gbtn_frame, text="+ Guia H", command=lambda: gg.add_guide('h')).pack(side=tk.LEFT, padx=2)
        tk.Button(gbtn_frame, text="+ Guia V", command=lambda: gg.add_guide('v')).pack(side=tk.LEFT, padx=2)
        tk.Button(gbtn_frame, text="Limpar", command=gg.clear_guides).pack(side=tk.LEFT, padx=2)

        # ── Botões extras ──
        tk.Button(self.scrollable_frame, text="Abrir Preview", command=d.open_preview,
                  bg="#d9e6f2").pack(fill=tk.X, padx=20, pady=5)
        tk.Button(self.scrollable_frame, text="Novo Painel (Ctrl+N)", command=d.add_panel,
                  bg="#e0e0e0").pack(fill=tk.X, padx=20, pady=5)

    def _choose_canvas_bg(self):
        color = colorchooser.askcolor(color=self.designer.canvas_bg.get())
        if color[1]:
            self.designer.canvas_bg.set(color[1])

    # Métodos de interface mantidos para compatibilidade
    def update_from_panel(self, panel):
        pass

    def clear(self):
        pass

    def apply_to_panel(self, panel):
        pass