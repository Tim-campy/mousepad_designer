import tkinter as tk
from .base_editor import BaseEditor

class TableEditor(BaseEditor):
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, rich_editor, *args, **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        tk.Label(self, text="Nº colunas:").grid(row=0, column=0, sticky='w')
        self.cols_var = tk.IntVar(value=2)
        tk.Spinbox(self, from_=1, to=6, textvariable=self.cols_var, width=5).grid(row=0, column=1, sticky='w')
        tk.Label(self, text="Dados (linhas separadas por | ):").grid(row=1, column=0, columnspan=2, sticky='w')
        self.text_widget = tk.Text(self, width=40, height=10, exportselection=False)
        self.text_widget.grid(row=2, column=0, columnspan=2, pady=2)
        self.header_var = tk.BooleanVar(value=True)
        tk.Checkbutton(self, text="Primeira linha é cabeçalho", variable=self.header_var).grid(row=3, column=0, columnspan=2)

    def load_block(self, block):
        super().load_block(block)
        self.cols_var.set(block.get("cols", 2))
        self.header_var.set(block.get("header", True))
        self.text_widget.delete("1.0", tk.END)
        for row in block.get("data", []):
            self.text_widget.insert(tk.END, " | ".join(row) + "\n")

    def save_block(self):
        if not self.current_block:
            return
        block = self.current_block
        block["cols"] = self.cols_var.get()
        block["header"] = self.header_var.get()
        raw = self.text_widget.get("1.0", "end-1c")
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        data = [line.split('|') for line in lines]
        block["data"] = [[cell.strip() for cell in row] for row in data]

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()