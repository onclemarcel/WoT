import sys
from PIL import Image, ImageDraw, ImageFilter
W, H, HOR = 1216, 832, 300
im = Image.new("L", (W, H), 8); d = ImageDraw.Draw(im)
g = lambda y: int(40 + max(0, y - HOR) / (H - HOR) * 190)   # ground depth at row y
for y in range(HOR, H):
    d.line([(0, y), (W, y)], fill=g(y))
# the road: a shallow band winding from the near left into the far right, slightly sunk
road = [(0, 690), (280, 560), (520, 450), (760, 370), (850, 330), (880, 330), (830, 395), (740, 470), (580, 590), (400, 832), (0, 832)]
mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(road, fill=255)
im.paste(im.point(lambda v: max(0, v - 14)), (0, 0), mask); d = ImageDraw.Draw(im)
def trunk(x, base, w, lean=0):
    v = min(255, g(base) + 8)
    d.polygon([(x - w / 2, base), (x + w / 2, base), (x + w * 0.3 + lean, 0), (x - w * 0.3 + lean, 0)], fill=v)
for x, b, w in [(420, 380, 9), (620, 350, 7), (960, 385, 9), (330, 400, 11), (700, 345, 6), (1080, 400, 10), (560, 360, 7)]:
    trunk(x, b, w)
for x, b, w in [(250, 560, 26), (790, 480, 18), (1040, 530, 24), (140, 500, 20), (900, 450, 14)]:
    trunk(x, b, w, lean=8)
# the group, small, mid-ground, walking toward the lower left
d.rectangle([600, 452, 700, 508], fill=124)                       # cart box
for bx in (606, 640, 672):
    d.ellipse([bx, 425, bx + 28, 458], fill=126)                    # barrels
d.ellipse([640, 492, 690, 545], fill=128)                          # wheel
d.line([(600, 490), (560, 500)], fill=128, width=5)                # shafts
d.ellipse([533, 392, 553, 413], fill=128)                          # Tam: head
d.polygon([(522, 413), (562, 413), (560, 475), (524, 475)], fill=128)   # Tam: shoulders above the mare
d.line([(568, 365), (566, 562)], fill=130, width=4)                # Tam's spear
d.ellipse([465, 468, 600, 530], fill=142)                          # mare: body
d.polygon([(478, 485), (446, 430), (420, 422), (414, 442), (452, 505)], fill=142)   # neck and head
for lx in (478, 500, 560, 582):
    d.line([(lx, 520), (lx - 4, 566)], fill=142, width=8)          # legs
d.ellipse([440, 444, 463, 467], fill=158)                          # Rand: head (a head taller)
d.polygon([(432, 468), (472, 468), (476, 590), (428, 590)], fill=158)   # Rand: body
d.polygon([(470, 470), (510, 520), (500, 585), (474, 560)], fill=156)   # cloak streaming back
d.arc([408, 455, 440, 585], start=90, end=270, fill=160, width=4)      # bow
for x, b, w in [(55, 832, 80), (1160, 810, 64), (985, 700, 40)]:
    trunk(x, b, w, lean=-10)
im = im.filter(ImageFilter.GaussianBlur(3))
im.convert("RGB").save(sys.argv[1])
