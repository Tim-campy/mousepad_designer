import tkinter as tk

class BaseEditor(tk.Frame):
    """Classe base para editores de bloco."""
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.rich_editor = rich_editor
        self.current_block = None

    def load_block(self, block):
        """Carrega o bloco no editor."""
        self.current_block = block

    def save_block(self):
        """Salva o conteúdo atual no bloco carregado."""
        raise NotImplementedError

    def clear(self):
        """Limpa o editor, removendo widgets se necessário."""
        for widget in self.winfo_children():
            widget.destroy()