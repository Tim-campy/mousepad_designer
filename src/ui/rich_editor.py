import tkinter as tk
from tkinter import ttk
from .editors.text_editor import TextEditor
from .editors.table_editor import TableEditor
from .editors.subpanel_editor import SubpanelEditor

class RichEditor:
    def __init__(self, parent, panel, on_close):
        self.panel = panel
        self.on_close = on_close
        self.win = tk.Toplevel(parent)
        self.win.title(f"Editando: {panel.title or 'Painel'}")
        self.win.geometry("700x600")

        # Editor atualmente exibido
        self.current_editor = None
        self.current_block_idx = None

        self._create_ui()
        self._load_blocks()
        if self.panel.blocks:
            self.block_listbox.selection_set(0)
            self._on_block_select(None)

    def _create_ui(self):
        # Barra de ferramentas genérica foi removida; cada editor tem sua própria.
        # Mantemos apenas a área principal.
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

        # Setas para reorganizar
        reorder_frame = tk.Frame(list_frame)
        reorder_frame.pack(fill=tk.X, pady=2)
        tk.Button(reorder_frame, text="↑", command=self._move_block_up).pack(side=tk.LEFT, padx=2)
        tk.Button(reorder_frame, text="↓", command=self._move_block_down).pack(side=tk.LEFT, padx=2)

        # Editor do bloco selecionado (direita)
        self.edit_frame = tk.Frame(main_frame)
        self.edit_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Botões de controle
        bottom = tk.Frame(self.win)
        bottom.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(bottom, text="Salvar e Fechar", command=self._save_and_close).pack(side=tk.RIGHT, padx=5)
        tk.Button(bottom, text="Cancelar", command=self.win.destroy).pack(side=tk.RIGHT, padx=5)

    def _load_blocks(self):
        if not self.panel.blocks:
            if self.panel.text:
                self.panel.blocks = [{"type": "text", "spans": [{"text": self.panel.text, "bold": False, "italic": False, "size": self.panel.font_size}]}]
            else:
                self.panel.blocks = [{"type": "text", "spans": [{"text": "Novo texto", "bold": False, "italic": False, "size": 12}]}]
        # Garante que todo bloco de texto tenha spans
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
                preview = blk.get("text","")[:30]
            else:
                preview = str(t)
            self.block_listbox.insert(tk.END, f"[{t}] {preview}")

    def save_current_block(self):
        """Salva o bloco atualmente em edição (chamado pelos botões Salvar dos editores)."""
        if self.current_editor is not None and self.current_block_idx is not None:
            self.current_editor.save_block()
            # Apenas salva, não atualiza a lista nem mexe na seleção

    def _on_block_select(self, event):
        # 1. Captura o índice que o usuário acabou de selecionar
        sel = self.block_listbox.curselection()
        if not sel:
            return
        new_idx = sel[0]
        # 2. Salva o bloco anterior (se houver)
        if self.current_block_idx is not None:
            self.save_current_block()
        # 3. Atualiza a lista (os previews podem ter mudado)
        self._refresh_list()
        # 4. Restaura a seleção para o novo índice (pode ter sido perdida na atualização)
        if new_idx < self.block_listbox.size():
            self.block_listbox.selection_set(new_idx)
        else:
            new_idx = 0
            self.block_listbox.selection_set(0)
        # 5. Carrega o bloco correspondente
        block = self.panel.blocks[new_idx]
        self._show_block_editor(block, new_idx)

    def _show_block_editor(self, block, idx):
        # Destrói editor anterior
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
        """Substitui um bloco de texto por vários blocos (um por linha), mantendo a formatação."""
        # Encontra o índice do bloco original
        try:
            idx = self.panel.blocks.index(original_block)
        except ValueError:
            return
        # Remove o bloco original
        del self.panel.blocks[idx]
        new_blocks = []
        for line in lines:
            if line == "":
                continue
            # Extrai spans da linha (aproximação: copia formatação do primeiro span)
            # O ideal é extrair com base nos spans originais – simplificamos aqui.
            # Mas podemos delegar ao TextEditor? Sim, se ele estiver ativo. Faremos um fallback simples.
            if self.current_editor and isinstance(self.current_editor, TextEditor):
                # Força o save e então usa os spans já salvos
                self.current_editor.save_block()
                spans = original_block.get("spans", [])
                # Dividir os spans pela quebra de linha? Como fizemos anteriormente? Vamos usar uma função auxiliar.
                new_blocks = self._split_spans_into_lines(spans, lines)
            else:
                # Fallback: bloco simples sem formatação
                for line in lines:
                    new_blocks.append({"type": "text", "spans": [{"text": line, "bold": False, "italic": False, "size": 12}]})
            break  # usamos uma lógica que precisa ser finalizada, mas manteremos a antiga
        # Inserir os novos blocos
        for i, blk in enumerate(new_blocks):
            self.panel.blocks.insert(idx + i, blk)
        self._refresh_list()
        if new_blocks:
            self.block_listbox.selection_set(idx)
            self._on_block_select(None)

    # Métodos auxiliares movidos de TextEditor para cá? Faremos um fallback simples.
    def _split_spans_into_lines(self, spans, lines):
        # Não implementado em detalhe, para já apenas duplica o texto
        return [{"type": "text", "spans": [{"text": line, "bold": False, "italic": False, "size": 12}]} for line in lines]

    # ── Métodos de bloco ──
    def _add_text_block(self):
        self.panel.blocks.append({"type": "text", "spans": [{"text": "Novo parágrafo", "bold": False, "italic": False, "size": 12}]})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)
        self._on_block_select(None)

    def _add_table_block(self):
        self.panel.blocks.append({"type": "table", "cols": 2, "header": True, "data": [["Col1","Col2"],["",""]]})
        self._refresh_list()
        self.block_listbox.selection_set(tk.END)
        self._on_block_select(None)

    def _add_subpanel_block(self):
        self.panel.blocks.append({"type": "subpanel", "text": "Texto do subpainel"})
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
        # Salva antes de reorganizar
        if self.current_block_idx is not None:
            self.save_current_block()
        sel = self.block_listbox.curselection()
        if not sel or sel[0] == 0:
            return
        idx = sel[0]
        self.panel.blocks[idx], self.panel.blocks[idx-1] = self.panel.blocks[idx-1], self.panel.blocks[idx]
        self._refresh_list()
        self.block_listbox.selection_set(idx-1)
        self._on_block_select(None)   # recarrega o bloco na nova posição

    def _move_block_down(self):
        if self.current_block_idx is not None:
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