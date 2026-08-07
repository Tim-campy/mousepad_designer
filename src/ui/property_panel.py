"""Painel de propriedades à direita – com Canvas, Painel, Alinhamento, Grade/Guias."""
import tkinter as tk
from tkinter import ttk, colorchooser

class CollapsibleFrame(tk.LabelFrame):
    """Seção que pode ser expandida/recolhida."""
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
        # Atualiza o scrollregion do canvas pai
        self.event_generate("<<CollapseToggle>>")


class PropertyPanel:
    def __init__(self, parent, designer):
        self.designer = designer
        self.frame = tk.Frame(parent, width=320)
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.frame.pack_propagate(False)

        # Canvas com scrollbar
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

        # ── Painel ──
        panel_sec = CollapsibleFrame(self.scrollable_frame, text="Painel")
        panel_sec.pack(fill=tk.X, padx=5, pady=2)
        f = panel_sec.interior

        # Título
        tk.Label(f, text="Título:").grid(row=0, column=0, sticky='w')
        self.title_var = tk.StringVar()
        self.title_entry = tk.Entry(f, textvariable=self.title_var, width=20)
        self.title_entry.grid(row=0, column=1, pady=2, sticky='ew')
        self.title_entry.bind("<KeyRelease>", self._on_title_change)

        # Texto
        tk.Label(f, text="Texto:").grid(row=1, column=0, sticky='nw')
        self.text_widget = tk.Text(f, width=30, height=4, wrap=tk.WORD)
        self.text_widget.grid(row=2, column=0, columnspan=2, pady=2, sticky='ew')
        self.text_widget.bind("<KeyRelease>", d.on_text_change)

        # Fonte e tamanho
        tk.Label(f, text="Fonte:").grid(row=3, column=0, sticky='w')
        self.font_family_var = tk.StringVar(value="Helvetica")
        fonts = ["Helvetica", "Courier", "Times-Roman", "Symbol", "ZapfDingbats"]
        self.font_combo = ttk.Combobox(f, textvariable=self.font_family_var,
                                       values=fonts, state="readonly", width=18)
        self.font_combo.grid(row=3, column=1, pady=2, sticky='ew')
        self.font_combo.bind("<<ComboboxSelected>>", d.on_property_change)

        tk.Label(f, text="Tam. (pt):").grid(row=4, column=0, sticky='w')
        self.font_size_var = tk.IntVar(value=12)
        tk.Spinbox(f, from_=6, to=72, textvariable=self.font_size_var, width=5,
                   command=d.on_property_change).grid(row=4, column=1, sticky='w', pady=2)

        # Cores
        colors_frame = tk.Frame(f)
        colors_frame.grid(row=5, column=0, columnspan=2, pady=5, sticky='ew')
        tk.Label(colors_frame, text="Txt:").grid(row=0, column=0, sticky='w')
        self.text_color_var = tk.StringVar(value="#000000")
        self.text_color_btn = tk.Button(colors_frame, bg="#000000", width=3,
                                        command=lambda: self._choose_color('text'))
        self.text_color_btn.grid(row=0, column=1, padx=1)
        tk.Label(colors_frame, text="Fd:").grid(row=0, column=2, sticky='w', padx=(5,0))
        self.bg_color_var = tk.StringVar(value="#FFFFFF")
        self.bg_color_btn = tk.Button(colors_frame, bg="#FFFFFF", width=3,
                                      command=lambda: self._choose_color('bg'))
        self.bg_color_btn.grid(row=0, column=3, padx=1)
        tk.Label(colors_frame, text="Bd:").grid(row=0, column=4, sticky='w', padx=(5,0))
        self.border_color_var = tk.StringVar(value="#000000")
        self.border_color_btn = tk.Button(colors_frame, bg="#000000", width=3,
                                          command=lambda: self._choose_color('border'))
        self.border_color_btn.grid(row=0, column=5, padx=1)

        # Borda, alinhamento, paddings
        tk.Label(f, text="Larg. borda (mm):").grid(row=6, column=0, sticky='w')
        self.border_width_var = tk.DoubleVar(value=1.0)
        tk.Spinbox(f, from_=0, to=10, increment=0.5, textvariable=self.border_width_var,
                   width=5, command=d.on_property_change).grid(row=6, column=1, sticky='w', pady=2)

        tk.Label(f, text="Alinhamento:").grid(row=7, column=0, sticky='w')
        self.align_var = tk.StringVar(value="esquerda")
        ttk.Combobox(f, textvariable=self.align_var,
                     values=["esquerda", "centro", "direita"],
                     state="readonly", width=18).grid(row=7, column=1, pady=2, sticky='ew')

        tk.Label(f, text="Pad. horiz. (mm):").grid(row=8, column=0, sticky='w')
        self.padding_h_var = tk.DoubleVar(value=3.0)
        tk.Spinbox(f, from_=0, to=20, increment=1, textvariable=self.padding_h_var,
                   width=5, command=d.on_property_change).grid(row=8, column=1, sticky='w', pady=2)

        tk.Label(f, text="Pad. vert. (mm):").grid(row=9, column=0, sticky='w')
        self.padding_v_var = tk.DoubleVar(value=3.0)
        tk.Spinbox(f, from_=0, to=20, increment=1, textvariable=self.padding_v_var,
                   width=5, command=d.on_property_change).grid(row=9, column=1, sticky='w', pady=2)

        f.columnconfigure(1, weight=1)

        # ── Alinhamento ──
        align_sec = CollapsibleFrame(self.scrollable_frame, text="Alinhar/Distribuir")
        align_sec.pack(fill=tk.X, padx=5, pady=2)
        af = align_sec.interior
        row1 = tk.Frame(af)
        row1.pack(pady=1)
        tk.Button(row1, text="Esq.", command=d.alignment.left, width=5).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, text="Dir.", command=d.alignment.right, width=5).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, text="Topo", command=d.alignment.top, width=5).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, text="Base", command=d.alignment.bottom, width=5).pack(side=tk.LEFT, padx=1)
        row2 = tk.Frame(af)
        row2.pack(pady=1)
        tk.Button(row2, text="Cent.H", command=d.alignment.center_horizontal, width=6).pack(side=tk.LEFT, padx=1)
        tk.Button(row2, text="Cent.V", command=d.alignment.center_vertical, width=6).pack(side=tk.LEFT, padx=1)
        row3 = tk.Frame(af)
        row3.pack(pady=1)
        tk.Button(row3, text="Dist.H", command=d.alignment.distribute_horizontal, width=6).pack(side=tk.LEFT, padx=1)
        tk.Button(row3, text="Dist.V", command=d.alignment.distribute_vertical, width=6).pack(side=tk.LEFT, padx=1)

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

        self._update_scrollregion()

    # Callbacks de cores (mantidos)
    def _choose_color(self, target):
        if target == 'text':
            var, btn = self.text_color_var, self.text_color_btn
        elif target == 'bg':
            var, btn = self.bg_color_var, self.bg_color_btn
        else:
            var, btn = self.border_color_var, self.border_color_btn
        color = colorchooser.askcolor(color=var.get())
        if color[1]:
            var.set(color[1])
            btn.config(bg=color[1])
            self.designer.on_property_change()

    def _choose_canvas_bg(self):
        color = colorchooser.askcolor(color=self.designer.canvas_bg.get())
        if color[1]:
            self.designer.canvas_bg.set(color[1])

    def _on_title_change(self, event=None):
        if self.designer.selected_panel:
            self.designer.selected_panel.title = self.title_var.get()
            self.designer.invalidate_background()
            self.designer.refresh_canvas()
            self.designer.update_preview()
            self.designer.history.push()

    def update_from_panel(self, panel):
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert("1.0", panel.text)
        self.title_var.set(panel.title)
        self.font_family_var.set(panel.font_family)
        self.font_size_var.set(panel.font_size)
        self.text_color_var.set(panel.text_color)
        self.text_color_btn.config(bg=panel.text_color)
        self.bg_color_var.set(panel.bg_color)
        self.bg_color_btn.config(bg=panel.bg_color)
        self.border_color_var.set(panel.border_color)
        self.border_color_btn.config(bg=panel.border_color)
        self.border_width_var.set(panel.border_width)
        self.align_var.set(panel.alignment)
        self.padding_h_var.set(panel.padding)
        self.padding_v_var.set(panel.padding_v)

    def clear(self):
        self.text_widget.delete("1.0", tk.END)
        self.title_var.set("")
        self.padding_h_var.set(3.0)
        self.padding_v_var.set(3.0)

    def apply_to_panel(self, panel):
        panel.text = self.text_widget.get("1.0", "end-1c")
        panel.title = self.title_var.get()
        panel.font_family = self.font_family_var.get()
        panel.font_size = self.font_size_var.get()
        panel.text_color = self.text_color_var.get()
        panel.bg_color = self.bg_color_var.get()
        panel.border_color = self.border_color_var.get()
        panel.border_width = self.border_width_var.get()
        panel.alignment = self.align_var.get()
        panel.padding = self.padding_h_var.get()
        panel.padding_v = self.padding_v_var.get()