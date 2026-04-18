import os
from PIL import Image, ImageDraw, ImageFont

# ====================
#   Font loading
# ====================
_FONT_CANDIDATES = [
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    # macOS
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial Bold.ttf",
    # Windows
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
]

def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue

    return ImageFont.load_default()

# ====================
#   Export
# ====================

"""
    Save the palette as a PNG with HEX code
"""
def exportPalleteImage(palette: list[dict], path: str) -> None:
    paletteSize = len(palette)
    width = max(1200, paletteSize * 140)
    height = 220
    sw = width // paletteSize

    _export_png(palette, path, width, height, sw)

def _textColor(dark: bool) -> tuple[int, int, int]:
    return (255, 255, 255) if dark else (20, 20, 20)

def _export_png(palette: list[dict], path: str, width: int, height: int, sw: int) -> None:
    image = Image.new("RGB", (width, height), (13, 13, 20))
    draw = ImageDraw.Draw(image)

    fontHex = _load_font(20)
    fontRGB = _load_font(13)

    for i, c in enumerate(palette):
        x0 = i * sw
        x1 = x1 = (i + 1) * sw if i < len(palette) - 1 else width
        draw.rectangle([x0, 0, x1, height], fill=c["rgb"])

        fg = _textColor(c["dark"])
        cx = (x0 + x1) // 2

        hexBox = draw.textbbox((0, 0), c["hex"], font=fontHex)
        hWidth = hexBox[2] - hexBox[0]
        hHeight = hexBox[3] - hexBox[1]
        draw.text((cx - hWidth // 2, height // 2 - hHeight - 6), c["hex"], fill=fg, font=fontHex)

        rgbText = "RGB({},{},{})".format(*c["rgb"])
        rgbBox = draw.textbbox((0, 0), rgbText, font=fontRGB)
        rWidth = rgbBox[2] - rgbBox[0]
        draw.text((cx - rWidth // 2, height // 2 + 6), rgbText, fill=fg, font=fontRGB)

    image.save(path, dpi=(150, 150))