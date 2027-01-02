"""One comic page of the Chapter 1 interlude's clay block-outs, panels 1-7C, laid out as the storyboard's screens A-C
(ch01-opening.md), with the storyboard's captions, and dashed placeholders for panels not yet blocked out.
For reading the panels' flow before painting.

    python clay_page.py ../panels/ch01-clay-page.png
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "..")
FARM = os.path.join(C, "locations", "al-thor-farm", "blockout")
FONT = "C:/Windows/Fonts/"


def font(name, size):
    return ImageFont.truetype(FONT + name, size)


def road_with_travellers():
    """Panel 3's view: the road view, with the travellers' 8x zoom (roadtrav) pasted back at its window."""
    road = Image.open(os.path.join(FARM, "road-clay.png")).convert("RGB")
    x0, y0, x1, y1 = 540, 460, 680, 572                               # CAMERAS["roadtrav"]["win"] in al_thor_farm.py
    trav = Image.open(os.path.join(FARM, "roadtrav-clay.png")).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
    road.paste(trav, (x0, y0))
    return road


PANELS = {   # number: (image, captions [(kind, text)])
    "1": (lambda: Image.open(os.path.join(C, "locations", "westwood-panorama", "blockout", "panorama-clay.png")),
          [("Cap", "The Wheel turns. Ages come and go; legend fades to myth."),
           ("Cap", "In one Age, a wind rose in the Mountains of Mist.")]),
    "2": (lambda: Image.open(os.path.join(FARM, "eagle-clay.png")),
          [("Cap", "Few farmed the Westwood. Tam al'Thor and his son did.")]),
    "3": (road_with_travellers, [("Cap", "The day before Bel Tine. Spring should have come a month ago.")]),
    "4": (lambda: Image.open(os.path.join(FARM, "front-clay.png")), []),
    "5": (lambda: Image.open(os.path.join(C, "panels", "5-ready", "blockout", "readyupface-clay.png")),
          [("Voice", "Instinct: No birds. No squirrels. Only the wind."), ("Voice", "Instinct: Something is watching.")]),
    "6": (lambda: Image.open(os.path.join(C, "panels", "6-back", "blockout", "back-clay.png")), []),
    "7A": (lambda: Image.open(os.path.join(C, "panels", "7a-rider", "blockout", "p7a-clay.png")),
           [("Voice", "Instinct: Hatred for everything that lives.")]),
    "7B": (lambda: Image.open(os.path.join(C, "panels", "7b-face", "blockout", "p7b-clay.png")),
           [("Voice", "Instinct: For him above all things.")]),
    "7C": (lambda: Image.open(os.path.join(C, "panels", "7c-stumble", "blockout", "p7c-clay.png")), [("SFX", "HRRNH!")]),
}
PLACEHOLDERS = {
    "8": "M, two-shot across Bela's back: Tam peering back, Rand pointing at nothing: the road behind is empty",
}

W, M, G = 1600, 30, 18                                                 # page width, margin, gutter
IW = W - 2 * M


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


BOTTOM = {"5", "7A"}                                                   # captions at the foot: at the top they hid a face


def caption_boxes(page, d, x, y, w, caps, h=0, bottom=False):
    f = font("georgia.ttf", 21 if w > 300 else 18)
    if bottom:
        sizes = [28 * len(wrap(d, text, f, min(w - 80, 460))) + 14 for _, text in caps]
        y = y + h - sum(sizes) - 8 * len(sizes) - 12 - 12
    cy = y + 12
    for kind, text in caps:
        lines = wrap(d, text, f, min(w - 80, 460))
        bw = max(d.textlength(l, font=f) for l in lines) + 24; bh = 28 * len(lines) + 14
        bx = x + 62 if cy == y + 12 and not bottom else x + 12
        fill, ink = {"Cap": ((250, 240, 205), (30, 26, 20)), "SFX": ((255, 255, 255), (150, 30, 20))}.get(kind, ((52, 40, 66), (236, 228, 246)))
        d.rectangle((bx, cy, bx + bw, cy + bh), fill=fill, outline=(20, 20, 20), width=2)
        for i, l in enumerate(lines): d.text((bx + 12, cy + 7 + 28 * i), l, font=f, fill=ink)
        cy += bh + 8


def badge(d, x, y, label):
    f = font("arialbd.ttf", 24)
    r = 21 if len(label) == 1 else 26
    d.ellipse((x + 10, y + 10, x + 10 + 2 * r, y + 10 + 2 * r), fill=(255, 255, 255), outline=(20, 20, 20), width=2)
    tw = d.textlength(label, font=f); d.text((x + 10 + r - tw / 2, y + 10 + r - 14), label, font=f, fill=(20, 20, 20))


def put(page, d, n, box):
    x, y, w, h = box
    img = PANELS[n][0]().convert("RGB").resize((w, h), Image.LANCZOS)
    page.paste(img, (x, y)); d.rectangle((x - 1, y - 1, x + w, y + h), outline=(20, 20, 20), width=3)
    caption_boxes(page, d, x, y, w, PANELS[n][1], h, n in BOTTOM); badge(d, x, y, n)
    if not PANELS[n][1] and n in ("4", "6"):
        f = font("ariali.ttf", 18); d.text((x + 64, y + 20), "silent", font=f, fill=(20, 20, 20))


def placeholder(d, n, box):
    x, y, w, h = box
    for i in range(0, 2 * (w + h), 16):                                # dashed frame
        for a, b in ((i, i + 8),):
            pts = []
            for t in (a, b):
                t %= 2 * (w + h)
                if t < w: pts.append((x + t, y))
                elif t < w + h: pts.append((x + w, y + t - w))
                elif t < 2 * w + h: pts.append((x + w - (t - w - h), y + h))
                else: pts.append((x, y + h - (t - 2 * w - h)))
            d.line(pts, fill=(120, 116, 110), width=2)
    badge(d, x, y, n)
    f = font("arial.ttf", 17 if w < 300 else 20)
    lines = wrap(d, PLACEHOLDERS[n] + " (not made)", f, w - 24)
    for i, l in enumerate(lines): d.text((x + 12, y + 70 + 24 * i), l, font=f, fill=(110, 106, 100))


def main(out):
    h1 = round(IW * 640 / 1536); h2 = round(IW * 768 / 1344)
    # screen B: 3 (wide), 4 and 5 (tall) in one row; screen C: 6 (tall), 7A (taller, 1:2), 7B over 7C (squares)
    h3 = round((IW - 2 * G) / (1216 / 832 + 2 * 832 / 1216)); w3 = round(h3 * 1216 / 832); w5 = round(h3 * 832 / 1216)
    w4 = IW - 2 * G - w3 - w5
    h6 = round((IW - 2 * G + G / 2) / (832 / 1216 + 0.5 + 0.5)); w6 = round(h6 * 832 / 1216); w7 = round(h6 / 2)
    wbc = IW - 2 * G - w6 - w7; hb = (h6 - G) // 2
    top = M + 56
    rows = [top, top + h1 + G, top + h1 + h2 + 2 * G, top + h1 + h2 + h3 + 3 * G]
    h8 = 260; rows.append(rows[3] + h6 + G)                                # panel 8: wide, a placeholder
    H = rows[4] + h8 + M + 30
    page = Image.new("RGB", (W, H), (244, 241, 234)); d = ImageDraw.Draw(page)
    d.text((M, M), "EotW Ch. 1 interlude: clay block-outs, panels 1-7C", font=font("georgiab.ttf" if os.path.exists(FONT + "georgiab.ttf") else "georgia.ttf", 30), fill=(20, 20, 20))
    put(page, d, "1", (M, rows[0], IW, h1))
    put(page, d, "2", (M, rows[1], IW, h2))
    put(page, d, "3", (M, rows[2], w3, h3)); put(page, d, "4", (M + w3 + G, rows[2], w4, h3))
    put(page, d, "5", (M + w3 + w4 + 2 * G, rows[2], w5, h3))
    put(page, d, "6", (M, rows[3], w6, h6)); put(page, d, "7A", (M + w6 + G, rows[3], w7, h6))
    bx = M + w6 + w7 + 2 * G
    put(page, d, "7B", (bx, rows[3], wbc, hb)); put(page, d, "7C", (bx, rows[3] + hb + G, wbc, h6 - hb - G))
    placeholder(d, "8", (M, rows[4], IW, h8))
    f = font("ariali.ttf", 16)
    d.text((M, H - M - 14), "Screens A (1-2), B (3-5), C (6-8) as in ch01-opening.md; captions from its Text column; cream = narrator caption, purple = Instinct voice, red = sound. Panel 3: the road view with its travellers' zoom pasted back.", font=f, fill=(90, 86, 80))
    page.save(out); print("saved", out, page.size)


if __name__ == "__main__":
    main(sys.argv[1])
