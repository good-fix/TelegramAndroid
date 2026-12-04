#!/usr/bin/env python3
"""Generate TG You launcher icons (Material You green + paper-plane bubble)."""

from pathlib import Path
import tempfile

from PIL import Image, ImageDraw

BG = (193, 235, 180, 255)      # #C1EBB4
BUBBLE = (31, 61, 26, 255)     # #1F3D1A
PLANE = (248, 250, 242, 255)   # #F8FAF2

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "TMessagesProj" / "src" / "main" / "res"
NODPI = RES / "drawable-nodpi"

BUBBLE_BOX = (230, 260, 794, 700)
BUBBLE_RADIUS = 132
TAIL = [(292, 652), (262, 846), (470, 690)]
PLANE_MAIN = [(390, 520), (726, 420), (592, 624)]
PLANE_FOLD = [(390, 520), (536, 574), (480, 664)]
DESIGN_CX, DESIGN_CY = 512, 553

DENSITIES = {
    "mdpi": 48,
    "hdpi": 72,
    "xhdpi": 96,
    "xxhdpi": 144,
    "xxxhdpi": 192,
}


def _pt(x, y, scale, size):
    base = size / 1024.0
    return ((x - DESIGN_CX) * scale * base + size / 2, (y - DESIGN_CY) * scale * base + size / 2)


def _box(box, scale, size):
    x0, y0 = _pt(box[0], box[1], scale, size)
    x1, y1 = _pt(box[2], box[3], scale, size)
    return (x0, y0, x1, y1)


def render_glyph(size, scale, bubble_color, plane_color, cut_out_plane=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(
        _box(BUBBLE_BOX, scale, size),
        radius=BUBBLE_RADIUS * scale * (size / 1024.0),
        fill=255,
    )
    md.polygon([_pt(x, y, scale, size) for x, y in TAIL], fill=255)
    if cut_out_plane:
        md.polygon([_pt(x, y, scale, size) for x, y in PLANE_MAIN], fill=0)
        md.polygon([_pt(x, y, scale, size) for x, y in PLANE_FOLD], fill=0)
    img.paste(bubble_color, (0, 0), mask)

    if not cut_out_plane:
        plane_mask = Image.new("L", (size, size), 0)
        pd = ImageDraw.Draw(plane_mask)
        pd.polygon([_pt(x, y, scale, size) for x, y in PLANE_MAIN], fill=255)
        pd.polygon([_pt(x, y, scale, size) for x, y in PLANE_FOLD], fill=255)
        img.paste(plane_color, (0, 0), plane_mask)
    return img


def legacy_icon(size, rounded):
    ss = size * 4
    canvas = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    if rounded:
        draw.ellipse((0, 0, ss - 1, ss - 1), fill=BG)
    else:
        draw.rounded_rectangle((0, 0, ss - 1, ss - 1), radius=int(ss * 0.22), fill=BG)
    glyph = render_glyph(ss, 1.12, BUBBLE, PLANE)
    canvas.alpha_composite(glyph)
    return canvas.resize((size, size), Image.LANCZOS)


def main():
    NODPI.mkdir(parents=True, exist_ok=True)

    foreground = render_glyph(1024, 1.0, BUBBLE, PLANE).resize((432, 432), Image.LANCZOS)
    foreground.save(NODPI / "ic_tgyou_foreground.png")

    mono = render_glyph(1024, 1.0, (255, 255, 255, 255), None, cut_out_plane=True)
    mono.resize((432, 432), Image.LANCZOS).save(NODPI / "ic_tgyou_mono.png")

    for density, size in DENSITIES.items():
        folder = RES / f"mipmap-{density}"
        legacy_icon(size, rounded=False).save(folder / "ic_launcher.png")
        legacy_icon(size, rounded=True).save(folder / "ic_launcher_round.png")

    preview = legacy_icon(512, rounded=False)
    preview.save(Path(tempfile.gettempdir()) / "tgyou_icon_preview.png")
    print("icons generated")


if __name__ == "__main__":
    main()
