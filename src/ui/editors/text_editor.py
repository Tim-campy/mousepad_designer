import tkinter as tk
from .base_editor import BaseEditor

class TextEditor(BaseEditor):
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, rich_editor, *args, **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        # Área de texto
        self.text_widget = tk.Text(self, wrap=tk.WORD, height=15, exportselection=False)
        self.text_widget.pack(fill=tk.BOTH, expand=True)

        # Controles de formatação
        toolbar = tk.Frame(self)
        toolbar.pack(pady=5)
        self.bold_var = tk.BooleanVar(value=False)
        self.italic_var = tk.BooleanVar(value=False)
        self.size_var = tk.IntVar(value=12)
        tk.Checkbutton(toolbar, text="B", indicatoron=False, variable=self.bold_var,
                       command=self._apply_formatting).pack(side=tk.LEFT, padx=2)
        tk.Checkbutton(toolbar, text="I", indicatoron=False, variable=self.italic_var,
                       command=self._apply_formatting).pack(side=tk.LEFT, padx=2)
        tk.Label(toolbar, text="Tam:").pack(side=tk.LEFT, padx=(10,0))
        tk.Spinbox(toolbar, from_=6, to=72, textvariable=self.size_var, width=5,
                   command=self._apply_formatting).pack(side=tk.LEFT)

        # Atualiza os controles conforme o cursor
        self.text_widget.bind("<KeyRelease>", self._update_controls)
        self.text_widget.bind("<ButtonRelease-1>", self._update_controls)

        # Botões de ação
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Salvar texto", command=self._save).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Dividir em linhas", command=self._split_into_lines).pack(side=tk.LEFT, padx=2)

    def load_block(self, block):
        super().load_block(block)
        self.text_widget.delete("1.0", tk.END)
        spans = block.get("spans", [])
        for span in spans:
            bold = span.get("bold", False)
            italic = span.get("italic", False)
            size = span.get("size", 12)
            tag_name = f"fmt_{int(bold)}_{int(italic)}_{size}"
            self.text_widget.tag_configure(tag_name,
                                           font=("Helvetica", size,
                                                 "bold" if bold else "normal",
                                                 "italic" if italic else "roman"))
            start = self.text_widget.index("end-1c")
            self.text_widget.insert(tk.END, span["text"])
            end = self.text_widget.index("end-1c")
            self.text_widget.tag_add(tag_name, start, end)

    def save_block(self):
        if not self.current_block:
            return
        text = self.text_widget.get("1.0", "end-1c")
        spans = []
        pos = "1.0"
        while True:
            pos_end = self.text_widget.index(f"{pos}+1c")
            if self.text_widget.compare(pos, ">=", "end-1c"):
                break
            char = self.text_widget.get(pos)
            tags = self.text_widget.tag_names(pos)
            bold = False
            italic = False
            size = 12
            for tag in tags:
                if tag.startswith("fmt_"):
                    parts = tag.split("_")
                    if len(parts) == 4:
                        bold = parts[1] == "1"
                        italic = parts[2] == "1"
                        size = int(parts[3])
                        break
            if spans and spans[-1]["bold"] == bold and spans[-1]["italic"] == italic and spans[-1]["size"] == size:
                spans[-1]["text"] += char
            else:
                spans.append({"text": char, "bold": bold, "italic": italic, "size": size})
            pos = pos_end
        if not spans:
            spans = [{"text": "", "bold": False, "italic": False, "size": 12}]
        self.current_block["spans"] = spans

    def _save(self):
        self.rich_editor.save_current_block()

    def _apply_formatting(self):
        try:
            sel = self.text_widget.tag_ranges(tk.SEL)
            if not sel:
                return
            start, end = sel[0], sel[1]
            # Remove tags de formatação existentes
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

    def _split_into_lines(self):
        """Divide o bloco atual em vários blocos (um por linha)."""
        if not self.current_block:
            return
        # Salva o bloco atual
        self.save_block()
        text = "".join(s["text"] for s in self.current_block["spans"])
        lines = text.split('\n')
        if len(lines) <= 1:
            return
        # Remove o bloco original da lista (tratado pelo gerenciador de blocos)
        self.rich_editor.replace_block_with_lines(self.current_block, lines)

    def clear(self):
        # Sobrescrevemos para destruir todo o conteúdo do frame
        for widget in self.winfo_children():
            widget.destroy()