"""Barra de menus superior."""
import tkinter as tk
from tkinter import messagebox

def create_menu(root, designer):
    menubar = tk.Menu(root)
    root.config(menu=menubar)

    # Arquivo
    file_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Arquivo", menu=file_menu)
    file_menu.add_command(label="Novo Projeto", command=designer.new_project, accelerator="Ctrl+N")
    file_menu.add_command(label="Abrir...", command=designer.load_project, accelerator="Ctrl+O")
    file_menu.add_command(label="Salvar", command=designer.save_project, accelerator="Ctrl+S")
    file_menu.add_separator()
    file_menu.add_command(label="Exportar PNG...", command=designer.export_png)
    file_menu.add_command(label="Exportar PDF...", command=designer.export_pdf)
    file_menu.add_separator()
    file_menu.add_command(label="Sair", command=root.quit)

    # Editar
    edit_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Editar", menu=edit_menu)
    edit_menu.add_command(label="Desfazer", command=designer.undo, accelerator="Ctrl+Z")
    edit_menu.add_command(label="Refazer", command=designer.redo, accelerator="Ctrl+Y")
    edit_menu.add_separator()
    edit_menu.add_command(label="Selecionar Tudo", command=designer.select_all, accelerator="Ctrl+A")
    edit_menu.add_command(label="Duplicar Painel", command=designer.duplicate_selected, accelerator="Ctrl+D")
    edit_menu.add_command(label="Apagar Painel", command=designer.delete_selected, accelerator="Del")

    # Exibir
    view_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Exibir", menu=view_menu)
    view_menu.add_checkbutton(label="Mostrar Grade", variable=designer.grid_guides.show_grid,
                              command=designer.refresh_canvas)
    view_menu.add_checkbutton(label="Snap à Grade", variable=designer.grid_guides.snap_to_grid)
    view_menu.add_checkbutton(label="Mostrar Guias", variable=designer.grid_guides.show_guides,
                              command=designer.refresh_canvas)
    view_menu.add_separator()
    view_menu.add_command(label="Abrir Preview", command=designer.open_preview)

    # Ajuda
    help_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Ajuda", menu=help_menu)
    help_menu.add_command(label="Sobre", command=lambda: messagebox.showinfo("Sobre",
                            "Mousepad Cheatsheet Designer\nCriado com Python, Tkinter e Cairo.\nVersão 1.0"))