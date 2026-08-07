"""Gerenciamento de seleção (multi-seleção)."""
class SelectionManager:
    def __init__(self, designer):
        self.designer = designer
        self.selected = []  # lista de painéis selecionados

    @property
    def single(self):
        """Retorna o painel se apenas um estiver selecionado, senão None."""
        return self.selected[0] if len(self.selected) == 1 else None

    def select(self, panel, add=False):
        if add:
            if panel in self.selected:
                self.selected.remove(panel)
            else:
                self.selected.append(panel)
        else:
            self.deselect_all()
            self.selected.append(panel)
        self.designer.refresh_canvas()
        # Atualiza propriedades com o último selecionado
        if self.selected:
            self.designer.property_panel.update_from_panel(self.selected[-1])
        else:
            self.designer.property_panel.clear()

    def deselect_all(self):
        self.selected.clear()
        self.designer.refresh_canvas()
        self.designer.property_panel.clear()

    def select_all(self):
        self.deselect_all()
        self.selected = list(self.designer.panels)
        self.designer.refresh_canvas()
        if self.selected:
            self.designer.property_panel.update_from_panel(self.selected[-1])