import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import theme
from ui.widgets import makeButton
from ui.sidebar import Sidebar
from ui.palette_panel import PalettePanel
from core.image_processing import extractCombinePallete
from core.export import exportPalleteImage

"""
    Main application window — wires together Sidebar, PalettePanel and the header controls.
"""
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Color Palette Generator")
        self.geometry("1180x780")
        self.minsize(900, 600)
        self.configure(bg=theme.BG)

        self._palette: list[dict] = []
        self._toast_job: str | None = None

        self._build_ui()

    """
        Build UI
    """
    def _build_ui(self):
        self._buildHeader()

        tk.Frame(self, bg=theme.ACCENT, height=2).pack(fill="x")

        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill="both", expand=True)

        self._sidebar = Sidebar(body, on_change=self._onImagesChanged)
        self._sidebar.pack(side="left", fill="y")

        tk.Frame(body, bg=theme.BORDER, width=1).pack(side="left", fill="y")

        self._palette_panel = PalettePanel(body, on_copy_single=self._onCopySingle)
        self._palette_panel.pack(side="left", fill="both", expand=True)

        self._toast = tk.Label(self, text="", bg=theme.ACCENT, fg="white", font=theme.FONT_BODY, padx=16, pady=8)

        self._status_var = tk.StringVar(value="Gata — adaugă imagini pentru a începe.")
        tk.Label(self, textvariable=self._status_var, bg=theme.CARD_BG, fg=theme.TEXT_SEC, font=theme.FONT_SMALL, anchor="w", padx=12, pady=4).pack(side="bottom", fill="x")

    """
        Build header
    """
    def _buildHeader(self):
        header = tk.Frame(self, bg=theme.SIDEBAR_BG, height=64)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🎨  Color Palette Generator", bg=theme.SIDEBAR_BG, fg=theme.TEXT_PRI, font=theme.FONT_TITLE).pack(side="left", padx=24, pady=12)

        ctrl = tk.Frame(header, bg=theme.SIDEBAR_BG)
        ctrl.pack(side="right", padx=20)

        tk.Label(ctrl, text="Culori:", bg=theme.SIDEBAR_BG, fg=theme.TEXT_SEC, font=theme.FONT_BODY).pack(side="left", padx=(0, 6))

        self._n_var = tk.IntVar(value=6)
        tk.Spinbox(ctrl, from_=2, to=20, textvariable=self._n_var, width=4, font=theme.FONT_BODY, bg=theme.CARD_BG, fg=theme.TEXT_PRI, buttonbackground=theme.CARD_BG, insertbackground=theme.TEXT_PRI, highlightthickness=1, highlightcolor=theme.ACCENT, relief="flat").pack(side="left", padx=(0, 16))

        self._gen_btn = makeButton(ctrl, "⚡  Genereaza Paleta", self._onGenerate, primary=True)
        self._gen_btn.pack(side="left", padx=4)

        makeButton(ctrl, "💾  Salveaza",  self._onSave).pack(side="left", padx=4)
        makeButton(ctrl, "📋  Copiaza HEX", self._onCopyAll).pack(side="left", padx=4)

    """
        Handle image change
    """
    def _onImagesChanged(self):
        n = len(self._sidebar.image_paths)
        if n == 0:
            self._palette_panel.clear()
            self._palette = []
        self._setStatus(
            f"{n} imagine(i) incarcata(e)." if n else
            "Nicio imagine incarcata."
        )

    """
        Generate pallete
    """
    def _onGenerate(self):
        if not self._sidebar.image_arrays:
            messagebox.showwarning("Atentie", "Adauga cel putin o imagine.")
            return
        n = self._n_var.get()
        self._setStatus("Se genereaza paleta…")
        self._gen_btn.config(text="⏳  Procesare…")
        self.update()

        arrays = list(self._sidebar.image_arrays)

        def worker():
            palette = extractCombinePallete(arrays, n)
            self.after(0, lambda: self._finishGenerate(palette, n))

        threading.Thread(target=worker, daemon=True).start()

    """
        Display success and errors on generations
    """
    def _finishGenerate(self, palette: list[dict], n: int):
        self._palette = palette
        self._palette_panel.render(palette, len(self._sidebar.image_paths))
        self._gen_btn.config(text="⚡  Genereaza Paleta")
        self._setStatus(
            f"Paleta generata cu {n} culori din "
            f"{len(self._sidebar.image_paths)} imagine(i)."
        )
        self._toastShow("Paleta generata cu succes!")

    """
        Save pallete
    """
    def _onSave(self):
        if not self._palette:
            messagebox.showwarning("Atentie", "Genereaza o paleta mai intai.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
        )
        if not path:
            return
        try:
            exportPalleteImage(self._palette, path)
            self._toastShow(f"Salvat: {path.split('/')[-1]}")
        except Exception as e:
            messagebox.showerror("Eroare la salvare", str(e))

    """
        Copy single hex
    """
    def _onCopySingle(self, hex_code: str):
        self.clipboard_clear()
        self.clipboard_append(hex_code)
        self._toastShow(f"{hex_code} copiat!")

    """
        Copy all hex codes
    """
    def _onCopyAll(self):
        if not self._palette:
            messagebox.showwarning("Atentie", "Genereaza o paleta mai intai.")
            return
        lines = [
            "{} — RGB({}, {}, {})".format(c["hex"], *c["rgb"])
            for c in self._palette
        ]
        self.clipboard_clear()
        self.clipboard_append("\n".join(lines))
        self._toastShow("Toate codurile HEX copiate!")

    """
        Set status messages
    """
    def _setStatus(self, msg: str):
        self._status_var.set(msg)

    """
        Toast show
    """
    def _toastShow(self, msg: str, ms: int = 2200):
        if self._toast_job:
            self.after_cancel(self._toast_job)
        self._toast.config(text=f"  {msg}  ")
        self._toast.place(relx=0.5, rely=0.96, anchor="center")
        self._toast_job = self.after(ms, self._toast.place_forget)
