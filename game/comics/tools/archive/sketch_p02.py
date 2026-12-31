import sys
from PIL import Image, ImageDraw
W, H = 1216, 832
im = Image.new("RGB", (W, H), "black"); d = ImageDraw.Draw(im)
L = dict(fill="white", width=5)
# ground and track
d.line([(0, 690), (W, 680)], **L); d.line([(0, 760), (W, 770)], width=3, fill="white")
# background trunks
for x, top in [(40, 0), (330, 0), (690, 0), (1010, 0), (1170, 0)]:
    d.line([(x, top), (x + 8, 640)], width=4, fill="white")
# cart: box, wheel, barrels, shafts
d.rectangle([140, 470, 430, 580], outline="white", width=5)
d.ellipse([210, 545, 360, 695], outline="white", width=5)
for x0 in (155, 245, 335):
    d.rounded_rectangle([x0, 385, x0 + 80, 470], radius=22, outline="white", width=5)
d.rounded_rectangle([190, 330, 250, 385], radius=14, outline="white", width=4)
d.rounded_rectangle([300, 330, 360, 385], radius=14, outline="white", width=4)
d.line([(430, 540), (620, 505)], **L); d.line([(430, 560), (620, 530)], **L)
# mare (facing right)
d.ellipse([580, 420, 870, 585], outline="white", width=5)
d.line([(830, 450), (905, 330)], **L); d.line([(865, 480), (945, 345)], **L)
d.polygon([(895, 300), (1000, 330), (1005, 375), (940, 370)], outline="white", width=5)
for x0, x1 in [(620, 610), (670, 675), (800, 795), (845, 860)]:
    d.line([(x0, 570), (x1, 690)], width=9, fill="white")
d.line([(585, 470), (560, 600)], width=6, fill="white")
# Tam, far side of the mare, near its shoulder: head, broad shoulders, legs under the belly
d.ellipse([770, 225, 830, 285], outline="white", width=5)
d.polygon([(740, 300), (860, 300), (850, 430), (750, 430)], outline="white", width=5)
d.line([(785, 585), (780, 690)], width=8, fill="white"); d.line([(820, 585), (830, 690)], width=8, fill="white")
d.line([(880, 150), (870, 690)], width=6, fill="white"); d.polygon([(872, 110), (890, 150), (868, 150)], outline="white", width=4)
# Rand, near side in front of the cart, a head taller, cloak blowing back, bow in hand
d.ellipse([488, 140, 546, 198], outline="white", width=5)
d.polygon([(480, 215), (555, 215), (565, 470), (475, 470)], outline="white", width=5)
d.polygon([(482, 215), (380, 330), (360, 520), (470, 470)], outline="white", width=4)
d.line([(495, 470), (480, 705)], width=9, fill="white"); d.line([(545, 470), (565, 705)], width=9, fill="white")
d.arc([560, 230, 680, 570], start=270, end=90, fill="white", width=6); d.line([(620, 230), (620, 570)], width=2, fill="white")
d.rectangle([465, 420, 490, 520], outline="white", width=4)
im.save(sys.argv[1])
