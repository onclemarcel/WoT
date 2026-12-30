import sys
from PIL import Image, ImageDraw, ImageFilter
W, H, HOR = 1216, 832, 260
im = Image.new("L", (W, H), 8); d = ImageDraw.Draw(im)
g = lambda y: int(40 + max(0, y - HOR) / (H - HOR) * 190)
for y in range(HOR, H):
    d.line([(0, y), (W, y)], fill=g(y))
# road: from the near lower left, past the group, winding up to the right into the distance
road = [(0, 700), (200, 640), (520, 590), (800, 470), (980, 330), (1040, 280), (1070, 280), (1030, 340), (900, 480), (700, 640), (480, 832), (0, 832)]
mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(road, fill=255)
im.paste(im.point(lambda v: max(0, v - 14)), (0, 0), mask); d = ImageDraw.Draw(im)
def trunk(x, base, w, lean=0):
    v = min(255, g(base) + 8)
    d.polygon([(x - w / 2, base), (x + w / 2, base), (x + w * 0.3 + lean, 0), (x - w * 0.3 + lean, 0)], fill=v)
for x, b, w in [(470, 300, 8), (640, 290, 7), (900, 300, 8), (1120, 310, 9), (560, 285, 6), (780, 285, 6)]:
    trunk(x, b, w)
for x, b, w in [(250, 470, 22), (1000, 420, 18), (860, 380, 14)]:
    trunk(x, b, w, lean=8)
# cart, behind the mare up the road: one big wheel on the near side, barrels lying in rows
d.rectangle([760, 380, 960, 480], fill=150)
for row, y in enumerate((338, 362)):
    for i in range(4):
        bx = 768 + i * 46 + row * 10
        d.rounded_rectangle([bx, y, bx + 40, y + 44], radius=14, fill=154 + row * 2)
d.ellipse([800, 430, 900, 530], fill=156)
d.line([(760, 440), (680, 420)], fill=158, width=8)             # shafts
# Tam, far side of the mare: only head and shoulders show above her back, spear upright
d.ellipse([560, 238, 604, 284], fill=166)
d.polygon([(532, 282), (632, 282), (626, 420), (538, 420)], fill=166)
d.line([(652, 150), (648, 640)], fill=168, width=6)
# mare (Bela): withers level with Tam's shoulders, head at Rand's shoulder, heading to the lower left
d.ellipse([400, 300, 730, 485], fill=182)                         # barrel of the body
d.polygon([(470, 330), (430, 245), (385, 232), (350, 262), (372, 300), (420, 360), (450, 440)], fill=182)  # neck and head
d.polygon([(400, 236), (408, 210), (418, 240)], fill=182)        # ears
for lx in (440, 490, 650, 700):
    d.line([(lx, 460), (lx - 8, 682)], fill=182, width=20)
d.line([(728, 380), (748, 560)], fill=180, width=12)              # tail
# Rand, near side, a stride ahead of the mare's head, nearer the camera
d.ellipse([262, 236, 312, 286], fill=202)
d.polygon([(250, 288), (326, 288), (334, 560), (244, 560)], fill=202)
d.polygon([(324, 292), (380, 360), (372, 560), (334, 540)], fill=198)  # cloak streaming back
d.line([(262, 560), (250, 720)], fill=202, width=16); d.line([(316, 560), (330, 720)], fill=202, width=16)
d.arc([215, 270, 265, 560], start=90, end=270, fill=204, width=5)     # bow
for x, b, w in [(50, 832, 84), (1170, 820, 66)]:
    trunk(x, b, w, lean=-10)
im = im.filter(ImageFilter.GaussianBlur(3))
im.convert("RGB").save(sys.argv[1])
