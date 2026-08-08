import tkinter as tk
from .base_editor import BaseEditor
from .formatting_toolbar import FormattingToolbar

class SubpanelEditor(BaseEditor):
    def __init__(self, parent, rich_editor, *args, **kwargs):
        super().__init__(parent, rich_editor, *args, **kwargs)
        self._create_widgets()

    def _create_widgets(self):
        self.text_widget = tk.Text(self, wrap=tk.WORD, height=10, exportselection=False)
        self.text_widget.pack(fill=tk.BOTH, expand=True)
        self.toolbar = FormattingToolbar(self, self.text_widget)
        self.toolbar.pack(fill=tk.X, pady=5)

    def load_block(self, block):
        super().load_block(block)
        self.text_widget.delete("1.0", tk.END)
        spans = block.get("spans", [])
        if not spans and "text" in block:
            spans = [{"text": block["text"], "bold": False, "italic": False, "size": 12}]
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
        self.toolbar.align_var.set(block.get("alignment", self.rich_editor.panel.alignment))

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
        self.current_block["alignment"] = self.toolbar.get_alignment()
        self.current_block.pop("text", None)