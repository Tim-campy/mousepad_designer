import tkinter as tk
import sys
import ctypes
from src.app.designer import CheatsheetDesigner

if __name__ == "__main__":
    # DPI awareness (Windows)
    if sys.platform.startswith('win'):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    root = tk.Tk()
    app = CheatsheetDesigner(root)
    root.mainloop()