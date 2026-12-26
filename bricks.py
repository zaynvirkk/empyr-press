"""Toy bricks, animated like stop motion: twelve pictures a second, and a new printed face for every look and every word."""
from stage import *

HOLD, EXPOSURE, GRADE = 2, .75, "AgX - Punchy"
P = 1.  # one stud; a brick is 1.2 high, a plate .4
WHITE, BLACK, RED, BLUE, NAVY, TAN, BROWN, GREY, DARK, GREEN, YELLOW, ORANGE, SKIN, SAND, CREAM = "f2efe6", "16171a", "c4170c", "1d5fb8", "16294a", "d9bd86", "5b3219", "9a9fa3", "4a4e54", "2c7a3f", "f3b91a", "e36a12", "f0b88a", "7f9c8c", "efe3c4"


def build(clip):
    abs_ = solid("abs", None, .24, coat=.15, bump=(1.3, .018), soft=.04); matte = solid("matte", None, .5); shine = solid("chrome", "d8dadd", .14, 1); glass = solid("glow", "ffd590", glow=5.)
    cache = {}

    def part(w, d, h=1.2, studs=True):
        if (w, d, h, studs) not in cache:
            bits = [(box(w - .03, d - .03, h - .012, .035), (0, 0, 0))]
            if studs:
                st = rod(.3, .2, .035, 24); bits += [(st, (x - w / 2 + .5, y - d / 2 + .5, h - .012)) for x in range(int(w)) for y in range(int(d))]
            me = join(*bits); me.materials.append(abs_); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=.6); cache[w, d, h, studs] = me
        return cache[w, d, h, studs]

    def brick(root, x, y, z, w, d, color, h=1.2, studs=True, rot=0.):
        """Placed by the middle of its foot, with the tiny wander of a hand-built model."""
        r = random.Random(f"{x:.2f}{y:.2f}{z:.2f}"); return add(part(w, d, h, studs), None, root, (x + r.uniform(-.008, .008), y + r.uniform(-.008, .008), z), (0, 0, rot + r.uniform(-.004, .004)), color)

    def wall(root, x0, x1, y, z1, colors, hole=None, seed=1):
        """Courses of real bricks, broken joints, a hole left for a window."""
        rd, z, row = random.Random(seed), 0., 0
        while z < z1 - .01:
            x = x0 - (row % 2)
            while x < x1:
                w = rd.choice((2, 2, 3, 4, 4)); a, b = max(x, x0), min(x + w, x1)
                if hole and z + 1.2 > hole[2] + .01 and z < hole[3] - .01 and b > hole[0] and a < hole[1]:
                    if a < hole[0]:
                        b = hole[0]
                    else:
                        x = hole[1] if a < hole[1] else b; continue
                if b - a >= 1:
                    brick(root, (a + b) / 2, y, z, b - a, 1, rd.choice(colors), studs=False)
                x = b
            z += 1.2; row += 1

    def floor(root, x0, x1, y0, y1, colors, size=2, seed=2):
        rd = random.Random(seed)
        for i, x in enumerate(range(x0, x1, size)):
            for j, y in enumerate(range(y0, y1, size)):
                brick(root, x + size / 2, y + size / 2, -.4, size, size, colors[(i + j) % len(colors)] if len(colors) < 3 else rd.choice(colors), .4, False)
    faces = {}

    def face(kind, eyes, mouth, mood):
        k = f"{kind}_{eyes}_{mouth}_{mood}.png"
        if k not in faces:
            me = sheet(1.16, 1.10); me.materials.append(printed("face_" + k, .3)); faces[k] = me
        return faces[k]
    head = join((box(1.42, 1.34, 1.24, .17, .36), (0, 0, 0)), (rod(.36, .2, .04, 28), (0, 0, 1.23)), (rod(.4, .16, .03, 28), (0, 0, -.12)))
    hand = join((made(lambda bm: bm.from_mesh(tube([(.23 * math.sin(a), .23 * math.cos(a) - .23, 0) for a in [math.radians(x) for x in range(35, 326, 24)]], .105, 14))), (0, 0, 0)), (rod(.13, .22, .02, 20), (0, 0, .08)))

    class Figure:
        """Stands on its own node; joints turn, nothing bends, the face is swapped."""
        def __init__(self, root, kind, body, legs, skin=SKIN, arm=None, front=None):
            self.kind, self.node = kind, empty(root); n = self.node
            self.hips = empty(n, (0, 0, 1.75)); add(box(1.9, 1.0, .38, .05), abs_, self.hips, (0, 0, -.2), color=legs, smooth=True)
            self.legs = []
            for s in (-1, 1):
                j = empty(self.hips, (s * .485, 0, 0)); add(join((box(.93, 1.0, 1.5, .06), (0, 0, -1.6)), (box(.93, 1.42, .44, .06), (0, -.2, -1.75))), abs_, j, color=legs, smooth=True); self.legs.append(j)
            self.body = empty(self.hips, (0, 0, .18)); add(box(1.98, 1.02, 1.86, .07, top=(1.5, .94)), abs_, self.body, color=body, smooth=True)
            if front:
                add(sheet(1.5, 1.72), printed(front, .3), self.body, (0, -.497, .95), (-.021, 0, 0))
            self.arms = []
            for s in (-1, 1):
                j = empty(self.body, (s * .93, 0, 1.52)); add(tube([(0, 0, 0), (s * .14, -.02, -.36), (s * .2, -.2, -.80), (s * .2, -.46, -1.08)], .27, 20), abs_, j, color=arm or body, smooth=True, sharp=60)
                w = empty(j, (s * .2, -.60, -1.22), (math.radians(-48), 0, 0)); add(hand, None, w, color=skin, smooth=True).data = self._hand(skin); self.arms.append((j, w))
            self.head = empty(self.body, (0, 0, 1.96)); add(head.copy(), abs_, self.head, color=skin, smooth=True, sharp=50); self.face = add(face(kind, "open", "m0", "calm"), None, self.head, (0, -.681, .60))

        def _hand(self, skin):
            me = hand.copy(); me.materials.clear(); me.materials.append(abs_); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            return me

        def at(self, x, y, turn=0., z=0., lean=0., sit=False):
            self.node.location, self.node.rotation_euler = (x, y, z), (0, 0, math.radians(turn)); self.body.rotation_euler = (math.radians(lean), 0, 0)
            for j in self.legs:
                j.rotation_euler = (math.radians(-88) if sit else 0, 0, 0)

        def walk(self, ph, deg=32):
            for s, j in zip((-1, 1), self.legs):
                j.rotation_euler.x = math.radians(deg * math.sin(ph) * s)
            self.node.location.z += .12 * abs(math.cos(ph))

        def arm(self, left=0., right=0., out_=(0, 0)):
            for (j, _), a, s, o in zip(self.arms, (left, right), (-1, 1), out_):
                j.rotation_euler = (math.radians(a), math.radians(-s * o), 0)

        def look(self, t=0., who=None, eyes="open", mood="calm", turn=0., nod=0., tilt=0., rest="m0"):
            a = clip.amp(who, t) if who else 0; m = rest if a < .12 else "m1" if a < .45 else "m2" if a < .85 or int(t * 12) % 3 == 0 else "m3"
            if eyes == "open" and (t * 12 + len(self.kind) * 7) % 34 < 1.5:
                eyes = "shut"
            self.face.data = face(self.kind, eyes, m, mood); self.head.rotation_euler = (math.radians(nod + (2.5 * a if who else 0)), math.radians(tilt), math.radians(turn))

    def hat(f, kind):
        h = f.head
        if kind == "cap":
            add(join((lathe([(0, .42), (.55, .42), (.80, .36), (.84, .26), (.74, .12), (.72, -.06), (0, -.06)], 40), Matrix.Diagonal((1, .96, 1, 1)))), abs_, h, (0, .02, 1.16), color=NAVY, smooth=True); add(box(1.2, .6, .08, .03, .25), abs_, h, (0, -.78, 1.10), (.18, 0, 0), BLACK, True); add(rod(.17, .06, .02, 6), solid("gold", "f0b430", .2, 1), h, (0, -.80, 1.36), (1.35, 0, 0))
        elif kind == "beanie":
            add(join((lathe([(0, .62), (.3, .58), (.58, .42), (.75, .16), (.79, -.04), (0, -.04)], 40), (0, 0, 0)), (lathe([(.70, 0), (.85, .02), (.87, .12), (.85, .22), (.70, .24)], 40), (0, 0, -.12))), abs_, h, (0, 0, 1.12), color=BLACK, smooth=True)
        elif kind == "old":
            for s in (-1, 1):
                add(box(.2, 1.1, .62, .09), abs_, h, (s * .76, .12, .42), color=WHITE, smooth=True)
            add(box(1.5, .2, .7, .09), abs_, h, (0, .68, .34), color=WHITE, smooth=True)
        elif kind == "bun":
            add(join((box(1.60, 1.36, .5, .2, .4), (0, .12, .86)), (box(1.6, .5, 1.1, .16), (0, .58, .0)), (ball(.42), (0, .52, 1.62))), abs_, h, color=BROWN, smooth=True)
            add(tube([(-.82, 0, .5), (-.8, 0, 1.3), (0, 0, 1.62), (.8, 0, 1.3), (.82, 0, .5)], .06, 10), abs_, h, color=BLACK, smooth=True); add(rod(.26, .16, .04), abs_, h, (.74, 0, .52), (0, math.pi / 2, 0), BLACK, True); add(tube([(.84, -.05, .42), (.86, -.6, .2), (.45, -.92, .12)], .04, 8), abs_, h, color=BLACK, smooth=True); add(ball(.09), abs_, h, (.42, -.93, .12), color=BLACK, smooth=True)

    # ---- the old man's living room
    room = empty(); floor(room, -12, 12, -10, 5, (BROWN, "6b3d20", "4d2a14"), 2); wall(room, -11, 11, 5, 17, ("2f5d50", "2f5d50", "2a5448", "356859"), (3, 8, 5.99, 12.1))
    for x in range(-11, 12, 4):
        brick(room, x, 4.4, 0, 4, 1, CREAM, .4, False)
    win = empty(room, (5.5, 5.0, 6)); [add(box(*s, .05), abs_, win, p, color=CREAM, smooth=True) for s, p in (((5.3, .5, .35), (0, -.3, -.2)), ((5.3, .4, .3), (0, -.2, 5.9)), ((.3, .4, 6.1), (-2.5, -.2, 0)), ((.3, .4, 6.1), (2.5, -.2, 0)), ((.2, .3, 6), (0, -.1, 0)), ((5, .3, .2), (0, -.1, 2.9)))]
    add(mesh([(-9, 14, -8), (9, 14, -8), (9, 14, 12), (-9, 14, 12)], [(0, 1, 2, 3)]), solid("night", "0d1c3f", glow=.55), win); add(rod(1.1, .2, .05, 48), solid("moon", "fff3cf", glow=3.2), win, (1.6, 12, 4.5), (math.pi / 2, 0, 0))
    for i, (x, z) in enumerate(((-6.5, 8.4), (-3.2, 9.0))):
        fr = empty(room, (x, 4.35, z)); add(box(2.6, .3, 3.0, .06), abs_, fr, color=("8a5a22", "2a1a10")[i], smooth=True); add(box(2.1, .1, 2.5, .02), abs_, fr, (0, -.17, .25), color=CREAM)
        for a, b, c_, col in (((.0, .5, 1.2), (1.1, .9), None, (RED, BLUE)[i]), ((.0, 1.35, 1.2), (.6, .55), None, SKIN), ((.0, 1.85, 1.2), (.7, .2), None, (BROWN, YELLOW)[i])):
            add(box(b[0], .12, b[1], .03), abs_, fr, (a[0], -.22, a[1] + .25), color=col, smooth=True)
    chair = empty(room, (0, 1.2, 0))
    for x, y, z, w, d, c_ in ((0, 0, 0, 6, 4, "8f1d14"), (0, 1.5, 1.2, 6, 1, RED), (0, 1.5, 2.4, 6, 1, RED), (0, 1.5, 3.6, 6, 1, RED), (0, 1.5, 4.8, 4, 1, RED), (-2.5, -.5, 1.2, 1, 3, RED), (2.5, -.5, 1.2, 1, 3, RED)):
        brick(chair, x, y, z, w, d, c_)
    brick(chair, 0, -.5, 1.2, 4, 3, "a82a1f", .4, False)
    side = empty(room, (-4.9, .6, 0)); brick(side, 0, 0, 0, 2, 2, BROWN); brick(side, 0, 0, 1.2, 2, 2, BROWN); brick(side, 0, 0, 2.4, 3, 3, "6b3d20", .4, False)
    lampn = empty(side, (0, .5, 2.8)); add(join((rod(.55, .16), (0, 0, 0)), (rod(.09, 1.9), (0, 0, .1))), solid("brass", "c99a3a", .2, 1), lampn, smooth=True); add(lathe([(.62, 2.95), (1.05, 1.75), (1.0, 1.75), (.58, 2.93)], 40), solid("shade", "ffd9a0", .6, glow=1.5), lampn, smooth=True); bulb = lamp(620, "ffb866", .35, (0, 0, 2.2), lampn)
    base = add(join((box(1.2, 1.0, .5, .12, .2), (0, 0, 0)), (rod(.34, .12), (0, -.1, .48))), abs_, side, (.6, -.7, 2.8), (0, 0, -.3), BLACK, True)
    man = Figure(room, "man", "6a7f4f", TAN, front="front_cardigan.png"); hat(man, "old")
    receiver = join((tube([(0, 0, -.62), (0, .16, -.3), (0, .16, .3), (0, 0, .62)], .12, 12), (0, 0, 0)), (rod(.23, .22, .05), Matrix.Translation((0, -.02, -.62)) @ Matrix.Rotation(1.57, 4, "X")), (rod(.23, .22, .05), Matrix.Translation((0, -.02, .62)) @ Matrix.Rotation(1.57, 4, "X")))
    phone = add(receiver, abs_, None, color=BLACK, smooth=True); phone.parent = man.node
    clock = empty(room, (.2, 4.3, 10.6)); add(join((rod(1.35, .3, .08, 48), Matrix.Rotation(math.pi / 2, 4, "X"))), abs_, clock, color=BROWN, smooth=True); add(sheet(2.4, 2.4), printed("clock.png", .4), clock, (0, -.31, 0)); hands = [add(box(w, .06, l, .02), abs_, empty(clock, (0, -.36 - i * .05, 0)), (0, 0, -.12), color=c_) for i, (w, l, c_) in enumerate(((.14, .72, BLACK), (.10, 1.0, BLACK), (.05, 1.05, RED)))]
    mug = empty(room); add(lathe([(0, .05), (.3, .05), (.36, 0), (.4, .06), (.4, .82), (.35, .84), (.33, .7), (0, .7)], 36), abs_, mug, color=WHITE, smooth=True); add(tube([(.38, 0, .66), (.66, 0, .6), (.66, 0, .28), (.38, 0, .2)], .06, 10), abs_, mug, color=WHITE, smooth=True)

    # ---- the police station
    desk = empty(None, (60, 0, 0)); floor(desk, -12, 12, -8, 6, (GREY, "868b90")); wall(desk, -11, 11, 6, 17, ("5d7f9e", "58799a", "648aaa"), seed=5)
    for x, w in ((-3, 4), (1, 4), (5, 4), (-6, 2)):
        for z in (0, 1.2):
            brick(desk, x, -2, z, w, 2, NAVY)
    for x in (-5, -1, 3, 6):
        brick(desk, x, -2, 2.4, 4 if x != 6 else 2, 3, TAN, .4, False)
    scr = empty(desk, (-3.0, -2.0, 2.8), (0, 0, math.radians(38))); add(box(2.6, .4, 2.0, .1), abs_, scr, (0, 0, .5), color=DARK, smooth=True); add(rod(.2, .6), abs_, scr, color=DARK, smooth=True); add(sheet(2.3, 1.6), solid("crt", "7fd6ff", glow=1.6), scr, (0, .215, 1.5), (0, 0, math.pi))
    for i in range(3):
        for j in range(3):
            brick(desk, -7.2 + i * 2.2, 5, j * 2.4, 2, 1, SAND, 2.4, False); add(box(.7, .12, .14, .04), shine, desk, (-7.2 + i * 2.2, 4.42, j * 2.4 + 1.5))
    sign = empty(desk, (2.2, 5.4, 10.4)); add(box(8.4, .3, 2.3, .08), abs_, sign, color=NAVY, smooth=True); add(sheet(7.8, 1.9), printed("sign_police.png", .4), sign, (0, -.16, 1.15))
    op = Figure(desk, "op", WHITE, NAVY, arm=WHITE, front="front_op.png"); hat(op, "bun"); cup = empty(desk); [add(o.data, None, cup, color=ORANGE) for o in mug.children]
    papers = [add(box(1.3, 1.7, .03, .005), abs_, desk, color=WHITE) for _ in range(7)]

    # ---- the garage
    gar = empty(None, (120, 0, 0)); floor(gar, -14, 14, -14, 8, (GREY, "a5a9ad", "8e9397"), 2, 4); wall(gar, -13, 13, 8, 19, ("8b8f94", "94989c", "7f8488"), seed=9)
    for z in (5.4, 9.0):
        for x in range(-11, 12, 4):
            brick(gar, x, 6.6, z, 4, 2, BROWN, .4, False)
    rd = random.Random(3)
    for z in (5.8, 9.4):
        x = -11.
        while x < 11:
            w = rd.choice((1, 2, 2, 3)); 
            for k in range(rd.choice((1, 1, 2))):
                brick(gar, x + w / 2, 6.4, z + k * 1.2, w, 1, rd.choice((RED, YELLOW, BLUE, GREEN, ORANGE, WHITE, TAN, SAND)))
            x += w + rd.choice((.3, 1, 1))

    def car(root, color, police=False):
        c = empty(root)
        for x in (-2.6, 2.6):
            for s in (-1, 1):
                w = empty(c, (x, s * 1.75, .85)); add(join((lathe([(.45, -.35), (.8, -.35), (.87, -.22), (.87, .22), (.8, .35), (.45, .35)], 40), Matrix.Rotation(math.pi / 2, 4, "X"))), solid("tyre", "141414", .7), w, smooth=True); add(join((rod(.5, .62, .05, 8), Matrix.Translation((0, .31, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))), shine, w)
        for x, z, w, d, h, col in ((0, .75, 8, 4, .4, DARK), (0, 1.15, 8, 4, 1.2, color), (-3, 2.35, 2, 4, .4, color if not police else WHITE), (3, 2.35, 2, 4, .4, color if not police else WHITE)):
            brick(c, x, 0, z, w, d, col, h, z > 2)
        add(box(4.0, 3.7, 1.6, .12, top=(2.9, 3.2)), solid("window", "0c1418", .05, coat=1), c, (0, 0, 2.35), smooth=True); brick(c, 0, 0, 3.95, 3, 3 if not police else 4, color if not police else WHITE, .4)
        if police:
            add(sheet(3.6, .9), printed("sign_car.png", .4), c, (0, -2.0, 1.76))
        for s in (-1, 1):
            add(rod(.3, .14, .04), solid("headlight", "fff2c8", glow=9), c, (-4.0, s * 1.3, 1.8), (0, -math.pi / 2, 0)); add(box(.12, .6, .3, .03), solid("tail", "ff1c08", glow=3), c, (4.0, s * 1.3, 1.6))
        return c
    old_car = car(gar, "1f8a8a"); old_car.location = (7.2, 3.2, 0); old_car.rotation_euler = (0, 0, math.radians(-64))
    hang = empty(gar, (-1, 0, 17.5)); add(join((rod(.05, 5.5), (0, 0, -5.4)), (lathe([(.18, -5.4), (1.4, -6.4), (1.32, -6.4), (.14, -5.5)], 40), (0, 0, 0))), abs_, hang, color=GREEN, smooth=True); add(ball(.35), glass, hang, (0, 0, -6.2)); gl = lamp(1500, "ffd08a", .4, (0, 0, -6.6), hang)
    thieves = [Figure(gar, "thief", WHITE, BLACK, front="front_stripes.png", arm=BLACK) for _ in range(3)]; [hat(f, "beanie") for f in thieves]
    tv = empty(gar); add(box(2.6, 1.5, 2.0, .12), abs_, tv, color=BROWN, smooth=True); add(box(1.9, .1, 1.5, .1), solid("tube", "2b3a36", .08, coat=1), tv, (-.2, -.76, .25), smooth=True); [add(rod(.12, .1), shine, tv, (1.02, -.74, .7 + k * .5), (math.pi / 2, 0, 0)) for k in (0, 1)]; add(tube([(0, 0, 2), (-.7, 0, 3.2)], .035, 8), shine, tv); add(tube([(0, 0, 2), (.8, 0, 3.0)], .035, 8), shine, tv)
    sack = empty(gar); add(made(lambda bm: bm.from_mesh(lathe([(0, 0), (.8, .05), (1.15, .5), (1.1, 1.1), (.6, 1.65), (.3, 1.85), (.42, 2.15), (.3, 2.2), (0, 2.1)], 40))), solid("cloth", "c9ae7c", .9, bump=(5, .5)), sack, smooth=True, sharp=80); add(sheet(.9, .9), printed("dollar.png", .9), sack, (0, -1.17, .8), (-.12, 0, 0))
    cops = [Figure(gar, "cop", "2a5cab", NAVY, front="front_cop.png") for _ in range(5)]; [hat(f, "cap") for f in cops]
    torch = []
    for f in cops[:4]:
        _, w = f.arms[1]; q = empty(w, (0, -.23, 0), (math.radians(0), 0, 0)); add(join((rod(.14, .9), (0, 0, -.5)), (rod(.22, .3), (0, 0, -.75))), abs_, q, color=BLACK, smooth=True); torch.append(q)

    # ---- the street
    road = empty(None, (180, 0, 0)); floor(road, -40, 40, -18, 6, (DARK, "51565c", "454a50"), 4, 8)
    for x in range(-40, 40, 6):
        brick(road, x, 0, 0, 3, .5, WHITE, .06, False)
    floor(road, -40, 40, 6, 10, (GREY, "8d9297"), 2, 6); rd = random.Random(12)
    x = -38.
    while x < 38:
        w, h, col = rd.choice((6, 8, 8)), rd.choice((7, 9, 11)), rd.choice(("8a3b22", TAN, "5d7f9e", SAND, "a8742c", "6a2a22")); wall(road, x, x + w - 2, 12, h * 1.2, (col,), seed=int(x))
        for i in range(int(w / 2) - 1):
            for j in range(h // 3):
                lit = rd.random() < .45; add(box(1.2, .3, 1.7, .05), solid("lit", "ffc66e", glow=2.4) if lit else solid("dark", "141c28", .1, coat=1), road, (x + 1 + i * 2, 11.4, 2 + j * 3.2), smooth=True); add(box(1.5, .4, .2, .04), abs_, road, (x + 1 + i * 2, 11.3, 1.75 + j * 3.2), color=CREAM)
        brick(road, x + w / 2 - 1, 12, h * 1.2, w, 2, DARK, .4); x += w + .2
    cars = [car(road, NAVY, True) for _ in range(3)]; bars = []
    for c in cars:
        b = empty(c, (0, 0, 4.4)); brick(b, 0, 0, 0, 1, 4, DARK, .2, False); bars.append([(add(box(.8, 1.5, .55, .12), solid(f"beacon{s}", col, .2, glow=1.), b, (0, s * 1.1, .2), smooth=True), lamp(0, col, .4, (0, s * 1.1, 1.4), b)) for s, col in ((-1, "ff1404"), (1, "1048ff"))])
    sets = (room, desk, gar, road)
    key, fill, rim = area(0, "ffdcae", 6, 6, (0, 0, 9), (0, 0, 0)), area(0, "9db8ff", 8, 8, (0, 0, 9), (0, 0, 0)), area(0, "ffffff", 3, 6, (0, 0, 9), (0, 0, 0)); red, blu, beam = spot(0, "ff1404", 70, .5, (0, 0, 9), (0, 0, 0)), spot(0, "1048ff", 70, .5, (0, 0, 9), (0, 0, 0)), spot(0, "f4f8ff", 34, .3, (0, 0, 9), (0, 0, 0))
    wob = lambda t, s=0, a=1.: a * noise.noise(Vector((int(t * 12) * .31, s * 5.1, 0)))  # the small unrest of things moved by hand

    def light(x, k=(0, "ffdcae"), f=(0, "9db8ff"), r=(0, "ffffff"), kl=(-7, -9, 11), fl=(9, -12, 7), rl=(5, 4, 12), at=(0, 0, 4)):
        for o, (p, c), l in ((key, k, kl), (fill, f, fl), (rim, r, rl)):
            o.data.energy, o.data.color = p, rgb(c)[:3]; aim(o, (x + l[0], l[1], l[2]), (x + at[0], at[1], at[2]))
        for o in (red, blu, beam):
            o.data.energy = 0

    def hold_phone(on):  # the receiver at his ear, or back on its rest
        if on:
            phone.parent = man.head; phone.location, phone.rotation_euler = (.90, -.16, .42), (math.radians(24), math.radians(-4), math.radians(-12))
        else:
            phone.parent = base; phone.location, phone.rotation_euler = (0, -.1, .80), (math.radians(90), math.radians(90), 0)

    def at_home(t, up):
        man.at(0, .5, 0, .55, 0, sit=True); hold_phone(up); bulb.data.energy = 620 + 12 * wob(t, 3); light(0, (1500, "ffcf94"), (420, "8fa9ff"), (1100, "7fa4ff"), rl=(7, 4.2, 11)); world("1a2038", .9); mug.location = (2.5, -.2, 2.62); man.node.rotation_euler.z = math.radians(wob(t, 1, 1.2))
        for j, d in zip(hands, (330, 285 + t * 2, int(t) * 30)):
            j.parent.rotation_euler = (0, math.radians(d), 0)

    def whisper(t, s):
        at_home(t, True); man.arm(-32 + wob(t, 2, 3), -128, (6, 12)); man.look(t, "man", "left" if clip.wd("a", 2) - .1 < t < clip.wd("a", 5) else "open", "worry", -8 + 10 * seg(t, clip.wd("a", 1), clip.wd("a", 2)), 2, wob(t, 4, 2)); shoot(mix((1.8, -14.5, 7.2), (1.2, -12.6, 6.6), s / 2.2), (-.2, 0, 5.6), 62, .55, (0, -.3, 5.4))

    def loot(t, s):
        light(120, (900, "ffd9a0"), (700, "6f8fe0"), (800, "8fb0ff")); world("10182c", .9); hang.rotation_euler = (0, math.radians(7 * math.sin(s * 3.2)), 0); gl.data.energy = 1500; ph = int(t * 12) * .62
        a, b, c = thieves; a.at(-3.2 + s * 1.1, -1.2, 62); a.walk(ph, 24); a.arm(-72, -72); a.look(t, None, "right", "worry", 18); tv.parent = a.body; tv.location, tv.rotation_euler = (0, -2.05, .3), (0, 0, 0)
        b.at(1.6 + s * .8, 1.4, 50); b.walk(ph + 1.4, 26); b.arm(-150, -20, (0, 10)); b.look(t, None, "left", "calm", -20); sack.parent = b.body; sack.location, sack.rotation_euler = (-.9, 1.35, .4), (math.radians(-14), 0, 0); c.at(-.6, 4.2, 12); c.arm(-168, -168, (8, 8)); c.look(t, None, "open", "worry", 30 * math.sin(s * 4))
        shoot(mix((116.4, -20, 8.0), (118.0, -18.6, 7.4), s / 1.8), (120, 0, 4.6), 52, .6, (119, -1.4, 4))

    def desk_at(t):
        light(60, (1300, "fff1dc"), (600, "bcd2ff"), (700, "ffffff")); world("27323f", 1.); op.at(.6, .6, 0, .3); cup.location = (3.0, -2.4, 2.8); cup.rotation_euler = (0, 0, .4)
        for i, p in enumerate(papers):
            p.location, p.rotation_euler = (-.6 + wob(0, i, .5), -2.5, 2.82 + i * .035), (0, 0, wob(0, i + 9, .5))

    def nobody(t, s):
        desk_at(t); op.arm(-62, -48 + 8 * math.sin(s * 5) * (s < 1.2), (4, 10)); op.look(t, "op", "half", "bored", 9 * math.sin(s * 1.1), 3, 7 + wob(t, 2, 2)); shoot(mix((1.2, -15.5, 6.6), (.9, -14.2, 6.2), s / 2.9), (.35, 0, 5.35), 62, .6, (.6, -.2, 5.2)); bpy.context.scene.camera.location.x += 60; bpy.context.scene.camera.data.dof.focus_distance = 14.2

    def okay(t, s):
        down = t > clip.t1("c") + .24; at_home(t, not down); k = out(seg(t, clip.t1("c") + .05, clip.t1("c") + .4)); man.arm(-32 * (1 - k) - 46 * k, -128 * (1 - k) - 34 * k, (6, 12 * (1 - k)))
        up = seg(t, clip.t1("c") + .55, clip.t1("c") + .8) - seg(t, clip.t1("c") + 1.2, clip.t1("c") + 1.4); man.look(t, "man", "right" if up > .4 else "open", "calm", -10 * up, -12 * up, 0); shoot(mix((.4, -19.5, 8.2), (.2, -18.4, 8.0), s / 2.1), (0, 0, 6.6), 56, .6, (0, -.3, 5.4))

    def again(t, s):
        at_home(t, True); shot = t > clip.wd("d", 8) - .1; man.arm(-32 + wob(t, 2, 3), -128, (6, 12)); man.look(t, "man", "open", "sly" if shot else "calm", -6, 2, -6 * seg(t, clip.wd("d", 8) - .1, clip.wd("d", 8) + .1), rest="smile" if shot else "m0"); k = io(seg(t, clip.wd("d", 7), clip.wd("d", 9))); shoot(mix((1.2, -13.8, 6.4), (.7, -8.6, 5.7), k), mix((-.1, 0, 5.7), (.12, 0, 5.45), k), 62, .5, (0, -.3, 5.4))

    def shock(t, s):
        desk_at(t); j = bounce(s - .12, 2.6, 5) * .5; op.node.location.z += .7 * math.sin(math.pi * seg(s, .1, .36)); op.arm(-165 * seg(s, .08, .2), -165 * seg(s, .08, .2), (24, 24)); op.look(t, None, "wide", "worry", 0, -6, 0, "m3"); cup.rotation_euler = (0, math.radians(86 * seg(s, .15, .32)), .4)
        for i, p in enumerate(papers):
            u = max(0, s - .12); p.location = (-.6 + (i - 3) * 1.5 * u, -2.5 - 1.2 * u * (i % 3), 2.9 + (5.4 + i * .5) * u - 5.5 * u * u); p.rotation_euler = (u * 4 + i, u * 3, u * 2 + i)
        shoot((61.0, -14.4 + 2.4 * out(seg(s, .05, .3)), 6.2), (60.4, 0, 5.5), 60, .6, (60.6, -.2, 5.4))

    def chase(t, s):
        light(180, (1600, "a8bcff"), (900, "6f86d8"), (900, "7f9cff"), kl=(-9, -14, 16)); world("16224a", 1.2); f = int(t * 12)
        for i, (c, b) in enumerate(zip(cars, bars)):
            c.location = (.2 - s * 9 + i * 9.6, -3.0 + (i % 2) * 4.6, .09 * abs(math.sin(f * 1.9 + i))); c.rotation_euler = (0, math.radians(1.4 * math.sin(f * 1.3 + i)), math.radians(2 * math.sin(f * .5 + i)))
            for w in c.children[:4]:
                w.rotation_euler = (0, -f * .9, 0)
            for j, (o, l) in enumerate(b):
                on = (f // 2 + i + j) % 2; o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14 if on else .4; l.data.energy = 2600 if on else 0
        shoot((180 - 12 - s * 7, -15, 6.2), (180 + 1 - s * 8, 1, 4.4), 40, 1.2, (180 + 2 - s * 9, -3, 2.5))

    def busted(t, s):
        light(120, (120, "8fb0ff"), (300, "3c55a0"), (700, "9db8ff")); world("070c1c", .6); hang.rotation_euler = (0, math.radians(4 * math.sin(s * 3)), 0); gl.data.energy = 500; f = int(t * 12)
        for i, q in enumerate(thieves):
            q.at(-2.9 + i * 2.9, 2.2 + .5 * (i == 1), (i - 1) * -10); k = bounce(s - .12 - i * .07, 2.2, 7); q.arm(-172 * k, -172 * k, (16, 16)); q.look(t, None, "wide", "worry", 6 * math.sin(f * .9 + i * 2), -3, 0, "m3" if s < .5 else "grit"); q.node.location.z = .45 * math.sin(math.pi * seg(s, .1 + i * .07, .34 + i * .07))
        tv.parent = sack.parent = gar; tv.location, tv.rotation_euler = (-6.4, -.4, 0), (0, math.radians(0), .5); sack.location, sack.rotation_euler = (6.0, -.8, 0), (0, math.radians(8), -.2)
        for i, c in enumerate(cops[:4]):
            x = (-5.6, -2.0, 2.2, 5.8)[i]; k = out(seg(s, 0, .55)); c.at(x * lerp(1.7, 1, k), lerp(-11, -5.4 - (i % 2) * .9, k), 180 + x * 2.0); c.arm(-20, -84); c.look(t)
            if k < 1:
                c.walk(f * .9 + i, 34)
        aim(beam, (120, -16, 13), (120, 2, 4)); beam.data.energy = 16000 * min(1, s / .12); on = f // 2 % 2; aim(red, (112, -14, 9), (120, 3, 4)); aim(blu, (128, -14, 9), (120, 3, 4)); red.data.energy, blu.data.energy = 9000 * on, 12000 * (1 - on)
        shoot(mix((120.6, -25, 10.4), (120.2, -22.6, 9.6), s / 1.6), (120, 0, 4.6), 48, .9, (120, 2, 4))

    def furious(t, s):
        busted(t, 1.6 + s); c = cops[4]; c.at(0, -6.6, 0); point = out(seg(s, .05, .25)); c.arm(-26, -96 * point + wob(t, 1, 9), (8, -10)); c.look(t, "cop", "open", "angry", wob(t, 2, 9), -3 + wob(t, 5, 4), wob(t, 3, 5))
        for q in cops[:4]:
            q.node.location = (500, 0, 0)
        key.data.energy = 520; key.data.color = rgb("ffe9d0")[:3]; aim(key, (115, -16, 10), (120, -6.6, 5)); aim(beam, (126, 5, 14), (120, -6, 5)); beam.data.energy = 5000
        shoot(mix((120.9, -18.6, 5.2), (120.5, -17.2, 5.1), s / 1.6), (120.05, -6.6, 5.35), 60, .55, (120, -6.9, 5.2))

    def smug(t, s):
        at_home(t, False); sip = seg(t, clip.t1("f") + .15, clip.t1("f") + .5); man.arm(-40 - 82 * sip, -34, (-10 * sip, 8)); man.look(t, "man", "shut" if sip > .9 and s > 2.9 else "open", "sly", wob(t, 2, 3), -4 * sip, 5 - 5 * sip, rest="smile")
        bpy.context.view_layer.update(); mug.parent = None; mug.location = man.arms[0][1].matrix_world @ Vector((0, -.23, 0)) + Vector((.42, -.12, -.42 + .1 * sip)); mug.rotation_euler = (math.radians(-38 * sip), 0, math.radians(180)); bars_on = int(t * 12) // 2 % 2; aim(red, (9, 12, 9), (0, 0, 5)); aim(blu, (9, 12, 9), (0, 0, 5)); red.data.energy, blu.data.energy = 5200 * bars_on, 7000 * (1 - bars_on)
        shoot(mix((1.6, -14.6, 6.9), (1.0, -12.4, 6.3), io(seg(s, 0, 3.6))), (0, 0, 5.6), 62, .55, (0, -.3, 5.4))
    shots = [(0, whisper, room), (clip.wd("a", 5) - .05, loot, gar), (clip.t0("b") - .12, nobody, desk), (clip.t0("c") - .12, okay, room), (clip.t0("d") - .12, again, room), (clip.t1("d") + .30, shock, desk), (clip.t1("d") + 1.05, chase, road), (clip.t1("d") + 2.15, busted, gar), (clip.t0("e") - .1, furious, gar), (clip.t0("f") - .12, smug, room)]

    def pose(t):
        start, fn, place = [x for x in shots if t >= x[0]][-1]
        for s in sets:
            show(s, s is place)
        mug.parent = room
        for f in cops[:4] + cops[4:]:
            if fn is loot:
                f.node.location = (500, 0, 0)
        if fn is busted:
            cops[4].node.location = (500, 0, 0)
        show(phone, place is room); fn(t, t - start)
    return pose
