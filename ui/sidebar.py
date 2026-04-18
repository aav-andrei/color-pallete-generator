import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image

import theme
from ui.widgets import ScrollFrame, makeButton, make_thumbnail
from core.image_processing import loadImageArray

"""
    Left sidebar - image thumbnail list with add / remove controls.
"""
class ThumbCard(tk.Frame):
    """
        One row in the sidebar representing a loaded image.
    """
    def __init__(self, parent, path: str, on_remove, **kw):
        super().__init__(parent, bg=theme.CARD_BG, **kw)
        self.path = path
        self._photo = make_thumbnail(path, theme.THUMB_SIZE)

        name = os.path.basename(path)
        short = name if len(name) <= 18 else name[:15] + "…"

        img_lbl = tk.Label(self, image=self._photo, bg=theme.CARD_BG, cursor="hand2")
        img_lbl.grid(row=0, column=0, rowspan=2, padx=(10, 8), pady=10)

        tk.Label(self, text=short, bg=theme.CARD_BG, fg=theme.TEXT_PRI,
                 font=theme.FONT_SMALL, anchor="w", wraplength=120).grid(
            row=0, column=1, sticky="sw", pady=(10, 0))

        try:
            with Image.open(path) as im:
                w, h = im.size
            size_txt = f"{w} × {h}"
        except Exception:
            size_txt = ""
        tk.Label(self, text=size_txt, bg=theme.CARD_BG, fg=theme.TEXT_MUT, font=theme.FONT_SMALL, anchor="w").grid(row=1, column=1, sticky="nw")

        rm = tk.Label(self, text="✕", bg=theme.CARD_BG, fg=theme.DANGER, font=("Segoe UI", 11, "bold"), cursor="hand2")
        rm.grid(row=0, column=2, padx=8, pady=8, sticky="ne")
        rm.bind("<Button-1>", lambda _: on_remove(self))

        self.columnconfigure(1, weight=1)

        for widget in (self, img_lbl, rm):
            widget.bind("<Enter>", lambda _: self.configure(bg=theme.CARD_HOVER))
            widget.bind("<Leave>", lambda _: self.configure(bg=theme.CARD_BG))


class Sidebar(tk.Frame):
    """
        Left panel that owns the list of loaded images.
    """
    def __init__(self, parent, on_change, **kw):
        super().__init__(parent, bg=theme.SIDEBAR_BG, width=240, **kw)
        self.pack_propagate(False)

        self.image_paths:  list[str] = []
        self.image_arrays: list = []
        self.on_change = on_change
        self._thumb_cards: list[ThumbCard] = []

        self._build()

    """
        Build function
    """
    def _build(self):
        hdr = tk.Frame(self, bg=theme.SIDEBAR_BG)
        hdr.pack(fill="x", padx=12, pady=(16, 8))
        tk.Label(hdr, text="Imagini", bg=theme.SIDEBAR_BG, fg=theme.TEXT_PRI, font=theme.FONT_HEAD).pack(side="left")
        self._count_badge = tk.Label(hdr, text="0", bg=theme.ACCENT, fg="white", font=theme.FONT_SMALL, padx=6, pady=1)
        self._count_badge.pack(side="left", padx=6)

        tk.Frame(self, bg=theme.BORDER, height=1).pack(fill="x", padx=12)

        self._scroll = ScrollFrame(self, bg=theme.SIDEBAR_BG)
        self._scroll.pack(fill="both", expand=True, pady=4)

        btn_bar = tk.Frame(self, bg=theme.SIDEBAR_BG)
        btn_bar.pack(fill="x", padx=12, pady=12)
        makeButton(btn_bar, "+ Adauga imagini", self._onAdd, primary=True).pack(fill="x", pady=2)
        makeButton(btn_bar, "✕ Sterge toate", self._onClearAll).pack(fill="x", pady=2)

    """
        Rebuild cards
    """
    def _rebuildCards(self):
        for card in self._thumb_cards:
            card.destroy()
        self._thumb_cards = []
        for path in self.image_paths:
            card = ThumbCard(self._scroll.inner, path, on_remove=self._onRemove)
            card.pack(fill="x", padx=8, pady=3)
            self._thumb_cards.append(card)
        self._count_badge.config(text=str(len(self.image_paths)))
        self.on_change()

    """
        Handle image adding
    """
    def _onAdd(self):
        paths = filedialog.askopenfilenames(
            title="Selecteaza imagini",
            filetypes=[
                ("Imagini", "*.png *.jpg *.jpeg *.bmp *.tiff *.webp"),
                ("Toate fisierele", "*.*"),
            ],
        )
        added = 0
        for p in paths:
            if p in self.image_paths:
                continue
            try:
                arr = loadImageArray(p)
                self.image_paths.append(p)
                self.image_arrays.append(arr)
                added += 1
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu s-a putut incarca:\n{p}\n{e}")
        if added:
            self._rebuildCards()

    """
        Handle image removing
    """
    def _onRemove(self, card: ThumbCard):
        idx = self.image_paths.index(card.path)
        self.image_paths.pop(idx)
        self.image_arrays.pop(idx)
        self._rebuildCards()

    def _onClearAll(self):
        if not self.image_paths:
            return
        if messagebox.askyesno("Confirmare", "Stergi toate imaginile?"):
            self.image_paths.clear()
            self.image_arrays.clear()
            self._rebuildCards()
