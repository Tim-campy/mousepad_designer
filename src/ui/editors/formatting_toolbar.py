import tkinter as tk
from ..icon_loader import load_icon

class FormattingToolbar(tk.Frame):
    """Barra de formatação reutilizável (B, I, tamanho, alinhamento)."""
    def __init__(self, parent, text_widget, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.text_widget = text_widget

        self.bold_var = tk.BooleanVar(value=False)
        self.italic_var = tk.BooleanVar(value=False)
        self.size_var = tk.IntVar(value=12)
        self.align_var = tk.StringVar(value="esquerda")

        # Ícones
        self.icons = {
            'bold': load_icon('bold', size=24),
            'italic': load_icon('italic', size=24),
            'align_left': load_icon('text_align_left', size=24),
            'align_center': load_icon('text_align_center', size=24),
            'align_right': load_icon('text_align_right', size=24),
        }

        # Botões de negrito e itálico
        tk.Checkbutton(self, image=self.icons['bold'], indicatoron=False, variable=self.bold_var,
                       command=self._apply_format).pack(side=tk.LEFT, padx=2)
        tk.Checkbutton(self, image=self.icons['italic'], indicatoron=False, variable=self.italic_var,
                       command=self._apply_format).pack(side=tk.LEFT, padx=2)

        # Tamanho da fonte
        tk.Label(self, text="Tam:").pack(side=tk.LEFT, padx=(10,0))
        tk.Spinbox(self, from_=6, to=72, textvariable=self.size_var, width=5,
                   command=self._apply_format).pack(side=tk.LEFT)

        # Separador
        tk.Frame(self, width=10).pack(side=tk.LEFT)

        # Botões de alinhamento (separados)
        self.align_buttons = []
        align_frame = tk.Frame(self)
        align_frame.pack(side=tk.LEFT)

        # Cria três botões: esquerda, centro, direita
        alignments = [
            ("esquerda", self.icons['align_left']),
            ("centro", self.icons['align_center']),
            ("direita", self.icons['align_right']),
        ]
        for value, icon in alignments:
            btn = tk.Button(align_frame, image=icon, width=24, height=24,
                            command=lambda v=value: self._set_alignment(v),
                            relief=tk.RAISED)
            btn.pack(side=tk.LEFT, padx=1)
            self.align_buttons.append((btn, value))

        # Mantém referência dos ícones
        self._align_icons = [icon for _, icon in alignments]

        # Sincroniza os botões quando align_var mudar (ex.: ao carregar um bloco)
        self.align_var.trace_add('write', lambda *a: self._update_alignment_buttons())

        # Atualiza o visual inicial
        self._update_alignment_buttons()

        # Bindings para manter os controles de B/I/tamanho atualizados
        self.text_widget.bind("<KeyRelease>", self._update_controls, add=True)
        self.text_widget.bind("<ButtonRelease-1>", self._update_controls, add=True)

    def _set_alignment(self, value):
        """Define o alinhamento e atualiza o relevo dos botões."""
        self.align_var.set(value)

    def _update_alignment_buttons(self):
        """Atualiza o relevo dos botões conforme o alinhamento atual."""
        current = self.align_var.get()
        for btn, value in self.align_buttons:
            if value == current:
                btn.config(relief=tk.SUNKEN)
            else:
                btn.config(relief=tk.RAISED)

    def _apply_format(self):
        """Aplica negrito/itálico/tamanho ao texto selecionado."""
        try:
            sel = self.text_widget.tag_ranges(tk.SEL)
            if not sel:
                return
            start, end = sel[0], sel[1]

            # Remove tags de formatação anteriores
            for tag in list(self.text_widget.tag_names()):
                if tag.startswith("fmt_"):
                    self.text_widget.tag_remove(tag, start, end)

            bold = self.bold_var.get()
            italic = self.italic_var.get()
            size = self.size_var.get()
            tag_name = f"fmt_{int(bold)}_{int(italic)}_{size}"
            weight = "bold" if bold else "normal"
            slant = "italic" if italic else "roman"
            self.text_widget.tag_configure(tag_name, font=("Helvetica", size, weight, slant))
            self.text_widget.tag_add(tag_name, start, end)
        except tk.TclError:
            pass

    def _update_controls(self, event=None):
        """Atualiza os botões B/I e tamanho de acordo com a posição do cursor."""
        try:
            cursor_pos = self.text_widget.index(tk.INSERT)
            tags = self.text_widget.tag_names(cursor_pos)
            for tag in tags:
                if tag.startswith("fmt_"):
                    parts = tag.split("_")
                    if len(parts) == 4:
                        self.bold_var.set(parts[1] == "1")
                        self.italic_var.set(parts[2] == "1")
                        self.size_var.set(int(parts[3]))
                        return
            self.bold_var.set(False)
            self.italic_var.set(False)
        except Exception:
            pass

    def get_alignment(self):
        """Retorna o alinhamento atual."""
        return self.align_var.get()