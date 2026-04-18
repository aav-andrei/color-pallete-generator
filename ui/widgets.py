"""
Reusable low-level Tkinter widgets and PIL helper functions.
"""
import tkinter as tk
from PIL import Image, ImageDraw, ImageOps, ImageTk
import theme

"""
Return a square, rounded-corner PhotoImage from path.
"""
def make_thumbnail(path: str, size: int = theme.THUMB_SIZE) -> ImageTk.PhotoImage:
    
    img  = Image.open(path).convert("RGBA")
    img  = ImageOps.fit(img, (size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=10, fill=255)
    img.putalpha(mask)
    return ImageTk.PhotoImage(img)

"""
Return a rounded-rect PhotoImage filled with rgb.
"""
def color_swatch_image(rgb: tuple, w: int, h: int, radius: int = 10) -> ImageTk.PhotoImage:
    img  = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=rgb + (255,))

    return ImageTk.PhotoImage(img)


"""
A vertically scrollable container.
"""
class ScrollFrame(tk.Frame):
    def __init__(self, parent, bg: str = theme.BG, **kw):
        super().__init__(parent, bg=bg, **kw)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview, width=6)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win_id = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", self._on_inner_resize)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_scroll)
        self.canvas.bind_all("<Button-4>",   self._on_scroll)
        self.canvas.bind_all("<Button-5>",   self._on_scroll)

    def _on_inner_resize(self, _):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_resize(self, e):
        self.canvas.itemconfig(self._win_id, width=e.width)

    def _on_scroll(self, e):
        if e.num == 4 or e.delta > 0:
            self.canvas.yview_scroll(-1, "units")
        else:
            self.canvas.yview_scroll(1, "units")


"""
Return a Label styled as a clickable button with hover effect.
"""
def makeButton(parent, text: str, command, primary: bool = False) -> tk.Label:
    bg = theme.ACCENT if primary else theme.CARD_BG
    fg = "white" if primary else theme.TEXT_SEC
    hbg = theme.ACCENT_DARK if primary else theme.CARD_HOVER

    btn = tk.Label(parent, text=text, bg=bg, fg=fg, font=theme.FONT_SMALL, cursor="hand2", padx=12, pady=6, relief="flat")
    btn.bind("<Button-1>", lambda _: command())
    btn.bind("<Enter>",    lambda _: btn.config(bg=hbg))
    btn.bind("<Leave>",    lambda _: btn.config(bg=bg))

    return btn
