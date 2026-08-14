import tkinter as tk
from tkinter import ttk
from .editors.text_editor import TextEditor
from .editors.table_editor import TableEditor
from .editors.subpanel_editor import SubpanelEditor
from .icon_loader import load_icon

class RichEditor:
    def __init__(self, parent, panel, on_close):
        self.panel = panel
        self.on_close = on_close
        self.win = tk.Toplevel(parent)
        self.win.title(f"Editando: {panel.title or 'Painel'}")
        self.win.geometry("750x650")
        self.icons = {
            'arrow_up': load_icon('arrow_up', size=24),
            'arrow_down': load_icon('arrow_down', size=24),
        }        

        # Seção de propriedades do painel
        self._create_panel_props()

        # Área principal (blocos + editor)
        main_frame = tk.Frame(self.win)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Lista de blocos (esquerda)
        list_frame = tk.Frame(main_frame, width=150)
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0,5))
        tk.Label(list_frame, text="Blocos:").pack(anchor=tk.W)
        self.block_listbox = tk.Listbox(list_frame, width=20, height=15)
        self.block_listbox.pack(fill=tk.Y, expand=True)
        self.block_listbox.bind("<<ListboxSelect>>", self._on_block_select)

        btn_frame = tk.Frame(list_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="+ Texto", command=self._add_text_block).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="+ Tabela", command=self._add_table_block).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="+ Subpainel", command=self._add_subpanel_block).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="✕", command=self._delete_block).pack(side=tk.RIGHT, padx=2)

        reorder_frame = tk.Frame(list_frame)
        reorder_frame.pack(fill=tk.X, pady=2)
        tk.Button(reorder_frame, image=self.icons['arrow_up'], command=self._move_block_up).pack(side=tk.LEFT, padx=2)
        tk.Button(reorder_frame, image=self.icons['arrow_down'], command=self._move_block_down).pack(side=tk.LEFT, padx=2)

        # Editor do bloco selecionado (direita)
        self.edit_frame = tk.Frame(main_frame)
        self.edit_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.current_editor = None
        self.current_block_idx = None

        # Botões de controle
        bottom = tk.Frame(self.win)
        bottom.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(bottom, text="Salvar e Fechar", command=self._save_and_close).pack(side=tk.RIGHT, padx=5)
        tk.Button(bottom, text="Cancelar", command=self.win.destroy).pack(side=tk.RIGHT, padx=5)

        self._load_blocks()
        if self.panel.blocks:
            self.block_listbox.selection_set(0)
            self._on_block_select(None)

    def _create_panel_props(self):
        frame = tk.LabelFrame(self.win, text="Propriedades do Painel", padx=5, pady=5)
        frame.pack(fill=tk.X, padx=5, pady=5)

        tk.Label(frame, text="Título:").grid(row=0, column=0, sticky='w')
        self.title_var = tk.StringVar(value=self.panel.title)
        tk.Entry(frame, textvariable=self.title_var, width=30).grid(row=0, column=1, padx=5, sticky='ew')
        self.title_var.trace_add('write', lambda *a: setattr(self.panel, 'title', self.title_var.get()))

        tk.Label(frame, text="Fonte:").grid(row=1, column=0, sticky='w')
        self.font_var = tk.StringVar(value=self.panel.font_family)
        ttk.Combobox(frame, textvariable=self.font_var, values=["Helvetica","Courier","Times-Roman"], width=18).grid(row=1, column=1, padx=5, sticky='ew')
        self.font_var.trace_add('write', lambda *a: setattr(self.panel, 'font_family', self.font_var.get()))

        tk.Label(frame, text="Tamanho:").grid(row=2, column=0, sticky='w')
        self.size_var = tk.IntVar(value=self.panel.font_size)
        tk.Spinbox(frame, from_=6, to=72, textvariable=self.size_var, width=5,
                   command=lambda: setattr(self.panel, 'font_size', self.size_var.get())).grid(row=2, column=1, padx=5, sticky='w')

        tk.Label(frame, text="Alinhamento:").grid(row=3, column=0, sticky='w')
        self.align_var = tk.StringVar(value=self.panel.alignment)
        ttk.Combobox(frame, textvariable=self.align_var, values=["esquerda","centro","direita"], width=18).grid(row=3, column=1, padx=5, sticky='ew')
        self.align_var.trace_add('write', lambda *a: setattr(self.panel, 'alignment', self.align_var.get()))

        tk.Label(frame, text="Padding H (mm):").grid(row=4, column=0, sticky='w')
        self.padh_var = tk.DoubleVar(value=self.panel.padding)
        tk.Spinbox(frame, from_=0, to=20, increment=1, textvariable=self.padh_var, width=5,
                   command=lambda: setattr(self.panel, 'padding', self.padh_var.get())).grid(row=4, column=1, padx=5, sticky='w')
        tk.Label(frame, text="Padding V (mm):").grid(row=5, column=0, sticky='w')
        self.padv_var = tk.DoubleVar(value=self.panel.padding_v)
        tk.Spinbox(frame, from_=0, to=20, increment=1, textvariable=self.padv_var, width=5,
                   command=lambda: setattr(self.panel, 'padding_v', self.padv_var.get())).grid(row=5, column=1, padx=5, sticky='w')
        frame.columnconfigure(1, weight=1)

    # ── Métodos de bloco ──
    def _load_blocks(self):
        if not self.panel.blocks:
            if self.panel.text:
                self.panel.blocks = [{"type": "text", "spans": [{"text": self.panel.text, "bold": False, "italic": False, "size": self.panel.font_size}]}]
            else:
                self.panel.blocks = [{"type": "text", "spans": [{"text": "Novo texto", "bold": False, "italic": False, "size": 12}]}]
        for blk in self.panel.blocks:
            if blk["type"] == "text" and not blk.get("spans"):
                blk["spans"] = [{"text": "", "bold": False, "italic": False, "size": 12}]
        self._refresh_list()

    def _refresh_list(self):
        self.block_listbox.delete(0, tk.END)
        for blk in self.panel.blocks:
            t = blk["type"]
            if t == "text":
                spans = blk.get("spans", [])
                preview = spans[0]["text"][:30] + ("..." if len(spans[0]["text"]) > 30 else "") if spans else "(vazio)"
            elif t == "table":
                preview = f"Tabela ({blk.get('cols',2)} colunas)"
            elif t == "subpanel":
                spans = blk.get("spans", [])
                if spans:
                    preview = "".join(s["text"] for s in spans)[:30]
                else:
                    preview = blk.get("text","")[:30]
            else:
                preview = str(t)
            self.block_listbox.insert(tk.END, f"[{t}] {preview}")

    def save_current_block(self):
        if self.current_editor is not None and self.current_block_idx is not None:
            self.current_editor.save_block()

    def _on_block_select(self, event):
        sel = self.block_listbox.curselection()
        if not sel:
            return
        new_idx = sel[0]

        if self.current_block_idx is not None:
            self.save_current_block()

        self._refresh_list()

        if new_idx < self.block_listbox.size():
            self.block_listbox.selection_set(new_idx)
        else:
            new_idx = 0
            self.block_listbox.selection_set(0)

        block = self.panel.blocks[new_idx]
        self._show_block_editor(block, new_idx)

    def _show_block_editor(self, block, idx):
        for widget in self.edit_frame.winfo_children():
            widget.destroy()
        if block["type"] == "text":
            editor = TextEditor(self.edit_frame, self)
        elif block["type"] == "table":
            editor = TableEditor(self.edit_frame, self)
        elif block["type"] == "subpanel":
            editor = SubpanelEditor(self.edit_frame, self)
        else:
            return
        editor.pack(fill=tk.BOTH, expand=True)
        editor.load_block(block)
        self.current_editor = editor
        self.current_block_idx = idx

    def replace_block_with_lines(self, original_block, lines):
        try:
            idx = self.panel.blocks.index(original_block)
        except ValueError:
            return
        del self.panel.blocks[idx]
        new_blocks = []
        for line in lines:
            if line == "":
                continue
            # Preservar formatação? Simplificamos: cada linha vira um bloco com spans simples
            new_blocks.append({"type": "text", "spans": [{"text": line, "bold": False, "italic": False, "size": self.panel.font_size}]})
        for i, blk in enumerate(new_blocks):
            self.panel.blocks.insert(idx + i, blk)
        self._refresh_list()
        if new_blocks:
            self.block_listbox.selection_set(idx)
            self._on_block_select(None)

    # ── Adição/remoção/movimentação ──
    def _add_text_block(self):
        self.panel.blocks.append({"type": "text", "spans": [{"text": "Novo parágrafo", "bold": False, "italic": False, "size": self.panel.font_size}], "alignment": self.panel.alignment})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)
        self._on_block_select(None)

    def _add_table_block(self):
        self.panel.blocks.append({"type": "table", "cols": 2, "header": True, "data": [["Col1","Col2"],["",""]], "col_alignments": ["center","center"]})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)
        self._on_block_select(None)

    def _add_subpanel_block(self):
        self.panel.blocks.append({"type": "subpanel", "spans": [{"text": "Texto do subpainel", "bold": False, "italic": False, "size": self.panel.font_size}], "alignment": self.panel.alignment})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)
        self._on_block_select(None)

    def _delete_block(self):
        self.save_current_block()
        sel = self.block_listbox.curselection()
        if sel:
            idx = sel[0]
            del self.panel.blocks[idx]
            self._refresh_list()
            for widget in self.edit_frame.winfo_children():
                widget.destroy()
            self.current_editor = None
            self.current_block_idx = None

    def _move_block_up(self):
        self.save_current_block()
        sel = self.block_listbox.curselection()
        if not sel or sel[0] == 0:
            return
        idx = sel[0]
        self.panel.blocks[idx], self.panel.blocks[idx-1] = self.panel.blocks[idx-1], self.panel.blocks[idx]
        self._refresh_list()
        self.block_listbox.selection_set(idx-1)
        self._on_block_select(None)

    def _move_block_down(self):
        self.save_current_block()
        sel = self.block_listbox.curselection()
        if not sel or sel[0] >= len(self.panel.blocks)-1:
            return
        idx = sel[0]
        self.panel.blocks[idx], self.panel.blocks[idx+1] = self.panel.blocks[idx+1], self.panel.blocks[idx]
        self._refresh_list()
        self.block_listbox.selection_set(idx+1)
        self._on_block_select(None)

    def _save_and_close(self):
        self.save_current_block()
        self.on_close()
        self.win.destroy()