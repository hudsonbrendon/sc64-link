"""The film of the site: the SC64 Link, a Nintendo 64 with a SummerCart64, a TV, a second console and a phone.

  blender -b --factory-startup -P film/film.py -- frames 0-380 PNG_DIR [px] [samples]
  blender -b --factory-startup -P film/film.py -- hero PNG_DIR [px] [samples]      (the opening in two layers: base.png and tiles.png)
  blender -b --factory-startup -P film/film.py -- closing PNG_DIR/closing.png
  blender -b --factory-startup -P film/film.py -- camera docs/film.json            (chapters and where each screen is)
  blender -b --factory-startup -P film/film.py -- save FILE.blend

Run the first three with CASE=black and CASE=white, then film/encode.sh. 1 unit = 10 cm next to the console.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

BLUE, GREEN, RED = (mat(n, c, .35, 0, .6) for n, c in (("blue", "2E7CF6"), ("green", "2FC24B"), ("red", "EF4444")))
CASES = os.path.join(HERE, "..", "case", "multicolour")
LOGO = {"logo_blue.stl": BLUE, "logo_green.stl": GREEN, "logo_red.stl": RED}
dev, base, lid, board = dongle(CASES, LOGO, lid_file="lid_plain.stl", led="FFFFFF")

# ---------- the console (26 x 19 x 7.3 cm) ----------
DARK, PORT = mat("dark", "17181C", .6), mat("port", "B9BCC4", .5)


def smooth(x, a, b): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


# seen from above, the right half, back to front: the two front corners are the feet that come forward
HALF = [(0, .94), (.6, .95), (1.1, .94), (1.25, .86), (1.3, .7), (1.31, .3), (1.32, -.1), (1.34, -.5), (1.34, -.78), (1.25, -.97), (1.06, -1.04), (.87, -.99), (.77, -.85), (.68, -.77), (.5, -.77), (.25, -.8)]
PLAN = [(p.x, p.y) for p in spline([Vector((x, y, 0)) for x, y in [(-.25, -.8), (0, -.81)] + HALF[::-1] + [(-x, y) for x, y in HALF[1:]] + [(0, -.81), (.25, -.8)]], 10)[10:-10]][:-1]


def front(x): return min(y for px, y in PLAN if abs(px - x) < .03)


def top(x, y):
    """how high the top is: a hump in the middle, wings at the sides, all of it falling to the front"""
    back = smooth(y, -.3, .3)                                         # it is wider at the back, where the cartridge goes
    hump = 1 - smooth(abs(x), .42 + .3 * back, .98 + .2 * back)
    return .45 + .24 * hump - .07 * smooth(-y, .2, .95) * (1 + hump) - .03 * smooth(y, .5, .95)


def shell(name, k, z0, z1, m, parent, r=.05):
    """the outline standing up from z0 to z1 (a height, or a function of x and y) with a rounded top"""
    n, rings, h = len(PLAN), [], z1 if callable(z1) else (lambda x, y: z1)
    at = lambda s, d, x, y: (x * s, y * s, h(x * s, y * s) - d)
    P = [(x * k, y * k) for x, y in PLAN]
    rings.append([(x * .985, y * .985, z0) for x, y in P]); rings.append([(x, y, z0 + .015) for x, y in P])
    for i in range(7): a = pi / 2 * i / 6; rings.append([at(1 - r / 1.1 * (1 - cos(a)), r * (1 - sin(a)), x, y) for x, y in P])
    for s in [.92, .88, .84] + [.8 - .04 * i for i in range(20)]: rings.append([at(s, 0, x, y) for x, y in P])
    v = [q for ring in rings for q in ring] + [(0, 0, h(0, 0))]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    f += [((len(rings) - 1) * n + i, (len(rings) - 1) * n + (i + 1) % n, len(v) - 1) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.set_sharp_from_angle(angle=rad(50)); me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent)


def lying(o, x, y, lift=0., size=(1, 1, 1)):
    """puts something flat on the top of the console, following its slope"""
    e = .02; n = Vector((-(top(x + e, y) - top(x - e, y)) / 2 / e, -(top(x, y + e) - top(x, y - e)) / 2 / e, 1)).normalized()
    o.location = Vector((x, y, top(x, y))) + n * lift
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = n.to_track_quat("Z", "Y"); o.scale = size
    return o


def console(name, colour, keys, cart_colour):
    n64 = empty(name)
    body, key = mat(name + "_body", colour, .55), mat(name + "_key", keys, .5)
    shell("low", 1, 0, .2, body, n64, .02)
    shell("seam", .985, .18, .235, DARK, n64, .005)
    shell("high", .997, .222, top, body, n64)
    for x in (-.62, -.4, .4, .62):                                   # the four controller ports
        y = front(x)
        prism("ring", circle(.088, 48, x, .155), y - .022, y + .03, .012, PORT, n64, seg=3)
        prism("in", [(x + .062 * cos(t), .148 + .062 * sin(t)) for t in (pi * i / 24 for i in range(25))] + [(x - .062, .118), (x + .062, .118)], y - .0235, y - .02, .001, DARK, n64, seg=1)
        for i in range(3): prism("pin", circle(.009, 16, x - .03 + i * .03, .15), y - .027, y - .02, .002, SILVER, n64, seg=1)
    prism("plaque", rrect(.4, .26, .07, 10, 0, .24), front(0) - .012, front(0) + .05, .008, GLASS, n64, seg=3)
    prism("led", rrect(.07, .02, .008, 5, 0, .07), front(0) - .006, front(0) + .02, .003, mat(name + "_led", "FF4B4B", .4, emit=4), n64, seg=1)
    for s, tilt in ((-1, 0), (1, 0)):                                # power and reset
        pad = lying(empty("pad", n64), s * .72, -.3)
        lathe("rim", [(.105, -.02), (.105, .004), (.09, .004), (.09, -.02)], DARK, pad).scale.y = 1.35
        lathe("key", [(.088, -.02), (.088, .02), (.07, .034), (.0001, .036)], key, pad).scale.y = 1.35
    door = lying(empty("door", n64), 0, -.3)                          # the door of the memory expansion
    for w, h, m, z in ((.5, .36, DARK, -.012), (.485, .345, body, -.0095)): slab("door", w, h, .014, .05, .004, m, door, (0, 0, z))
    slab("latch", .1, .02, .004, .008, .001, DARK, door, (0, .13, .004))
    for i in range(19):                                              # the vents before the slot
        x = -.54 + i * .06; slab("vent", .026, .1, .03, .01, .002, DARK, n64, (x, .1 + .06 * (x / .54) ** 2, top(x, .1) - .026))
    slab("slot", 1.3, .27, .05, .06, .004, DARK, n64, (0, .36, top(0, .36) - .043))
    slab("flap", 1.2, .19, .05, .03, .004, PORT, n64, (0, .36, top(0, .36) - .049))
    # the cartridge: 11.6 x 7.6 x 1.9 cm, an arched top, the USB-C in its right side
    cart = empty("cart", n64)
    CART = mat(name + "_cart", cart_colour, .5)
    arch = [(-.58, 0), (.58, 0), (.58, .5)] + [(.58 * cos(t), .5 + .26 * sin(t) ** .9) for t in (pi * i / 40 for i in range(1, 40))] + [(-.58, .5)]
    prism("half", arch, -.095, -.002, .025, CART, cart); prism("half", arch, .002, .095, .025, CART, cart)
    prism("line", inset(arch, .006), -.004, .004, .0005, DARK, cart, seg=1)
    lab = [(-.4, .2), (.4, .2), (.4, .52)] + [(.4 * cos(t), .52 + .13 * sin(t)) for t in (pi * i / 30 for i in range(1, 30))] + [(-.4, .52)]
    prism("label", lab, -.0975, -.094, .001, mat(name + "_label", "F4F5F8", .4, 0, .5), cart, seg=1)
    for i, (m, w) in enumerate(((GREEN, .46), (BLUE, .34), (RED, .22))): prism("bar", rrect(w, .05, .025, 6, -.27 + w / 2, .47 - i * .085), -.0985, -.097, .0005, m, cart, seg=1)
    o = prism("usb", rrect(.085, .032, .015, 6), -.004, .01, .001, DARK, cart, (.58, 0, .43), seg=1); o.rotation_euler.z = pi / 2
    return n64, cart


IN, UP = (0, .36, .56), Vector((.58, .36, .56 + .43))                 # the cartridge in its slot, and its USB-C
HOME = Vector((1.86, -.62, .205))                                      # where the Link stands


def wire(n64):
    """the cable, from the side of the cartridge down to the Link"""
    holder = empty("cable", n64)
    P = [UP + Vector(d) for d in ((.12, 0, 0), (.3, 0, -.01), (.52, -.04, -.12), (.84, -.12, -.36), (1.25, -.22, -.72))]
    P += [HOME + Vector(d) for d in ((.62, .34, -.18), (.72, .1, -.17), (.62, .01, -.1), (.42, 0, -.07))]
    c = tube("cord", spline(P), .021, CORD, holder); c.data.splines[0].use_smooth = True
    p = empty("plug", holder, UP)
    slab("plug", .16, .11, .065, .03, .014, CORD, p, (.1, 0, -.0325)); slab("tip", .06, .085, .028, .012, .004, SILVER, p, (0, 0, -.014))
    return c, p


ps, cart = console("n64", "3A3C43", "4A4D55", "8E9199")
cord, plug = wire(ps)
two, cart2 = console("n64b", "2F6FD6", "4C89EC", "8E9199")
K(cart2, 0, IN); wire(two)
dev2 = empty("link2", two, HOME); dev2.scale = (.36,) * 3; dev2.rotation_euler = (0, rad(-90), rad(-8))
for o in list(dev.children_recursive):                                # the second console has its own Link
    if o.type == "MESH" and o.parent in (base, lid):
        c = o.copy(); COL.objects.link(c); c.parent = dev2
        c.matrix_local = Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Translation((0, -34.55 * MM, -5.25 * MM)) @ o.matrix_basis

tv, tvs, tvd = television()
tvb, tvbs, _ = television()
for t in (tv, tvb): slab("stand", 3, .9, .94, .06, .02, mat("stand", "D9DCE3", .5), t, (0, .5, -1.98))
ph, phs, phd = phone()
tiles = [tile("trophy", YELLOW, SLATE), tile("wifi", CERAMIC, BLUE), tile("gamepad", mat("t_red", "E23B3B", .3, 0, .7), CERAMIC), tile("house", mat("t_green", "23A640", .3, 0, .7), CERAMIC)]
for e_ in tiles:
    for o in e_.children_recursive: o.visible_glossy = False

# ---------- the film ----------
# f, to: first and last frame; hold: screen heights it lasts; zoom: how close on a phone
CHAPTERS = [dict(id="hero", f=30, hold=.15, zoom=0.68), dict(id="link", f=76, to=116, hold=1.9, zoom=0.68), dict(id="tv", f=146, to=176, hold=1.5, zoom=0.72),
            dict(id="online", f=206, to=234, hold=2.2, zoom=0.62), dict(id="web", f=264, to=294, hold=2.4, zoom=0.92), dict(id="case", f=326, to=380, hold=2.6, zoom=0.92)]

G = -.99
AT = lambda x, y=0.: (x + HOME.x, y + HOME.y, G + .205)                # the Link beside a console that stands at x, y
# the Link lies on its side (-90): its logo reads along it
for f, p, r, s in ((0, (0, .4, 0), (0, -90, 170), 1), (30, (0, 0, .06), (-10, -78, -24), 1.14), (46, (.2, 0, .1), (-10, -78, -40), .95), (72, AT(-.55, .1), (0, -90, -14), .36), (112, AT(-.55, .1), (0, -90, -10), .36),
                   (146, AT(-.5, .1), (0, -90, -8), .36), (178, AT(-.5, .1), (0, -90, -6), .36), (204, AT(-2.47, .1), (0, -90, -6), .36), (236, AT(-2.47, .1), (0, -90, -6), .36), (254, (-3.6, -.6, -4), (0, -90, 60), .36), (255, None, None, 1e-6),
                   (291, (-.5, 0, -4), (0, -90, 120), 1e-6), (292, (-.5, 0, -4), (0, -90, 120), .9), (312, (0, 0, 0), (-4, -90, -30), 1.1), (326, (0, 0, 0), (-4, -90, -34), 1.1), (344, (0, 0, 0), (-4, -90, -40), 1.1), (360, (0, 0, 0), (-6, -84, -20), 1.12), (380, (0, 0, .02), (-10, -76, 20), 1.16)): K(dev, f, p, r, s)

# the console comes in with the Link; the cartridge goes in, the cable grows, the TV comes down
fly(ps, (42, (-.3, 2.5, -4.2), (0, 0, 60), 1), (68, (-.55, .1, G), (0, 0, 0), 1), (112, (-.55, .1, G), (0, 0, 0), 1), (146, (-.5, .1, G), (0, 0, 0), 1), (178, (-.5, .1, G), (0, 0, 0), 1), (204, (-2.47, .1, G), (0, 0, 0), 1), (236, (-2.47, .1, G), (0, 0, 0), 1), (254, (-3.2, .1, -4.6), (0, 0, -20), 1), (255, None, None, 1e-6))
fly(cart, (58, (0, .36, 3.4), (20, 0, 60), 1), (78, (0, .36, 1.5), (4, 0, 0), 1), (90, IN, (0, 0, 0), 1))
fly(plug, (88, UP + Vector((.7, -.2, .2)), (0, 0, -20), 1), (97, UP, (0, 0, 0), 1))
for f, v in ((94, 0), (112, 1)): cord.data.bevel_factor_end = v; cord.data.keyframe_insert("bevel_factor_end", frame=f)
K(cord, 94, s=1e-6); K(cord, 95, s=1)
TZ, TY = 1.06, 1.75
fly(tv, (112, (0, TY, 7.6), (0, 0, 14), 1), (138, (-.5, TY, TZ), (0, 0, 0), 1), (178, (-.5, TY, TZ), (0, 0, 0), 1), (204, (-2.47, TY, TZ), (0, 0, 0), 1), (236, (-2.47, TY, TZ), (0, 0, 0), 1), (254, (-2.4, TY, 7.6), (0, 0, -14), 1), (255, None, None, 1e-6))
fly(two, (176, (5.6, .1, G), (0, 0, -30), 1), (202, (1.23, .1, G), (0, 0, 0), 1), (236, (1.23, .1, G), (0, 0, 0), 1), (254, (3.6, .1, -4.6), (0, 0, 20), 1), (255, None, None, 1e-6))
fly(tvb, (180, (3, TY, 7.6), (0, 0, -14), 1), (204, (1.23, TY, TZ), (0, 0, 0), 1), (236, (1.23, TY, TZ), (0, 0, 0), 1), (254, (2, TY, 7.6), (0, 0, 14), 1), (255, None, None, 1e-6))
fly(ph, (234, (.4, 0, -4), (0, 10, 100), 1.12), (258, (0, 0, .02), (3, 0, 22), 1.12), (294, (0, 0, .02), (2, 0, -16), 1.12), (310, (-.6, 0, 4.2), (0, -10, -90), 1.12), (311, None, None, 1e-6))

HOVER = [((-1.36, -.7, .98), (6, -8, 26)), ((1.4, -.7, 1.04), (6, 9, -22)), ((-1.44, -.9, -.6), (8, 6, 20)), ((1.44, -.9, -.5), (6, -8, -22))]
for i, (e_, (hp, hr)) in enumerate(zip(tiles, HOVER)):
    fly(e_, (0, tuple(a * 2.3 for a in hp), (50, 40 * (-1) ** i, 100), 1), (22 + i * 2, hp, hr, 1), (34, hp, hr, 1), (48 + i * 2, tuple(a * 2.6 for a in hp), (30, 40 * (-1) ** i, hr[2] * 3), .9), (50 + i * 2, None, None, 1e-6))


# the case opens towards the camera (in the case's own axes: z = out of the lid) and closes again
def part(o, *steps):
    o0 = Vector((0, -34.55 * MM, -5.25 * MM))
    for f, v in steps: K(o, f, o0 + Vector(v))


part(lid, (306, (0, 0, 0)), (316, (0, -.45, .03)), (328, (0, -.3, 1.15)), (342, (0, -.3, 1.2)), (352, (0, -.45, .03)), (360, (0, 0, 0)))
part(board, (310, (0, 0, 0)), (328, (0, 0, .52)), (342, (0, 0, .55)), (352, (0, 0, 0)))

shots((0, 11, 1.2, 0), (30, 10.8, .5, 0), (72, 10.4, 3.4, -.4), (112, 9.8, 3.4, -.4), (146, 13, 1.9, .42), (178, 12.6, 1.8, .42), (206, 19.4, 2.6, .3), (234, 18.8, 2.4, .3), (262, 9.6, .5, 0), (294, 9.2, .3, 0), (326, 10.4, 1.2, 0), (344, 10, 1.2, 0), (380, 9.8, .6, 0))
for f, z in ((0, -1.3), (30, -1.3), (44, -1.3), (60, G), (238, G), (258, -14)): K(floor, f, (0, 0, z))
lights((0, DAY, .36))


def closing():
    for m in (BLUE, GREEN, RED): bsdf(m).inputs["Emission Color"].default_value = bsdf(m).inputs["Base Color"].default_value; bsdf(m).inputs["Emission Strength"].default_value = 1.6


run(CHAPTERS, {"tv": (tvs, *tvd, 113, 254), "tv2": (tvbs, *tvd, 181, 254), "phone": (phs, *phd, 235, 310)}, tiles, closing)
