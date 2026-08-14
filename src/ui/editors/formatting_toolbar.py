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
        self.icons = {
            'bold': load_icon('bold', size=24),
            'italic': load_icon('italic', size=24),
        }

        tk.Checkbutton(self, image=self.icons['bold'], indicatoron=False, variable=self.bold_var,
                       command=self._apply_format).pack(side=tk.LEFT, padx=2)
        tk.Checkbutton(self, image=self.icons['italic'], indicatoron=False, variable=self.italic_var,
                       command=self._apply_format).pack(side=tk.LEFT, padx=2)
        tk.Label(self, text="Tam:").pack(side=tk.LEFT, padx=(10,0))
        tk.Spinbox(self, from_=6, to=72, textvariable=self.size_var, width=5,
                   command=self._apply_format).pack(side=tk.LEFT)
        tk.Label(self, text="Alinhar:").pack(side=tk.LEFT, padx=(10,0))
        tk.OptionMenu(self, self.align_var, "esquerda", "centro", "direita",
                      command=lambda _: self._apply_format()).pack(side=tk.LEFT)

        self.text_widget.bind("<KeyRelease>", self._update_controls, add=True)
        self.text_widget.bind("<ButtonRelease-1>", self._update_controls, add=True)

    def _apply_format(self):
        try:
            sel = self.text_widget.tag_ranges(tk.SEL)
            if not sel:
                return
            start, end = sel[0], sel[1]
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
        return self.align_var.get()