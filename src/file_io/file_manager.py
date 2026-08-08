import json
from ..models.panel import Panel

def save_to_file(filename, panels, guides, grid_settings):
    """Salva o projeto em formato JSON."""
    data = {
        "panels": [],
        "guides": guides,
        "canvas_bg": grid_settings.get("canvas_bg", "#FFFFFF"),
        "grid_settings": {
            "show_grid": grid_settings["show_grid"],
            "snap_to_grid": grid_settings["snap_to_grid"],
            "grid_spacing_mm": grid_settings["grid_spacing_mm"],
            "show_guides": grid_settings["show_guides"]
        }
    }
    for p in panels:
        data["panels"].append({
            "mm_x": p.mm_x,
            "mm_y": p.mm_y,
            "mm_w": p.mm_w,
            "mm_h": p.mm_h,
            "title": p.title,
            "text": p.text,
            "font_family": p.font_family,
            "font_size": p.font_size,
            "text_color": p.text_color,
            "bg_color": p.bg_color,
            "border_color": p.border_color,
            "border_width": p.border_width,
            "alignment": p.alignment,
            "padding": p.padding,
            "padding_v": p.padding_v,
            "blocks": p.blocks,
        })
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_from_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    panels = []
    for p_dict in data["panels"]:
        p = Panel(p_dict["mm_x"], p_dict["mm_y"],
                  p_dict["mm_w"], p_dict["mm_h"],
                  p_dict["text"])
        p.title = p_dict.get("title", "")
        p.font_family = p_dict.get("font_family", "Helvetica")
        p.font_size = p_dict.get("font_size", 12)
        p.text_color = p_dict.get("text_color", "#000000")
        p.bg_color = p_dict.get("bg_color", "#FFFFFF")
        p.border_color = p_dict.get("border_color", "#000000")
        p.border_width = p_dict.get("border_width", 1.0)
        p.alignment = p_dict.get("alignment", "esquerda")
        p.padding = p_dict.get("padding", 3.0)
        p.padding_v = p_dict.get("padding_v", 3.0)
        p.blocks = p_dict.get("blocks", [])
        panels.append(p)
    guides = data.get("guides", [])
    grid_settings = data.get("grid_settings", {})
    canvas_bg = data.get("canvas_bg", grid_settings.get("canvas_bg", "#FFFFFF"))
    return panels, guides, grid_settings, canvas_bg