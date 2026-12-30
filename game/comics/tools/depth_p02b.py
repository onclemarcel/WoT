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
# cart, behind the mare up the road
d.rectangle([720, 400, 900, 495], fill=156)
for bx in (728, 778, 828):
    d.ellipse([bx, 352, bx + 46, 405], fill=158)
d.ellipse([790, 470, 880, 565], fill=160)
d.line([(720, 470), (650, 490)], fill=160, width=8)
# Tam, far side of the mare: head and shoulders above her back, spear upright
d.ellipse([560, 248, 602, 292], fill=166)
d.polygon([(535, 292), (628, 292), (622, 450), (541, 450)], fill=166)
d.line([(650, 170), (646, 640)], fill=168, width=6)
# mare, three-quarter, heading to the lower left
d.ellipse([420, 420, 690, 560], fill=182)
d.polygon([(450, 450), (395, 345), (350, 328), (330, 362), (380, 400), (420, 500)], fill=182)
for lx in (450, 490, 610, 650):
    d.line([(lx, 540), (lx - 8, 680)], fill=182, width=14)
d.line([(688, 470), (712, 590)], fill=180, width=10)              # tail
# Rand, near side, a stride ahead of the mare's head, nearer the camera
d.ellipse([262, 236, 312, 286], fill=202)
d.polygon([(250, 288), (326, 288), (334, 560), (244, 560)], fill=202)
d.polygon([(324, 292), (400, 380), (392, 560), (334, 540)], fill=198)  # cloak streaming back
d.line([(262, 560), (250, 720)], fill=202, width=16); d.line([(316, 560), (330, 720)], fill=202, width=16)
d.arc([215, 270, 265, 560], start=90, end=270, fill=204, width=5)     # bow
for x, b, w in [(50, 832, 84), (1170, 820, 66)]:
    trunk(x, b, w, lean=-10)
im = im.filter(ImageFilter.GaussianBlur(3))
im.convert("RGB").save(sys.argv[1])
