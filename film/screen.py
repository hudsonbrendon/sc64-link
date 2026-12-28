# The game on the TV of the page (docs/img/game.png, 320 by 240): an island of a game that does not exist.
# python3 film/screen.py   (needs Pillow)
import math, pathlib, random
from PIL import Image, ImageDraw

random.seed(4)
W, H = 320, 240
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))
for y in range(150): d.line((0, y, W, y), mix((58, 130, 230), (190, 228, 250), y / 150))
for x, y, s in ((38, 40, 1.2), (232, 30, 1), (140, 62, .7), (292, 74, .8)):
    for dx, dy, r in ((-16, 4, 9), (-4, 0, 13), (11, 3, 10), (22, 6, 6)): d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), (246, 250, 255))
for y in range(118, H): d.line((0, y, W, y), mix((70, 176, 214), (24, 92, 170), (y - 118) / 100))
for _ in range(70): x, y = random.randrange(W), random.randrange(122, 200); d.line((x, y, x + random.randrange(3, 12), y), (150, 214, 236))
def hill(cx, base, w, h, a, b, n=11):   # a low-poly hill: flat triangles, lit from the left
    top = (cx, base - h); pts = [(cx - w / 2 + w * i / n, base + 5 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    mid = [(cx - w * .27 + w * .54 * i / n, base - h * .68 - 4 * math.sin(math.pi * i / n) + random.randint(-2, 2)) for i in range(n + 1)]
    for i in range(n):
        for tri in ((pts[i], pts[i + 1], mid[i]), (pts[i + 1], mid[i + 1], mid[i]), (mid[i], mid[i + 1], top)):
            d.polygon(tri, mix(a, b, min(1, max(0, i / n + random.uniform(-.1, .1)))))
hill(70, 128, 120, 46, (120, 186, 160), (70, 132, 140)); hill(280, 126, 110, 34, (130, 194, 168), (76, 140, 146))
hill(196, 160, 210, 78, (112, 204, 74), (38, 124, 58))
d.polygon((((178, 92)), (214, 92), (211, 52), (181, 52)), (226, 214, 190)); d.polygon(((198, 92), (214, 92), (211, 52), (198, 52)), (184, 164, 146))
d.polygon(((174, 53), (218, 53), (196, 24)), (214, 58, 52)); d.polygon(((196, 53), (218, 53), (196, 24)), (158, 34, 42)); d.rectangle((191, 74, 201, 92), (92, 58, 44)); d.rectangle((192, 60, 199, 66), (62, 84, 130))
d.line((196, 24, 196, 12), (240, 240, 240)); d.polygon(((196, 12), (210, 16), (196, 20)), (255, 206, 60))
hill(60, 262, 330, 92, (126, 214, 78), (40, 132, 60), 16); hill(262, 262, 260, 66, (112, 200, 70), (34, 118, 54), 14)
d.polygon(((92, 240), (146, 240), (124, 200), (116, 186), (110, 186), (112, 204)), (222, 190, 124)); d.polygon(((120, 240), (146, 240), (124, 200), (116, 186)), (198, 160, 100))
def tree(x, y, s):
    d.rectangle((x - 2 * s, y - 10 * s, x + 2 * s, y), (116, 74, 46))
    for k in range(3): r = (15 - 3 * k) * s; t = y - (8 + 9 * k) * s; d.polygon(((x - r, t), (x + r, t), (x, t - 17 * s)), (44, 146, 66)); d.polygon(((x, t), (x + r, t), (x, t - 17 * s)), (24, 104, 54))
for t in ((20, 206, 1.1), (44, 192, .8), (246, 214, 1.1), (288, 220, 1.4), (226, 128, .5), (150, 124, .5)): tree(*t)
def coin(x, y, r): d.ellipse((x - r * .75, y - r, x + r * .75, y + r), (186, 120, 20)); d.ellipse((x - r * .6, y - r * .82, x + r * .45, y + r * .8), (255, 214, 64)); d.line((x - r * .2, y - r * .45, x - r * .2, y + r * .45), (255, 246, 190), 2)
for i in range(5): coin(148 + i * 17, 176 - 20 * math.sin(math.pi * i / 4), 6)
# the player, from behind: a blue robot
x, y = 112, 200
d.ellipse((x - 17, y + 22, x + 17, y + 30), (36, 104, 48)); d.rectangle((x - 10, y + 12, x - 3, y + 26), (40, 46, 84)); d.rectangle((x + 3, y + 12, x + 10, y + 26), (30, 34, 66))
d.polygon(((x - 13, y - 6), (x + 13, y - 6), (x + 11, y + 15), (x - 11, y + 15)), (62, 108, 232)); d.polygon(((x + 2, y - 6), (x + 13, y - 6), (x + 11, y + 15), (x + 2, y + 15)), (42, 76, 178)); d.rectangle((x - 6, y - 2, x + 6, y + 8), (255, 190, 60))
d.polygon(((x - 20, y - 4), (x - 13, y - 6), (x - 12, y + 4), (x - 19, y + 9)), (240, 240, 250)); d.polygon(((x + 20, y - 14), (x + 13, y - 6), (x + 13, y + 2), (x + 23, y - 8)), (206, 210, 228))
d.polygon(((x - 14, y - 24), (x + 14, y - 24), (x + 12, y - 6), (x - 12, y - 6)), (240, 242, 250)); d.polygon(((x + 4, y - 24), (x + 14, y - 24), (x + 12, y - 6), (x + 4, y - 6)), (200, 206, 226)); d.line((x, y - 24, x, y - 32), (90, 96, 120), 2); d.ellipse((x - 3, y - 37, x + 3, y - 31), (255, 84, 84))
# lives and coins
for i in range(3): hx = 22 + i * 17; d.ellipse((hx - 7, 14, hx, 21), (240, 60, 70)); d.ellipse((hx, 14, hx + 7, 21), (240, 60, 70)); d.polygon(((hx - 7, 19), (hx + 7, 19), (hx, 27)), (240, 60, 70))
coin(268, 20, 7)
for i, rows in enumerate(("101101111001001", "111001010010010")):
    for k, on in enumerate(rows):
        if on == "1": px, py = 282 + i * 14 + k % 3 * 4, 11 + k // 3 * 4; d.rectangle((px, py, px + 3, py + 3), (255, 255, 255))
im.save(pathlib.Path(__file__).resolve().parent.parent / "docs/img/game.png", optimize=True)
