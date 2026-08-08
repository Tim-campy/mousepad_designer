import tkinter as tk
from tkinter import ttk

class RichEditor:
    def __init__(self, parent, panel, on_close):
        self.panel = panel
        self.on_close = on_close
        self.win = tk.Toplevel(parent)
        self.win.title(f"Editando: {panel.title or 'Painel'}")
        self.win.geometry("700x550")

        # Barra de ferramentas
        toolbar = tk.Frame(self.win)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        self.bold_var = tk.BooleanVar(value=False)
        self.italic_var = tk.BooleanVar(value=False)
        self.size_var = tk.IntVar(value=12)
        tk.Checkbutton(toolbar, text="B", indicatoron=False, variable=self.bold_var,
                       command=self._update_tags).pack(side=tk.LEFT, padx=2)
        tk.Checkbutton(toolbar, text="I", indicatoron=False, variable=self.italic_var,
                       command=self._update_tags).pack(side=tk.LEFT, padx=2)
        tk.Label(toolbar, text="Tam:").pack(side=tk.LEFT, padx=(10,0))
        tk.Spinbox(toolbar, from_=6, to=72, textvariable=self.size_var, width=5,
                   command=self._update_tags).pack(side=tk.LEFT)

        # Área principal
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

        # Editor do bloco selecionado (direita)
        self.edit_frame = tk.Frame(main_frame)
        self.edit_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.current_block_idx = None

        # Botões de controle
        bottom = tk.Frame(self.win)
        bottom.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(bottom, text="Salvar e Fechar", command=self._save_and_close).pack(side=tk.RIGHT, padx=5)
        tk.Button(bottom, text="Cancelar", command=self.win.destroy).pack(side=tk.RIGHT, padx=5)

        self._load_blocks()
        if self.panel.blocks:
            self.block_listbox.selection_set(0)

    # ── Métodos internos ──
    def _load_blocks(self):
        if not self.panel.blocks:
            if self.panel.text:
                self.panel.blocks = [{"type": "text", "spans": [{"text": self.panel.text, "bold": False, "italic": False, "size": self.panel.font_size}]}]
            else:
                self.panel.blocks = [{"type": "text", "spans": [{"text": "Novo texto", "bold": False, "italic": False, "size": 12}]}]
        self._refresh_list()

    def _refresh_list(self):
        self.block_listbox.delete(0, tk.END)
        for i, blk in enumerate(self.panel.blocks):
            t = blk["type"]
            if t == "text":
                preview = blk["spans"][0]["text"][:30] + ("..." if len(blk["spans"][0]["text"])>30 else "")
            elif t == "table":
                preview = f"Tabela ({blk.get('cols',2)} colunas)"
            elif t == "subpanel":
                preview = blk.get("text","")[:30]
            else:
                preview = str(t)
            self.block_listbox.insert(tk.END, f"[{t}] {preview}")

    def _save_current_block(self):
        if self.current_block_idx is None:
            return
        # Guarda o índice atualmente selecionado na lista
        selected = self.block_listbox.curselection()
        selected_idx = selected[0] if selected else 0

        block = self.panel.blocks[self.current_block_idx]
        if block["type"] == "text":
            self._save_text_block(self.current_block_idx)
        elif block["type"] == "table":
            self._save_table_block(self.current_block_idx)
        elif block["type"] == "subpanel":
            self._save_subpanel_block(self.current_block_idx)

        self._refresh_list()

        # Restaura a seleção (se ainda existir)
        if selected_idx < self.block_listbox.size():
            self.block_listbox.selection_set(selected_idx)
        elif self.block_listbox.size() > 0:
            self.block_listbox.selection_set(0)

    def _on_block_select(self, event):
        # Salva o bloco anterior antes de trocar
        self._save_current_block()
        sel = self.block_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        block = self.panel.blocks[idx]
        self._show_block_editor(block, idx)

    def _show_block_editor(self, block, idx):
        for w in self.edit_frame.winfo_children():
            w.destroy()
        if block["type"] == "text":
            self._create_text_editor(self.edit_frame)
            self._load_text_block(block)
        elif block["type"] == "table":
            self._create_table_editor(self.edit_frame)
            self._load_table_block(block)
        elif block["type"] == "subpanel":
            self._create_subpanel_editor(self.edit_frame)
            self._load_subpanel_block(block)
        self.current_block_idx = idx

    # ── Editor de Texto (formatado) ──
    def _create_text_editor(self, parent):
        frame = tk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True)
        self.editor_widget = tk.Text(frame, wrap=tk.WORD, height=15)
        self.editor_widget.config(exportselection=False)
        self.editor_widget.pack(fill=tk.BOTH, expand=True)
        self.editor_widget.tag_configure("bold", font=("Helvetica", 12, "bold"))
        self.editor_widget.tag_configure("italic", font=("Helvetica", 12, "italic"))
        self.editor_widget.bind("<KeyRelease>", self._update_format_controls)
        self.editor_widget.bind("<ButtonRelease-1>", self._update_format_controls)

        # Botão Salvar texto
        btn_save = tk.Button(frame, text="Salvar texto", command=self._save_current_block)
        btn_save.pack(pady=5)

    def _update_format_controls(self, event=None):
        """Sincroniza os botões B/I e o Spinbox de tamanho com a posição atual do cursor."""
        try:
            cursor_pos = self.editor_widget.index(tk.INSERT)
            tags = self.editor_widget.tag_names(cursor_pos)
            self.bold_var.set("bold" in tags)
            self.italic_var.set("italic" in tags)
            # Verifica se existe uma tag size_* e extrai o tamanho
            for tag in tags:
                if tag.startswith("size_"):
                    size = int(tag.split("_")[1])
                    self.size_var.set(size)
                    break
        except Exception:
            pass

    def _load_text_block(self, block):
        self.editor_widget.delete("1.0", tk.END)
        for span in block["spans"]:
            start = self.editor_widget.index("end-1c")
            self.editor_widget.insert(tk.END, span["text"])
            end = self.editor_widget.index("end-1c")
            if span.get("bold"):
                self.editor_widget.tag_add("bold", start, end)
            if span.get("italic"):
                self.editor_widget.tag_add("italic", start, end)
            size = span.get("size", 12)
            tag_name = f"size_{size}"
            self.editor_widget.tag_configure(tag_name, font=("Helvetica", size))
            self.editor_widget.tag_add(tag_name, start, end)

    def _save_text_block(self, idx):
        """Salva o texto formatado como um único bloco (mantendo quebras de linha internas)."""
        text = self.editor_widget.get("1.0", "end-1c")
        # Vamos manter o bloco original e apenas atualizar seus spans.
        # Extrair spans caractere a caractere pode ser pesado, mas é preciso.
        spans = []
        # Extrai todo o texto caractere por caractere
        pos = "1.0"
        while True:
            pos_end = self.editor_widget.index(f"{pos}+1c")
            if pos == pos_end or self.editor_widget.compare(pos, ">=", "end-1c"):
                break
            char = self.editor_widget.get(pos)
            # Se for quebra de linha, adiciona como texto normal?
            # Tkinter retorna '\n' como um caractere.
            tags = self.editor_widget.tag_names(pos)
            bold = "bold" in tags
            italic = "italic" in tags
            size = 12
            for t in tags:
                if t.startswith("size_"):
                    size = int(t.split("_")[1])
                    break
            if spans and spans[-1]["bold"] == bold and spans[-1]["italic"] == italic and spans[-1]["size"] == size:
                spans[-1]["text"] += char
            else:
                spans.append({"text": char, "bold": bold, "italic": italic, "size": size})
            pos = pos_end

        self.panel.blocks[idx]["spans"] = spans

    def _update_tags(self):
        """Aplica as tags de formatação ao texto selecionado."""
        try:
            sel = self.editor_widget.tag_ranges(tk.SEL)
            if sel:
                start, end = sel[0], sel[1]
                if self.bold_var.get():
                    self.editor_widget.tag_add("bold", start, end)
                else:
                    self.editor_widget.tag_remove("bold", start, end)
                if self.italic_var.get():
                    self.editor_widget.tag_add("italic", start, end)
                else:
                    self.editor_widget.tag_remove("italic", start, end)
                size = self.size_var.get()
                tag_name = f"size_{size}"
                self.editor_widget.tag_configure(tag_name, font=("Helvetica", size))
                self.editor_widget.tag_add(tag_name, start, end)
                # Remove outras tags de tamanho? Não necessário, pois a nova prevalece.
        except tk.TclError:
            pass  # sem seleção

    # ── Editor de Tabela ──
    def _create_table_editor(self, parent):
        f = tk.Frame(parent)
        f.pack(fill=tk.BOTH, expand=True)
        tk.Label(f, text="Nº colunas:").grid(row=0, column=0, sticky='w')
        self.table_cols_var = tk.IntVar(value=2)
        tk.Spinbox(f, from_=1, to=6, textvariable=self.table_cols_var, width=5).grid(row=0, column=1, sticky='w')
        tk.Label(f, text="Dados (linhas separadas por | ):").grid(row=1, column=0, columnspan=2, sticky='w')
        self.table_text = tk.Text(f, width=40, height=10)
        self.table_text.grid(row=2, column=0, columnspan=2, pady=2)
        self.table_header_var = tk.BooleanVar(value=True)
        tk.Checkbutton(f, text="Primeira linha é cabeçalho", variable=self.table_header_var).grid(row=3, column=0, columnspan=2)

    def _load_table_block(self, block):
        self.table_cols_var.set(block.get("cols", 2))
        self.table_header_var.set(block.get("header", True))
        self.table_text.delete("1.0", tk.END)
        for row in block.get("data", []):
            self.table_text.insert(tk.END, " | ".join(row) + "\n")

    def _save_table_block(self, idx):
        block = self.panel.blocks[idx]
        block["cols"] = self.table_cols_var.get()
        block["header"] = self.table_header_var.get()
        raw = self.table_text.get("1.0", "end-1c")
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        data = [line.split('|') for line in lines]
        block["data"] = [[cell.strip() for cell in row] for row in data]

    # ── Editor de Subpainel ──
    def _create_subpanel_editor(self, parent):
        self.subpanel_text = tk.Text(parent, wrap=tk.WORD, height=10)
        self.subpanel_text.pack(fill=tk.BOTH, expand=True)

    def _load_subpanel_block(self, block):
        self.subpanel_text.delete("1.0", tk.END)
        self.subpanel_text.insert("1.0", block.get("text", ""))

    def _save_subpanel_block(self, idx):
        self.panel.blocks[idx]["text"] = self.subpanel_text.get("1.0", "end-1c")

    # ── Manipulação de blocos ──
    def _add_text_block(self):
        self.panel.blocks.append({"type": "text", "spans": [{"text": "Novo parágrafo", "bold": False, "italic": False, "size": 12}]})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)

    def _add_table_block(self):
        self.panel.blocks.append({"type": "table", "cols": 2, "header": True, "data": [["Col1","Col2"],["",""]]})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)

    def _add_subpanel_block(self):
        self.panel.blocks.append({"type": "subpanel", "text": "Texto do subpainel"})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)

    def _delete_block(self):
        sel = self.block_listbox.curselection()
        if sel:
            idx = sel[0]
            del self.panel.blocks[idx]
            self._refresh_list()
            for w in self.edit_frame.winfo_children():
                w.destroy()
            self.current_block_idx = None

    def _save_and_close(self):
        self._save_current_block()
        self.on_close()
        self.win.destroy()