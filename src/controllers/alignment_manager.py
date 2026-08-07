"""Operações de alinhamento e distribuição de painéis."""
class AlignmentManager:
    def __init__(self, designer):
        self.designer = designer

    def _after(self):
        self.designer.invalidate_background()
        self.designer.refresh_canvas()
        self.designer.update_preview()
        self.designer.history.push()

    def left(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        min_x = min(p.mm_x for p in sel)
        for p in sel:
            p.mm_x = min_x
        self._after()

    def right(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        max_x = max(p.mm_x + p.mm_w for p in sel)
        for p in sel:
            p.mm_x = max_x - p.mm_w
        self._after()

    def top(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        min_y = min(p.mm_y for p in sel)
        for p in sel:
            p.mm_y = min_y
        self._after()

    def bottom(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        max_y = max(p.mm_y + p.mm_h for p in sel)
        for p in sel:
            p.mm_y = max_y - p.mm_h
        self._after()

    def center_horizontal(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        min_x = min(p.mm_x for p in sel)
        max_x = max(p.mm_x + p.mm_w for p in sel)
        center = (min_x + max_x) / 2
        for p in sel:
            p.mm_x = center - p.mm_w / 2
        self._after()

    def center_vertical(self):
        sel = self.designer.selection.selected
        if len(sel) < 2: return
        min_y = min(p.mm_y for p in sel)
        max_y = max(p.mm_y + p.mm_h for p in sel)
        center = (min_y + max_y) / 2
        for p in sel:
            p.mm_y = center - p.mm_h / 2
        self._after()

    def distribute_horizontal(self):
        sel = self.designer.selection.selected
        if len(sel) < 3: return
        sorted_p = sorted(sel, key=lambda p: p.mm_x)
        total_w = sum(p.mm_w for p in sorted_p)
        min_x = sorted_p[0].mm_x
        max_x = sorted_p[-1].mm_x + sorted_p[-1].mm_w
        space = (max_x - min_x) - total_w
        step = space / (len(sorted_p) - 1) if len(sorted_p) > 1 else 0
        cur = min_x
        for p in sorted_p:
            p.mm_x = cur
            cur += p.mm_w + step
        self._after()

    def distribute_vertical(self):
        sel = self.designer.selection.selected
        if len(sel) < 3: return
        sorted_p = sorted(sel, key=lambda p: p.mm_y)
        total_h = sum(p.mm_h for p in sorted_p)
        min_y = sorted_p[0].mm_y
        max_y = sorted_p[-1].mm_y + sorted_p[-1].mm_h
        space = (max_y - min_y) - total_h
        step = space / (len(sorted_p) - 1) if len(sorted_p) > 1 else 0
        cur = min_y
        for p in sorted_p:
            p.mm_y = cur
            cur += p.mm_h + step
        self._after()