import tkinter as tk

import theme
from ui.widgets import ScrollFrame, color_swatch_image

"""
    Right panel - color-strip preview and scrollable swatch list.
"""
class SwatchRow(tk.Frame):
    """
        One row displaying a single color with HEX, RGB, frequency bar and copy button.
    """
    def __init__(self, parent, color_info: dict, index: int, on_copy, **kw):
        super().__init__(parent, bg=theme.BG, **kw)
        rgb = color_info["rgb"]
        hex_ = color_info["hex"]
        pct = color_info["pct"]
        dark = color_info["dark"]

        swatch_cv = tk.Canvas(self, width=64, height=theme.SWATCH_H, bg=theme.BG, highlightthickness=0, bd=0)
        swatch_cv.pack(side="left", padx=(0, 14), pady=8)
        self._swatch_img = color_swatch_image(rgb, 64, theme.SWATCH_H, radius=12)
        swatch_cv.create_image(0, 0, image=self._swatch_img, anchor="nw")

        badge_bg = hex_
        badge_fg = "#ffffff" if dark else "#000000"
        tk.Label(swatch_cv, text=str(index + 1), bg=badge_bg, fg=badge_fg, font=("Segoe UI", 8, "bold")).place(relx=0.5, rely=0.5, anchor="center")

        info = tk.Frame(self, bg=theme.BG)
        info.pack(side="left", fill="x", expand=True)

        tk.Label(info, text=hex_, bg=theme.BG, fg=theme.TEXT_PRI, font=theme.FONT_MONO, anchor="w").pack(anchor="w")
        tk.Label(info, text="RGB({}, {}, {})".format(*rgb), bg=theme.BG, fg=theme.TEXT_SEC, font=theme.FONT_MONO_S, anchor="w").pack(anchor="w")

        bar_outer = tk.Frame(info, bg=theme.BORDER, height=4)
        bar_outer.pack(fill="x", pady=(4, 0))
        tk.Frame(bar_outer, bg=theme.ACCENT, height=4).place(relx=0, rely=0, relwidth=min(pct / 100, 1.0), relheight=1)
        tk.Label(info, text=f"{pct:.1f}%", bg=theme.BG, fg=theme.TEXT_MUT, font=theme.FONT_SMALL).pack(anchor="w")

        copy_btn = tk.Label(self, text=" Copy ", bg=theme.CARD_BG, fg=theme.TEXT_SEC, font=theme.FONT_SMALL, cursor="hand2", relief="flat", padx=6, pady=3)
        copy_btn.pack(side="right", padx=(8, 0))
        copy_btn.bind("<Button-1>", lambda _: on_copy(hex_))
        copy_btn.bind("<Enter>", lambda _: copy_btn.config(bg=theme.ACCENT, fg="white"))
        copy_btn.bind("<Leave>", lambda _: copy_btn.config(bg=theme.CARD_BG, fg=theme.TEXT_SEC))

        tk.Frame(self, bg=theme.BORDER, height=1).pack(side="bottom", fill="x")


"""
    Right-hand panel that renders the color strip and the swatch list.
"""
class PalettePanel(tk.Frame):
    def __init__(self, parent, on_copy_single, **kw):
        super().__init__(parent, bg=theme.BG, **kw)
        self._onCopySingle = on_copy_single
        self._build()

    """
        Build function
    """
    def _build(self):
        hdr = tk.Frame(self, bg=theme.BG)
        hdr.pack(fill="x", padx=24, pady=(18, 6))
        tk.Label(hdr, text="Paleta de culori", bg=theme.BG,
                 fg=theme.TEXT_PRI, font=theme.FONT_HEAD).pack(side="left")
        self._info_lbl = tk.Label(hdr, text="", bg=theme.BG, fg=theme.TEXT_MUT, font=theme.FONT_SMALL)
        self._info_lbl.pack(side="left", padx=10)

        self._strip = tk.Canvas(self, height=14, bg=theme.BG, highlightthickness=0, bd=0)
        self._strip.pack(fill="x", padx=24, pady=(0, 10))
        self._strip.bind("<Configure>", self._redrawStrip)

        tk.Frame(self, bg=theme.BORDER, height=1).pack(fill="x", padx=24)

        self._sf = ScrollFrame(self, bg=theme.BG)
        self._sf.pack(fill="both", expand=True, padx=24, pady=8)

        self._palette: list[dict] = []
        self._showEmpty()

    """
        Render function
    """
    def render(self, palette: list[dict], n_images: int):
        self._palette = palette
        self._info_lbl.config(text=f"• {len(palette)} culori • {n_images} imagine(i)")
        self._redrawStrip()
        self._rebuildSwatches()

    """
        Clear function
    """
    def clear(self):
        self._palette = []
        self._info_lbl.config(text="")
        self._strip.delete("all")
        self._rebuildSwatches()

    """
        Show no images text
    """
    def _showEmpty(self):
        self._empty = tk.Label(
            self._sf.inner,
            text="Adauga imagini si apasa\n⚡ Genereaza Paleta",
            bg=theme.BG, fg=theme.TEXT_MUT,
            font=("Segoe UI", 14), justify="center",
        )
        self._empty.pack(expand=True, pady=80)

    def _redrawStrip(self, _event=None):
        self._strip.delete("all")
        if not self._palette:
            return
        W = self._strip.winfo_width() or 600
        n = len(self._palette)
        for i, c in enumerate(self._palette):
            x0 = int(i * W / n)
            x1 = int((i + 1) * W / n)
            self._strip.create_rectangle(x0, 0, x1, 14, fill=c["hex"], outline="")

    def _rebuildSwatches(self):
        for w in self._sf.inner.winfo_children():
            w.destroy()
        if not self._palette:
            self._showEmpty()
            return
        for i, c in enumerate(self._palette):
            SwatchRow(self._sf.inner, c, i, on_copy=self._onCopySingle).pack(fill="x", pady=2)
