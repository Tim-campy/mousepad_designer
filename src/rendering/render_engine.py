"""Layout central em pontos (1pt = 1/72 polegada) – com aba estilizada."""
import textwrap

MM_TO_PT = 2.83464567
TITLE_FONT_SIZE = 14          # pt, tamanho fixo do título
LINE_HEIGHT_FACTOR = 1.25     # espaçamento entre linhas
CHAR_WIDTH_FACTOR = 0.52      # largura média de caractere (Helvetica)

# --- Ajustes da aba ---
TITLE_PADDING_V = 2.0         # pt – espaço interno vertical da aba
TITLE_AFTER_GAP = 3.0         # pt – espaço entre a aba e o texto
SLOPE_WIDTH = 12.0            # pt – quanto a aba se estende para a direita no chanfro

class PanelLayout:
    def __init__(self, panel, bg_color="#FFFFFF"):
        self.panel = panel
        self.bg_color = bg_color
        scale = MM_TO_PT

        self.x1 = panel.mm_x * scale
        self.y1 = panel.mm_y * scale
        self.x2 = (panel.mm_x + panel.mm_w) * scale
        self.y2 = (panel.mm_y + panel.mm_h) * scale
        self.w = self.x2 - self.x1
        self.h = self.y2 - self.y1

        self.pad_h = panel.padding * scale
        self.pad_v = panel.padding_v * scale

        self.title_height = 0
        if panel.title:
            self.title_height = TITLE_FONT_SIZE + 2 * TITLE_PADDING_V

        self.text_area_x1 = self.x1 + self.pad_h
        self.text_area_x2 = self.x2 - self.pad_h
        self.text_area_y1 = self.y1 + self.pad_v + self.title_height + TITLE_AFTER_GAP
        self.text_area_y2 = self.y2 - self.pad_v
        self.text_width = self.text_area_x2 - self.text_area_x1
        self.text_height = self.text_area_y2 - self.text_area_y1

    def wrap_text(self):
        if self.text_width < 10 or self.text_height < 10:
            return []
        char_width_pt = self.panel.font_size * CHAR_WIDTH_FACTOR
        max_chars = max(1, int(self.text_width / char_width_pt))
        lines = self.panel.text.split('\n')
        wrapped = []
        for line in lines:
            if line == "":
                wrapped.append("")
            else:
                wrapped.extend(textwrap.wrap(line, width=max_chars, break_long_words=True))
        return wrapped

    def get_text_params(self):
        return {
            "text": self.panel.text,
            "font_family": self.panel.font_family,
            "font_size_pt": self.panel.font_size,
            "text_color": self.panel.text_color,
            "alignment": self.panel.alignment,
            "area": (self.text_area_x1, self.text_area_y1, self.text_width, self.text_height),
            "line_height": self.panel.font_size * LINE_HEIGHT_FACTOR,
            "wrap_lines": self.wrap_text()
        }

    def get_title_params(self):
        if not self.panel.title:
            return None
        return {
            "text": self.panel.title,
            "font_size_pt": TITLE_FONT_SIZE,
            "font_color": self.bg_color,
            "bg_color": self.panel.border_color,
            "height": self.title_height,
            "pad": self.pad_h,
            "x1": self.x1,
            "y1": self.y1,
            "polygon": self._tab_polygon()
        }

    def _tab_polygon(self):
        """Retorna os vértices do polígono da aba (sentido anti‑horário)."""
        # Largura total da parte retangular (cobre o texto + padding)
        # Precisamos calcular a largura exata do texto: usaremos uma aproximação, mas melhor medir no Cairo.
        # Para o layout, podemos estimar com CHAR_WIDTH_FACTOR, mas o ideal é que o renderizador ajuste.
        # Aqui retornamos uma tupla de pontos baseados na largura estimada.
        # O renderizador (Cairo) pode usar a largura real medida, por isso vamos fornecer também o texto.
        # Mas para simplificar, já deixamos a largura da parte reta = text_width + 2*pad_h.
        # O polígono será:
        # 1: (x1, y1)                           topo esquerdo
        # 2: (x1 + text_w + 2*pad_h, y1)        topo direito (fim do texto)
        # 3: (x1 + text_w + 2*pad_h + SLOPE_WIDTH, y1 + self.title_height)  baixo direito estendido
        # 4: (x1, y1 + self.title_height)       baixo esquerdo
        # O valor text_w precisa ser calculado; aqui usamos estimativa:
        char_w_pt = TITLE_FONT_SIZE * CHAR_WIDTH_FACTOR
        text_w_est = len(self.panel.title) * char_w_pt
        # Garantir uma largura mínima
        text_w = text_w_est + 2 * self.pad_h   # já inclui o padding interno? Vamos adicionar pad extra para folga.
        # Na verdade, queremos que a aba cubra exatamente o texto; a largura da parte reta é text_w_medido + 2*pad.
        # Como não temos a medição exata aqui, retornamos os pontos que serão ajustados no Cairo.
        # Vamos delegar ao Cairo o cálculo real: retornar None e fazer lá.
        # Para manter a coerência, faremos o cálculo no cairo_renderer usando as métricas reais.
        return None  # O Cairo cuidará disso