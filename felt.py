"""Wool and felt puppets on a little stage, animated like stop motion: twelve pictures a second, real fibres on everything."""
from stage import *

HOLD, EXPOSURE, GRADE = 2, 1.15, "AgX - Punchy"


def build(clip):
    W = lambda c, rough=.95: solid("wool" + c, c, rough, bump=(9, .6), spec=.1)
    orange, cream, red, skin, gold, teal, dark, white, blush = W("e0601c"), W("f3e4c8"), W("a81c1a"), W("e9b48e"), W("e0a02c"), W("16655c"), W("2a1a18"), W("f6f1e6"), W("d97a68")
    button = solid("button", "0b0908", .12, coat=1); mouthm = solid("mouth", "3a0a0c", .8); paper = solid("paper", "f1e6cc", .85, bump=(3, .5)); oak = solid("oak", "6b3d1e", .55, bump=(2.2, .5)); thread = solid("thread", "f8ead0", .8)
    root = empty()

    def wool(me, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=2600, l=.07, curl=.02):
        o = add(me, m, parent, loc, rot, smooth=True, sharp=70); fuzz(o, n, l, curl); return o

    # ---- the stage
    wv = lambda x: .34 * math.sin(x * 2.6) + .12 * math.sin(x * 6.1 + 1); nx, xs = 260, [-13 + 26 * i / 260 for i in range(261)]
    cur = mesh([(x, 5.2 + wv(x) * (1.15 - z / 30), z) for z in (0, 4, 8, 12, 17) for x in xs], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(4) for i in range(nx)]); back = add(cur, teal, root, smooth=True, sharp=90); fuzz(back, 9000, .06)
    for i in range(-9, 10):
        add(box(1.46, 22, .3, .03), oak, root, (i * 1.5, -5, -.3), smooth=True)
    for s in (-1, 1):  # banners
        b = add(box(1.7, .12, 6.2, .05), red, root, (s * 4.6, 4.3, 6.2), smooth=True); fuzz(b, 2600, .05); c = add(join((box(.9, .1, .5, .04), (0, 0, 0)), *[(lathe([(0, 0), (.16, 0), (0, .55)], 4), (x, .05, .45)) for x in (-.33, 0, .33)]), gold, root, (s * 4.6, 4.18, 8.4), smooth=True)
    throne = empty(root, (2.5, 2.2, 0)); wool(box(3.6, 2.6, 1.0, .18), red, throne, n=4000); wool(box(3.4, .8, 7.0, .3), red, throne, (0, 1.2, .6), n=7000); [wool(box(.7, 2.2, 2.4, .25), gold, throne, (s * 1.65, 0, .8), n=2600) for s in (-1, 1)]; [wool(ball(.42), gold, throne, (s * 1.5, 1.2, 7.7), n=900) for s in (-1, 1)]
    table = empty(root); add(rod(1.9, .26, .08, 56), oak, table, (0, 0, 2.1), smooth=True); cloth = lathe([(0, 2.42), (1.85, 2.42), (1.98, 2.36), (2.02, 1.9), (2.1, 1.1), (2.0, 1.1)], 72)
    for v in cloth.vertices:
        r = math.hypot(v.co.x, v.co.y); k = cl((2.3 - v.co.z) / 1.2); a = math.atan2(v.co.y, v.co.x); q = 1 + .07 * k * math.sin(a * 11); v.co.x *= q; v.co.y *= q; v.co.z -= .12 * k * math.sin(a * 11 + 1)
    wool(cloth, cream, table, n=8000, l=.05); trim = tube([(2.06 * math.cos(a), 2.06 * math.sin(a), 1.22) for a in [TAU * k / 24 for k in range(25)]], .09, 10); wool(trim, gold, table, n=1800, l=.05)

    class Puppet:
        """Body, head, two arms, lids and brows that act."""
        def __init__(self, kind):
            fox = self.fox = kind == "fox"; self.node = n = empty(root); self.body = b = empty(n); self.head = h = empty(b, (0, 0, 2.55 if fox else 3.0)); main = orange if fox else red; self.arms = []
            wool(lathe([(0, 0), (1.0, .02), (1.12, .3), (1.0, 1.1), (.78, 1.9), (.5, 2.5), (.2, 2.7), (0, 2.72)] if fox else [(0, 0), (1.5, .02), (1.62, .4), (1.5, 1.4), (1.14, 2.4), (.66, 3.0), (.25, 3.2), (0, 3.22)], 56), main, b, n=7000, l=.08)
            if fox:
                wool(ball(.62, (1, .5, 1.45)), cream, b, (0, -.60, 1.25), (.16, 0, 0), n=2600, l=.09); t = [(0, .6, .5), (.5, 1.5, .6), (1.4, 1.9, 1.1), (2.0, 1.8, 2.2), (2.0, 1.7, 3.0)]; self.tail = empty(b); wool(tube(t[:4], .46, 20, 1.2), orange, self.tail, n=4200, l=.2, curl=.04); wool(ball(.56, (1, 1, 1.5)), cream, self.tail, (2.02, 1.74, 2.75), (0, .1, 0), n=2400, l=.2, curl=.04)
                wool(tube([(.60 * math.cos(a), .56 * math.sin(a), 2.42) for a in [TAU * k / 16 for k in range(17)]], .19, 14), teal, b, n=2400, l=.06); wool(box(.42, .16, 1.2, .07), teal, b, (.42, -.66, 1.28), (.1, -.12, 0), n=900, l=.06)
                wool(ball(.92, (1.08, .92, .88)), orange, h, (0, 0, .62), n=5200, l=.09); [wool(ball(.5, (1, .8, .9)), cream, h, (s * .52, -.44, .40), n=1800, l=.09) for s in (-1, 1)]; wool(made(lambda bm: bm.from_mesh(tube([(0, -.5, .52), (0, -1.0, .46), (0, -1.5, .44)], .40, 24, .42))), orange, h, n=2600, l=.06); add(ball(.17, (1.15, .9, .9)), button, h, (0, -1.68, .52), smooth=True)
                self.jaw = empty(h, (0, -.55, .30)); wool(tube([(0, 0, 0), (0, -.45, -.03), (0, -.82, 0)], .27, 18, .5), cream, self.jaw, n=1500, l=.05); self.mouth = add(ball(.24, (1, 1.7, .5)), mouthm, h, (0, -1.0, .27), smooth=True)
                for s in (-1, 1):
                    e = empty(h, (s * .56, .05, 1.18), (0, s * .30, 0)); ear = lathe([(0, 0), (.42, 0), (.40, .12), (.22, .62), (.07, .98), (0, 1.02)], 28); o = wool(ear, orange, e, n=1500, l=.07); o.scale = (1, .5, 1); i = wool(lathe([(0, 0), (.24, .02), (.1, .55), (0, .66)], 20), dark, e, (0, -.15, .08), n=700, l=.05); i.scale = (1, .4, 1)
                eye, er, brow = (.40, -.74, .86), .155, (.42, -.80, 1.20)
            else:
                wool(tube([(1.58 * math.cos(a), 1.58 * math.sin(a), .22) for a in [TAU * k / 20 for k in range(21)]], .26, 14), white, b, n=5200, l=.12); wool(tube([(0, -1.60, .4), (0, -1.60, 1.3), (0, -1.28, 2.2), (0, -.8, 2.9)], .22, 14), white, b, n=2600, l=.12); wool(tube([(.80 * math.cos(a), .74 * math.sin(a), 2.98) for a in [TAU * k / 16 for k in range(17)]], .32, 14), white, b, n=3200, l=.13)
                wool(ball(1.0, (1.06, .94, 1.0)), skin, h, (0, 0, .85), n=3600, l=.05); wool(ball(.27), blush, h, (0, -1.02, .86), n=700, l=.05); [wool(ball(.26, (1, .5, 1)), blush, h, (s * .62, -.72, .66), n=500, l=.05) for s in (-1, 1)]
                self.jaw = empty(h, (0, -.35, .52)); beard = ball(.86, (1.02, .56, 1.0)); wool(beard, white, self.jaw, (0, -.28, -.42), n=4200, l=.28, curl=.06); [wool(tube([(0, -1.02, .64), (s * .34, -1.06, .58), (s * .72, -.86, .72)], .17, 14, .4), white, h, n=1100, l=.15, curl=.04) for s in (-1, 1)]; self.mouth = add(ball(.24, (1.3, .6, 1)), mouthm, h, (0, -1.12, .46), smooth=True)
                self.crown = empty(h, (0, 0, 1.58)); band = lathe([(.80, 0), (.86, .02), (.88, .5), (.82, .52), (.78, .48), (.78, 0)], 56); wool(band, gold, self.crown, n=2600, l=.045)
                for k in range(7):
                    a = TAU * k / 7 - math.pi / 2; wool(lathe([(0, 0), (.22, 0), (.04, .55), (0, .56)], 18), gold, self.crown, (.82 * math.cos(a), .82 * math.sin(a), .42), n=420, l=.045); wool(ball(.1), red if k % 2 else teal, self.crown, (.82 * math.cos(a), .82 * math.sin(a), 1.02), n=160, l=.04)
                eye, er, brow = (.38, -.86, 1.12), .15, (.42, -.92, 1.50)
            self.eyes, self.lids, self.brows = [], [], []
            for s in (-1, 1):
                add(ball(er * 1.75, (1, .5, 1)), white if not fox else cream, h, (s * eye[0], eye[1] + .03, eye[2]), smooth=True); self.eyes.append((add(ball(er, (1, .7, 1)), button, h, smooth=True), (s * eye[0], eye[1] - er * .62, eye[2])))
                l = made(lambda bm: (bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=er * 1.98), bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.001], context="VERTS"))); lid = add(l, orange if fox else skin, h, (s * eye[0], eye[1] + .02, eye[2]), smooth=True, sharp=90); lid.scale = (1, .78, 1); fuzz(lid, 900, .045); self.lids.append(lid)
                w = add(tube([(-.27, 0, 0), (0, -.03, .07), (.27, 0, 0)], .075 if fox else .13, 12), dark if fox else white, h, (s * brow[0], brow[1], brow[2]), smooth=True); fuzz(w, 700, .05 if fox else .13); self.brows.append((w, s, brow))
            for s in (-1, 1):
                j = empty(b, (s * (.62 if fox else 1.0), -.1, 2.05 if fox else 2.5)); wool(tube([(0, 0, 0), (s * .16, -.06, -.55), (s * .10, -.22, -1.15)], .25 if fox else .36, 18, .85), main, j, n=2200, l=.07)
                if not fox:
                    wool(tube([(s * .10 + .33 * math.cos(a), -.22 + .33 * math.sin(a), -1.12) for a in [TAU * k / 12 for k in range(13)]], .13, 12), white, j, n=1100, l=.1)
                wool(ball(.28, (1, 1.05, 1.1)), dark if fox else skin, j, (s * .10, -.27, -1.38), n=900, l=.05); self.arms.append(j)

        def at(self, x, y, turn=0., z=0., s=1., lean=0.):
            self.node.location, self.node.rotation_euler, self.node.scale = (x, y, z), (0, 0, math.radians(turn)), (s, s, s); self.body.rotation_euler = (math.radians(lean), 0, 0)

        def arm(self, left, right, out_=(0, 0)):
            for j, a, o, s in zip(self.arms, (left, right), out_, (-1, 1)):
                j.rotation_euler = (math.radians(a), 0, math.radians(-s * o))

        def act(self, t, who=None, gaze=(0, 0), lid=.15, mood=0., turn=0., nod=0., tilt=0., open_=None):
            """mood: -1 furious, 0 calm, 1 worried. lid: 0 wide open, 1 shut."""
            a = open_ if open_ is not None else clip.amp(who, t) if who else 0; k = int(t * 12); shut = 1 if (k + (0 if self.fox else 17)) % 38 < 1 else lid
            self.head.rotation_euler = (math.radians(nod + 1.2 * noise.noise(Vector((k * .4, 1, 0)))), math.radians(tilt), math.radians(turn)); self.jaw.rotation_euler = (math.radians(-(26 if self.fox else 11) * a), 0, 0); self.jaw.location.z = (.30 if self.fox else .52) - .14 * a; self.mouth.scale = (1, 1, .12 + 1.1 * a)
            for o, p in self.eyes:
                o.location = (p[0] + gaze[0] * .085, p[1], p[2] + gaze[1] * .07)
            for l in self.lids:
                l.rotation_euler = (math.radians(lerp(-72, 62, shut)), 0, 0)
            for w, s, p in self.brows:
                w.location = (s * p[0], p[1], p[2] + (.10 if mood > 0 else -.05 * abs(mood))); w.rotation_euler = (0, math.radians((-24 if mood < 0 else 18) * abs(mood) * s), 0)
    fox, king = Puppet("fox"), Puppet("king")

    def note(text):
        n = empty(root); me = box(1.5, 1.05, .035, .01); o = add(me, paper, n); ink = add(sheet(1.3, .86, False), printed(f"paper_{text}.png", .9), n, (0, 0, .04)); return n, ink
    (live, _), (die, dieink), (other, otherink) = note("LIVE"), note("DIE"), note("DIE"); n1 = note("DIE")[0]; folds = []
    for _ in range(2):
        f = empty(root); add(box(.78, 1.05, .05, .015), paper, f); add(box(.78, 1.05, .05, .015), paper, f, (0, 0, .055), (0, -.10, 0)); folds.append(f)
    quill = empty(root); add(tube([(0, 0, 0), (.05, .05, .7), (.22, .12, 1.5)], .035, 8), thread, quill, smooth=True); q = add(ball(.22, (1, .18, 2.6)), white, quill, (.16, .1, 1.15), (0, .16, 0), smooth=True); fuzz(q, 1600, .12)
    axes, AX = [], [(0, 6.0), (.35, 5.97), (.62, 5.82), (.82, 5.58)] + [(.95 + .40 * (1 - (k / 10) ** 2), 6.3 + 1.0 * k / 10) for k in range(-10, 11)] + [(.82, 7.02), (.62, 6.78), (.35, 6.63), (0, 6.6)]
    for s in (-1, 1):
        a = empty(root); add(rod(.11, 7.5, .04), oak, a, smooth=True); b = add(made(lambda bm: bm.from_mesh(mesh((lambda E: [(x * -s, y, z) for y in (-.07, .07) for x, z in E])(AX), [tuple(range(len(AX))), tuple(range(2 * len(AX) - 1, len(AX) - 1, -1))] + [(i, len(AX) + i, len(AX) + (i + 1) % len(AX), (i + 1) % len(AX)) for i in range(len(AX))]))), W("aeb6bd"), a); fuzz(b, 2600, .05); e = add(tube([((1.0 + .40 * (1 - (k / 10) ** 2)) * -s, 0, 6.3 + 1.0 * k / 10) for k in range(-10, 11, 2)], .085, 10), white, a, smooth=True); fuzz(e, 900, .04); axes.append(a)
    crumbs = [add(ball(.04 + .02 * (i % 3), (1.4, 1, .4), 10), paper, root) for i in range(14)]
    key, fill, rim, spotl = area(1500, "ffdfb4", 5, 5, (-6, -9, 11), (0, 0, 3)), area(420, "9fb8e8", 7, 7, (9, -10, 6), (0, 0, 3)), area(900, "ffe8c8", 4, 5, (5, 4, 11), (0, 0, 3)), spot(0, "fff0d0", 40, .5, (0, -6, 14), (0, 0, 2)); world("2a221f", .9)
    AWAY = (0, 60, 0); things = [live, die, other, n1, *folds, quill, *axes, *crumbs, table, throne]
    jig = lambda t, s, a=1.: a * noise.noise(Vector((int(t * 12) * .4, s * 3.3, 0)))
    T = clip.wd

    def furious(t, s):
        throne.location = (2.4, 2.2, 0); king.at(2.4, 1.2, -16, 1.0, 1., 4 + 3 * math.sin(s * 5)); k = out(seg(s, .0, .22)); king.arm(-100 * k + jig(t, 1, 8), -20, (-6, 14)); king.act(t, None, (-.9, -.6), .1, -1, -20, 8, jig(t, 2, 5), .25 + .45 * abs(math.sin(s * 9)))
        fox.at(-1.75, -1.6, 22, 0, .84); fox.arm(-12, -12); fox.act(t, None, (.8, .8), .0, 1, 24, -14); shoot(mix((.2, -16.8, 4.6), (.3, -15.2, 4.6), s / 2), (.55, 0, 4.2), 42, .9, (1.6, .4, 4.4))

    def chance(t, s):
        fox.at(0, -1, 4); fox.arm(-12 + jig(t, 1, 4), -12); fox.act(t, None, (math.copysign(.9, math.sin(s * 4.2)), .2), .0, 1, 10 * math.sin(s * 4.2), -2); k = bounce(s - .02, 2.4, 8)
        for i, a in enumerate(axes):
            q = (-1, 1)[i]; a.location = (q * lerp(5.5, 2.35, k), -.9, -2.4); a.rotation_euler = (0, math.radians(-q * 4), 0)
        shoot(mix((.3, -11.6, 3.9), (.1, -10.2, 3.8), s / 2), (0, -1, 3.35), 52, .7, (0, -1.8, 3.2))

    def two(t, s):
        table.location = (0, 0, 0); top = 2.52; a, b = T("b", 3), T("b", 6)
        for n, f, x, at in ((live, folds[0], -.92, a), (die, folds[1], .92, b)):
            k = seg(t, at - .04, at + .22); hop = math.sin(math.pi * seg(t, at - .1, at + .22))
            if k < .4:
                f.location = (x, -.35 + jig(0, x, .2), top + .5 * hop); f.rotation_euler = (0, 0, math.radians(-8 * x + 14 * hop))
            else:
                n.location = (x, -.35, top + .5 * hop); n.rotation_euler = (math.radians(6), 0, math.radians(-7 * x))
        pick = seg(t, T("b", 8), T("b", 8) + .2); fox.at(0, 1.5 + 0, 0, .55, .9); fox.arm(-40 - 14 * pick, -40 - 14 * pick); fox.act(t, None, (math.sin((t - T("b", 2)) * 3.1), -1), .05, .6 - .3 * pick, 8 * math.sin((t - T("b", 2)) * 3.1), 14); shoot(mix((.2, -9.4, 8.6), (.1, -8.4, 8.0), s / 4.4), (0, .25, 3.15), 50, .9, (0, -.3, 2.7))

    def cheat(t, s):
        table.location = (0, 0, 0); top = 2.52; throne.location = (0, 3.4, 0); w = T("c", 4); sneaky = t < w - .1; king.at(0, 1.5, 0, .45, 1., 9); st = seg(t, w, clip.t1("c") + .1); left = st < .5; king.arm(-58 if left else -70, -70 + jig(t, 4, 14) * (0 < st < 1), (-18, -22))
        king.act(t, None, (1 if sneaky and s < .5 else -1 if sneaky else (-.4 if left else .5), 0 if sneaky else -1), .35, -.35, (22 if s < .5 else -22) if sneaky else (-6 if left else 6), 4 if sneaky else 18, 0, .0 if sneaky else .25)
        for i, (n, ink, x) in enumerate(((die, dieink, -.92), (other, otherink, .92))):
            n.location = (x, -.45, top); n.rotation_euler = (math.radians(5), 0, math.radians(-7 * x)); k = seg(st, .5 * i, .5 * i + .42); ink.hide_render = k < .1
        quill.location = (lerp(-1.3, -.5, seg(st, 0, .42)) if left else lerp(.5, 1.3, seg(st, .5, .92)), -.55 + jig(t, 7, .25), top + .05); quill.rotation_euler = (0, math.radians(12 + jig(t, 8, 16)), 0)
        shoot(mix((.2, -9.8, 7.8), (0, -8.2, 7.6), s / 3.2), (0, .35, 3.75), 46, .9, (0, -.2, 3.2))

    def knows(t, s):
        king.at(2.5, 3.0, -22, .6, 1.); king.arm(-60, -60, (-30, -30)); king.act(t, None, (-1, -.3), .5, -.5, -14, 4, 6, .35 * abs(math.sin(s * 7))); throne.location = (2.6, 4.0, 0); dead = t > T("d", 3) - .1; fox.at(-.75, -1.4, 6); fox.arm(-50 if dead else -18, -18, (-20, 0)); fox.act(t, None, (1, .2) if not dead else (0, -.1), .42 if not dead else .1, -.2 if not dead else .9, 16 if not dead else -2, 0, 5 - 10 * seg(t, T("d", 7), T("d", 8)))
        shoot(mix((-1.3, -11.2, 3.9), (-.9, -9.2, 3.8), s / 4.6), (-.25, -1, 3.45), 52, .55, (-.7, -2.4, 3.2))

    def eats(t, s):
        table.location = (0, -2.2, -.9); grab, bite = T("e", 2), T("e", 5); k, m = io(seg(t, grab - .1, grab + .3)), io(seg(t, bite - .25, bite + .15)); chew = t > bite + .1; fox.at(0, .2, 0); fox.arm(-38 - 20 * k - 62 * m, -38, (6 * k + 10 * m, 0)); cw = .5 + .5 * math.sin((t - bite) * 20)
        fox.act(t, None, (-.5 * (1 - m), -1 + 1.2 * m), .1 if not chew else .55, -.1, -6 * (1 - m), 10 - 12 * m, 3 * cw * chew, .9 * seg(t, bite - .3, bite - .05) if not chew else .55 * cw); folds[1].location, folds[1].rotation_euler = (.8, -2.5, 1.58), (0, 0, -.1)
        if m < .99:
            folds[0].location = mix(mix((-.8, -2.5, 1.58), (-.7, -1.75, 2.3), k), (-.05, -1.78, 3.02), m); folds[0].rotation_euler = (math.radians(60 * k), math.radians(-30 * k * (1 - m)), math.radians(90 * m)); folds[0].scale = [lerp(1, .55, m)] * 3
        if chew:
            for i, c in enumerate(crumbs):
                u = (t - bite) * 1.1 - i * .085
                if 0 < u < 1:
                    c.location = ((i % 5 - 2) * .16 * (1 + u), -1.6 - .5 * u, 2.95 + .7 * u - 3.4 * u * u); c.rotation_euler = (u * 9, i, u * 5)
        shoot(mix((.5, -11.6, 4.3), (.1, -8.6, 3.9), io(seg(s, 0, 2.8))), (0, -.4, 3.25), 52, .8, (0, -1.4, 3.1))

    def shocked(t, s):
        throne.location = (0, 3.2, 0); j = math.sin(math.pi * seg(s, .02, .3)); king.at(0, 1.2, 0, .6 + .7 * j, 1., -4); king.arm(-150 + jig(t, 1, 12), -150 + jig(t, 2, 12), (18, 18)); king.act(t, "king", (0, -.2), .0, -.8, jig(t, 3, 12), -4); king.crown.location = (0, 0, 1.58 + .9 * math.sin(math.pi * seg(s, .06, .42))); king.crown.rotation_euler = (.1 * j, .25 * seg(s, .2, .42), 0); shoot((.2, -10.4 + 2.2 * out(seg(s, 0, .25)), 4.3), (0, 0, 4.3), 48, .9, (0, -.4, 4.2))

    def ate(t, s):
        table.location = (.2, -2.2, -.9); point = io(seg(t, T("g", 4), T("g", 4) + .25)); folds[1].location, folds[1].rotation_euler = (.95, -2.6, 1.58), (0, 0, -.1); fox.at(-.25, .2, 4); pat = .5 + .5 * math.sin(s * 10); fox.arm(-46 - 10 * pat * (1 - point), -40 - 26 * point, (-38, 6 * point)); fox.act(t, "fox", (.2 + .7 * point, -.2 - .7 * point), .32, 0, 10 * point, 2 + 6 * point, -6 + 10 * point); shoot(mix((-.6, -10.6, 4.2), (.1, -9.0, 4.0), io(seg(s, 0, 3))), (0, -.4, 3.15), 52, .75, (0, -1.4, 3.1))

    def reads(t, s):
        table.location = (0, 0, 0); k = io(seg(s, .12, .5)); throne.location = (0, 4.2, 0); king.at(0, 1.9, 0, .6, 1., 12); king.arm(-62, -62, (-14, -14)); king.act(t, None, (0, -1), .0, .9, 0, 20, 0, .5)
        if k < .35:
            folds[0].scale = (1.6, 1.6, 1.6); folds[0].location, folds[0].rotation_euler = (0, -.75, 2.48 + .5 * k), (math.radians(24 * k), 0, 0)
        else:
            n1.scale = (1.85, 1.85, 1.85); n1.location, n1.rotation_euler = (0, -.8, 2.62 + .2 * k), (math.radians(26), 0, math.radians(-3)) 
        shoot(mix((.1, -8.2, 8.8), (0, -6.8, 8.0), s / 1.9), (0, .1, 3.0), 50, 1.2, (0, -.8, 2.8))

    def smug(t, s):
        throne.location = (2.5, 3.6, 0); fall = seg(t, clip.t1("i") + .25, clip.t1("i") + .7); king.at(2.45, 2.6, -14, .6, 1., 10 * fall); king.arm(-20, -20); king.act(t, None, (-.8, -.5), .0, 1, -18, 4 + 12 * fall, 0, .55); king.crown.location = (0, -.9 * fall, 1.58 - .75 * fall * fall); king.crown.rotation_euler = (math.radians(62 * fall), 0, 0)
        fox.at(-.85, -1.5, 8); sh = math.sin(math.pi * seg(t, clip.t1("i") - .1, clip.t1("i") + .5)); fox.arm(-34 - 26 * sh, -34 - 26 * sh, (30 * sh, 30 * sh)); fox.tail.rotation_euler = (0, 0, math.radians(10 * math.sin(s * 5))); wink = clip.t1("i") + .6 < t < clip.t1("i") + .95; fox.act(t, "fox", (0, 0), .42, -.15, 2, -2, 6); fox.lids[1].rotation_euler.x = math.radians(62) if wink else fox.lids[1].rotation_euler.x
        shoot(mix((-1.0, -12.2, 4.1), (-.7, -10.2, 3.9), io(seg(s, 0, 2.6))), (.15, -1, 3.45), 50, .7, (-.6, -2.4, 3.3))
    shots = [(0, furious), (T("a", 5) - .08, chance), (clip.t0("b") - .12, two), (clip.t0("c") - .12, cheat), (clip.t0("d") - .12, knows), (clip.t0("e") - .12, eats), (clip.t0("f") - .12, shocked), (clip.t0("g") - .12, ate), (clip.t0("h") - .35, reads), (clip.t0("i") - .12, smug)]

    def pose(t):
        start, fn = [x for x in shots if t >= x[0]][-1]
        for o in things:
            o.location, o.rotation_euler, o.scale = AWAY, (0, 0, 0), (1, 1, 1)
        for p in (fox, king):
            p.at(0, 60)
        king.crown.location, king.crown.rotation_euler, dieink.hide_render, otherink.hide_render = (0, 0, 1.58), (0, 0, 0), False, False; fn(t, t - start)
        for o in (fox.node, king.node, quill, table, throne, *axes, *crumbs):  # nobody combs the wool of what is off stage
            show(o, o.location.y < 50)
    return pose
