class Panel:
    def __init__(self, mm_x, mm_y, mm_w, mm_h, text="Texto"):
        self.mm_x = mm_x
        self.mm_y = mm_y
        self.mm_w = mm_w
        self.mm_h = mm_h
        self.text = text
        self.title = ""
        self.font_family = "Helvetica"
        self.font_size = 12
        self.text_color = "#000000"
        self.bg_color = "#FFFFFF"
        self.border_color = "#000000"
        self.border_width = 1
        self.alignment = "esquerda"
        self.padding = 3
        self.padding_v = 3
        # Campos de tabela (modo legado)
        self.table_enabled = False
        self.table_data = []
        self.table_header = True
        self.table_col_count = 2
        # Subpainéis (modo legado)
        self.sub_panels_enabled = False
        self.sub_panels_texts = []
        # Novos campos visuais
        self.rounded_corners = False
        self.alternate_lines = False
        # Sistema de blocos (editor rico)
        self.blocks = []
        # Referências internas (não persistentes)
        self.rect_id = None
        self.text_id = None
        self.selected = False