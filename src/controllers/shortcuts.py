"""Atalhos de teclado."""
def bind_all(root, designer):
    root.bind("<Control-s>", lambda e: designer.save_project())
    root.bind("<Control-o>", lambda e: designer.load_project())
    root.bind("<Control-z>", lambda e: designer.undo())
    root.bind("<Control-y>", lambda e: designer.redo())

def bind_canvas(canvas, designer):
    canvas.bind("<Control-n>", lambda e: designer.add_panel())
    canvas.bind("<Delete>", lambda e: designer.delete_selected())
    canvas.bind("<BackSpace>", lambda e: designer.delete_selected())
    canvas.bind("<Up>", lambda e: designer.move_selected(0, -1))
    canvas.bind("<Down>", lambda e: designer.move_selected(0, 1))
    canvas.bind("<Left>", lambda e: designer.move_selected(-1, 0))
    canvas.bind("<Right>", lambda e: designer.move_selected(1, 0))
    canvas.bind("<Shift-Up>", lambda e: designer.move_selected(0, -10))
    canvas.bind("<Shift-Down>", lambda e: designer.move_selected(0, 10))
    canvas.bind("<Shift-Left>", lambda e: designer.move_selected(-10, 0))
    canvas.bind("<Shift-Right>", lambda e: designer.move_selected(10, 0))
    canvas.bind("<Control-d>", lambda e: designer.duplicate_selected())
    canvas.bind("<Control-a>", lambda e: designer.select_all())
    canvas.bind("<Escape>", lambda e: designer.deselect_all())
    canvas.config(takefocus=1)