import tkinter as tk
from .base_editor import BaseEditor

class TableEditor(BaseEditor):
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, rich_editor, *args, **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        tk.Label(self, text="Nº colunas:").grid(row=0, column=0, sticky='w')
        self.cols_var = tk.IntVar(value=2)
        self.cols_spin = tk.Spinbox(self, from_=1, to=6, textvariable=self.cols_var, width=5)
        self.cols_spin.grid(row=0, column=1, sticky='w')
        self.cols_spin.bind("<FocusOut>", self._update_alignment_controls)
        self.cols_spin.bind("<Return>", self._update_alignment_controls)

        tk.Label(self, text="Dados (linhas separadas por | ):").grid(row=1, column=0, columnspan=2, sticky='w')
        self.text_widget = tk.Text(self, width=40, height=10, exportselection=False)
        self.text_widget.grid(row=2, column=0, columnspan=2, pady=2)

        # Cabeçalho e opção de ignorar no alinhamento
        self.header_var = tk.BooleanVar(value=True)
        self.ignore_header_align_var = tk.BooleanVar(value=False)

        self.header_check = tk.Checkbutton(self, text="Primeira linha é cabeçalho",
                                           variable=self.header_var,
                                           command=self._on_header_toggle)
        self.header_check.grid(row=3, column=0, columnspan=2, sticky='w')

        self.ignore_check = tk.Checkbutton(self, text="Ignorar cabeçalho no alinhamento",
                                           variable=self.ignore_header_align_var)
        self.ignore_check.grid(row=4, column=0, columnspan=2, sticky='w')

        # Frame para alinhamentos das colunas
        self.align_frame = tk.Frame(self)
        self.align_frame.grid(row=5, column=0, columnspan=2, pady=5)
        self.align_vars = []

        # Estado inicial do checkbox de ignorar
        self._on_header_toggle()

    def _on_header_toggle(self):
        if self.header_var.get():
            self.ignore_check.config(state=tk.NORMAL)
        else:
            self.ignore_check.config(state=tk.DISABLED)
            self.ignore_header_align_var.set(False)

    def _update_alignment_controls(self, event=None):
        for widget in self.align_frame.winfo_children():
            widget.destroy()
        self.align_vars.clear()
        cols = self.cols_var.get()
        for i in range(cols):
            var = tk.StringVar(value="center")
            self.align_vars.append(var)
            tk.Label(self.align_frame, text=f"Col {i+1}:").pack(side=tk.LEFT)
            tk.OptionMenu(self.align_frame, var, "left", "center", "right").pack(side=tk.LEFT, padx=2)

    def load_block(self, block):
        super().load_block(block)
        self.cols_var.set(block.get("cols", 2))
        self.header_var.set(block.get("header", True))
        self.ignore_header_align_var.set(block.get("ignore_header_align", False))
        self.text_widget.delete("1.0", tk.END)
        for row in block.get("data", []):
            self.text_widget.insert(tk.END, " | ".join(row) + "\n")
        self._update_alignment_controls()
        # Carrega alinhamentos por coluna
        col_aligns = block.get("col_alignments", [])
        for i, var in enumerate(self.align_vars):
            if i < len(col_aligns):
                var.set(col_aligns[i])
        self._on_header_toggle()   # atualiza estado do checkbox

    def save_block(self):
        if not self.current_block:
            return
        block = self.current_block
        block["cols"] = self.cols_var.get()
        block["header"] = self.header_var.get()
        block["ignore_header_align"] = self.ignore_header_align_var.get()
        raw = self.text_widget.get("1.0", "end-1c")
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        data = [line.split('|') for line in lines]
        block["data"] = [[cell.strip() for cell in row] for row in data]
        block["col_alignments"] = [var.get() for var in self.align_vars]