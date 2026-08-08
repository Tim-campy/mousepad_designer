"""Tratamento de eventos do mouse."""
class EventsHandler:
    def __init__(self, designer):
        self.designer = designer
        self.drag_data = {"x": 0, "y": 0, "panel": None, "mode": None,
                          "start_mm_x": 0, "start_mm_y": 0,
                          "start_mm_w": 0, "start_mm_h": 0,
                          "guide_index": None, "guide_orientation": None}
        self.dragging_guide = None
        self.designer.canvas.bind("<Double-Button-1>", self.on_double_click)

    def on_mouse_move(self, event):
        d = self.designer
        x = d.canvas.canvasx(event.x)
        y = d.canvas.canvasy(event.y)

        guide_idx = d.grid_guides.find_guide_at(x, y)
        if guide_idx is not None:
            orient = d.grid_guides.guides[guide_idx]['orientation']
            cursor = "sb_h_double_arrow" if orient == 'v' else "sb_v_double_arrow"
            d.canvas.config(cursor=cursor)
            return

        panel, mode = d.panels_ui.find_panel_at(x, y)
        if panel and mode == "resize":
            d.canvas.config(cursor="sizing")
        else:
            d.canvas.config(cursor="")

    def on_click(self, event):
        d = self.designer
        d.canvas.focus_set()
        x = d.canvas.canvasx(event.x)
        y = d.canvas.canvasy(event.y)
        add_sel = (event.state & 0x0001) != 0

        guide_idx = d.grid_guides.find_guide_at(x, y)
        if guide_idx is not None:
            self.dragging_guide = guide_idx
            self.drag_data["guide_index"] = guide_idx
            self.drag_data["guide_orientation"] = d.grid_guides.guides[guide_idx]['orientation']
            self.drag_data["x"] = x
            self.drag_data["y"] = y
            self.drag_data["panel"] = None
            self.drag_data["mode"] = "guide"
            return

        panel, mode = d.panels_ui.find_panel_at(x, y)
        if panel:
            d.selection.select(panel, add_sel)
            self.drag_data["panel"] = panel
            self.drag_data["mode"] = mode
            self.drag_data["x"] = x
            self.drag_data["y"] = y
            self.drag_data["start_mm_x"] = panel.mm_x
            self.drag_data["start_mm_y"] = panel.mm_y
            self.drag_data["start_mm_w"] = panel.mm_w
            self.drag_data["start_mm_h"] = panel.mm_h
        else:
            if not add_sel:
                d.selection.deselect_all()

    def on_drag(self, event):
        d = self.designer
        dd = self.drag_data
        from ..canvas.canvas_manager import MOUSEPAD_WIDTH_MM, MOUSEPAD_HEIGHT_MM

        if dd["mode"] == "guide":
            idx = dd["guide_index"]
            if idx is None:
                return
            orient = dd["guide_orientation"]
            cur_x = d.canvas.canvasx(event.x)
            cur_y = d.canvas.canvasy(event.y)
            if orient == 'v':
                pos = d.px_to_mm(cur_x)
                pos = max(0, min(MOUSEPAD_WIDTH_MM, pos))
            else:
                pos = d.px_to_mm(cur_y)
                pos = max(0, min(MOUSEPAD_HEIGHT_MM, pos))
            d.grid_guides.guides[idx]['pos_mm'] = pos
            d.refresh_canvas()
            return

        if not dd["panel"]:
            return
        panel = dd["panel"]
        cur_x = d.canvas.canvasx(event.x)
        cur_y = d.canvas.canvasy(event.y)
        dx_mm = d.px_to_mm(cur_x - dd["x"])
        dy_mm = d.px_to_mm(cur_y - dd["y"])

        if dd["mode"] == "move":
            new_x = dd["start_mm_x"] + dx_mm
            new_y = dd["start_mm_y"] + dy_mm
            new_x = d.grid_guides.snap(new_x)
            new_y = d.grid_guides.snap(new_y)
            panel.mm_x = max(0, min(MOUSEPAD_WIDTH_MM - panel.mm_w, new_x))
            panel.mm_y = max(0, min(MOUSEPAD_HEIGHT_MM - panel.mm_h, new_y))
        elif dd["mode"] == "resize":
            new_w = dd["start_mm_w"] + dx_mm
            new_h = dd["start_mm_h"] + dy_mm
            new_w = d.grid_guides.snap(new_w)
            new_h = d.grid_guides.snap(new_h)
            panel.mm_w = max(20, min(MOUSEPAD_WIDTH_MM - panel.mm_x, new_w))
            panel.mm_h = max(20, min(MOUSEPAD_HEIGHT_MM - panel.mm_y, new_h))

        # Durante o arrasto, não re-renderiza o fundo Cairo
        d._needs_redraw = False
        d.refresh_canvas()

    def on_release(self, event):
        self.designer.invalidate_background()   # força atualização do fundo ao soltar
        self.designer.refresh_canvas()
        self.designer.update_preview()
        self.designer.history.push()
        self.dragging_guide = None
        self.drag_data["panel"] = None
        self.drag_data["mode"] = None
        self.drag_data["guide_index"] = None

    def on_right_click(self, event):
        self.designer.selection.deselect_all()

    def on_double_click(self, event):
        d = self.designer
        x = d.canvas.canvasx(event.x)
        y = d.canvas.canvasy(event.y)
        panel, _ = d.panels_ui.find_panel_at(x, y)
        if panel:
            d.open_rich_editor(panel)