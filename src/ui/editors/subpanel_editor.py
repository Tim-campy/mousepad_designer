import tkinter as tk
from .base_editor import BaseEditor

class SubpanelEditor(BaseEditor):
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, rich_editor, *args, **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        self.text_widget = tk.Text(self, wrap=tk.WORD, height=10, exportselection=False)
        self.text_widget.pack(fill=tk.BOTH, expand=True)

    def load_block(self, block):
        super().load_block(block)
        self.text_widget.delete("1.0", tk.END)
        self.text_widget.insert("1.0", block.get("text", ""))

    def save_block(self):
        if not self.current_block:
            return
        self.current_block["text"] = self.text_widget.get("1.0", "end-1c")

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()