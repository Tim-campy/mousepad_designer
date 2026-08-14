"""Carrega ícones PNG e os disponibiliza como PhotoImage."""
import os
from PIL import Image, ImageTk

ICON_CACHE = {}
# Sobe de src/ui/ para a raiz do projeto e entra em assets/icons
ICON_DIR = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons')
# Normaliza o caminho para evitar problemas com '../'
ICON_DIR = os.path.abspath(ICON_DIR)

def load_icon(name, size=None):
    """
    Carrega um ícone PNG pelo nome (sem extensão).
    Se size for especificado (ex.: 24), redimensiona.
    """
    cache_key = (name, size)
    if cache_key in ICON_CACHE:
        return ICON_CACHE[cache_key]

    filepath = os.path.join(ICON_DIR, f"{name}.png")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Ícone não encontrado: {filepath}")

    img = Image.open(filepath)
    if size:
        img = img.resize((size, size), Image.LANCZOS)

    photo = ImageTk.PhotoImage(img)
    ICON_CACHE[cache_key] = photo
    return photo