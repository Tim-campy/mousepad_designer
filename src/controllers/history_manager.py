"""Undo/Redo."""
import copy

class HistoryManager:
    def __init__(self, designer):
        self.designer = designer
        self.undo_stack = []
        self.redo_stack = []
        self.max_history = 50

    def push(self):
        state = {
            "panels": copy.deepcopy(self.designer.panels),
            "guides": copy.deepcopy(self.designer.grid_guides.guides)
        }
        self.undo_stack.append(state)
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self):
        if len(self.undo_stack) <= 1:
            return
        self.redo_stack.append(self.undo_stack.pop())
        prev = self.undo_stack[-1]
        self.designer.panels = copy.deepcopy(prev["panels"])
        self.designer.grid_guides.guides = copy.deepcopy(prev["guides"])
        self.designer.selection.deselect_all()
        self.designer.refresh_canvas()
        self.designer.update_preview()

    def redo(self):
        if not self.redo_stack:
            return
        state = self.redo_stack.pop()
        self.undo_stack.append(state)
        self.designer.panels = copy.deepcopy(state["panels"])
        self.designer.grid_guides.guides = copy.deepcopy(state["guides"])
        self.designer.selection.deselect_all()
        self.designer.refresh_canvas()
        self.designer.update_preview()