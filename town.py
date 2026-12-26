"""A tiny painted wooden town in bright sun: turned peg people who hop, a street, and one old man's porch."""
from stage import *

HOLD, EXPOSURE, GRADE = 2, .3, "AgX - Punchy"


def build(clip):
    def wood(name, color, rough=.42, paint=.9):
        """Painted wood: the grain shows through a little."""
        m, n, l = nodes(name); p = n["Principled BSDF"]; tc, mp, tx, mx, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMix", "ShaderNodeBump")); mp.inputs["Scale"].default_value = (16, 16, .9); tx.inputs["Scale"].default_value = 2.4; tx.inputs["Detail"].default_value = 6; mx.data_type = "RGBA"
        l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], tx.inputs["Vector"]); l.new(tx.outputs["Fac"], mx.inputs["Factor"]); c = rgb(color); mx.inputs[6].default_value = [x * (paint - .28) for x in c[:3]] + [1]; mx.inputs[7].default_value = [min(1, x * (2 - paint)) for x in c[:3]] + [1]
        l.new(mx.outputs[2], p.inputs["Base Color"]); l.new(tx.outputs["Fac"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = .03; l.new(bp.outputs[0], p.inputs["Normal"]); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = .15; return m
    C = {k: wood(k, v) for k, v in {"cream": "f6ead0", "red": "d63a24", "blue": "2f7fb8", "green": "4c9a52", "leaf": "3f8a4a", "lime": "86b84e", "oak": "b98350", "dark": "5a3a24", "pink": "f0a58c", "white": "fbf6ea", "grey": "a9aaa4", "sand": "ead2a0", "navy": "274a78", "skin": "f2c79c", "skin2": "b97b4e", "skin3": "e0a878", "orange": "ee7d2c", "stone": "c9a77c"}.items()}
    black = solid("black", "14100e", .2, coat=.6); gum = solid("gum", "8a1c1c", .5); goldm = solid("coin", "e9b23c", .22, 1); glassm = solid("pane", "a8d4e6", .06, coat=1); silver = solid("silver", "c8ccd2", .22, 1); tea = solid("tea", "7a3a14", .15)
    root = empty()

    def put(me, m, parent=root, loc=(0, 0, 0), rot=(0, 0, 0), sharp=40):
        return add(me, C[m] if isinstance(m, str) else m, parent, loc, rot, smooth=True, sharp=sharp)
    gable = lambda w, d, h, o=.25: made(lambda bm: (bm.from_mesh(mesh([(-w / 2 - o, -d / 2 - o, 0), (w / 2 + o, -d / 2 - o, 0), (0, -d / 2 - o, h), (-w / 2 - o, d / 2 + o, 0), (w / 2 + o, d / 2 + o, 0), (0, d / 2 + o, h)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])), bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.06, segments=3, affect="EDGES")))

    # ---- ground
    put(box(120, 90, .5, .1), "lime", loc=(0, 20, -.62)); put(box(120, 9, .3, .05), "stone", loc=(0, -5.5, -.32)); put(box(120, 2.2, .3, .08), "sand", loc=(0, .2, -.2)); put(box(2.6, 5, .3, .08), "sand", loc=(0, 3.2, -.19))
    for x in range(-40, 41, 4):
        put(box(1.9, .34, .06, .02), "white", loc=(x, -5.5, -.03))

    def window(p, x, y, z, w=1.1, h=1.4, frame="white"):
        put(box(w + .3, .22, h + .3, .05), frame, p, (x, y, z - .15)); put(box(w, .1, h, .02), glassm, p, (x, y - .1, z)); put(box(.09, .1, h, .02), frame, p, (x, y - .15, z)); put(box(w, .1, .09, .02), frame, p, (x, y - .15, z + h / 2)); put(box(w + .5, .5, .16, .05), frame, p, (x, y - .16, z - .26))

    def house(x, y, w, h, wall, roof, seed, d=5.):
        p = empty(root, (x, y, 0)); put(box(w, d, h, .08), wall, p); put(gable(w, d, w * .52), roof, p, (0, 0, h)); put(gable(w * .8, .2, w * .41, 0), "white", p, (0, -d / 2 - .27, h + .12)); put(box(.8, .8, 2.2, .06), "red", p, (w * .26, .4, h + w * .16)); r = random.Random(seed); cols = 2 if w < 6 else 3
        for j in range(int(h // 2.6)):
            for i in range(cols):
                cx = (i - (cols - 1) / 2) * (w / cols)
                if j == 0 and i == seed % cols:
                    put(box(1.4, .24, 2.5, .06), "white", p, (cx, -d / 2, 0)); put(box(1.1, .2, 2.3, .06), r.choice(("navy", "red", "green")), p, (cx, -d / 2 - .1, 0)); put(ball(.08), goldm, p, (cx + .36, -d / 2 - .24, 1.1))
                else:
                    window(p, cx, -d / 2 - .05, 1.0 + j * 2.7)
        return p

    def tree(x, y, s=1., kind=0):
        p = empty(root, (x, y, -.1)); p.scale = (s, s, s); put(rod(.28, 1.7, .05), "dark", p)
        if kind:
            put(ball(1.35, (1, 1, 1.12)), "leaf", p, (0, 0, 2.7), sharp=80); put(ball(.9), "green", p, (.8, -.3, 2.2), sharp=80)
        else:
            [put(lathe([(0, 0), (r, 0), (r + .05, .12), (.12, hh), (0, hh + .05)], 40), "leaf", p, (0, 0, z)) for r, hh, z in ((1.5, 2, 1.2), (1.15, 1.7, 2.3), (.8, 1.5, 3.3))]
    for a in ((-10.5, 8.5, 6, 6.2, "pink", "navy", 1), (-18, 9, 7, 8.4, "sand", "red", 2), (11, 8.6, 6.4, 8.2, "blue", "dark", 0), (19, 9, 6.5, 5.8, "cream", "green", 4), (-27, 10, 7, 6, "green", "dark", 5), (27, 10, 7, 8.6, "orange", "navy", 3), (-14, 19, 7, 10, "cream", "dark", 2), (4, 21, 8, 11, "sand", "navy", 4), (15, 20, 7, 10, "pink", "red", 1), (-4, 25, 7, 13, "white", "red", 1)):
        house(*a)
    for a in ((-6.2, 3.6, 1.05, 1), (6.6, 4.0, 1.1, 0), (-14.5, 3.0, .95, 0), (15, 3.2, 1.1, 1), (-22, 3.4, 1.1, 1), (22.5, 3.2, 1, 0), (7.5, 14, 1.6, 0), (-7, 15, 1.7, 1)):
        tree(*a)
    for i in range(-30, 31):
        if abs(i) > 1 and i % 12 not in (5, 6):
            put(box(.34, .14, 1.15, .05), "white", loc=(i * .95, 1.75, -.05))
    for s in (-1, 1):
        for z in (.25, .75):
            put(box(26, .1, .16, .03), "white", loc=(s * 15.2, 1.84, z))

    # ---- the old man's house and porch
    home = empty(root, (0, 8.2, 0)); put(box(8.4, 5, 5.6, .08), "cream", home); put(gable(8.4, 5, 4.2, .5), "red", home, (0, 0, 5.6)); put(box(1.0, 1.0, 2.6, .08), "oak", home, (2.4, .6, 7.6)); put(gable(6.6, .2, 3.3, 0), "cream", home, (0, -3.02, 5.78)); window(home, 0, -3.18, 6.35, 1.2, 1.3)
    put(box(8.8, 3.2, .34, .06), "oak", home, (0, -4.0, 0)); [put(box(8.8 - .02, .03, .36, .01), "dark", home, (0, -2.7 - k * .5, 0)) for k in range(6)]; put(box(3, .8, .18, .05), "oak", home, (0, -5.9, -.1)); put(box(9.2, 3.5, .26, .08), "red", home, (0, -4.0, 4.7)); [put(join((rod(.17, 4.5, .04), (0, 0, .3)), (rod(.27, .2, .04), (0, 0, .3)), (rod(.27, .2, .04), (0, 0, 4.5))), "white", home, (x, -5.4, 0)) for x in (-4.1, 4.1)]
    put(box(1.95, .3, 3.5, .06), "white", home, (0, -2.5, .34)); put(box(1.5, .1, 3.2, .02), black, home, (0, -2.64, .36)); hinge = empty(home, (-.74, -2.7, .36)); door = put(box(1.46, .14, 3.16, .04), "green", hinge, (.74, 0, 0)); [put(box(.5, .06, 1.1, .04), "leaf", hinge, (.74 + s * .33, -.08, z)) for s in (-1, 1) for z in (.35, 1.75)]; put(ball(.1), goldm, hinge, (1.3, -.14, 1.5))
    window(home, -2.75, -2.55, 1.7, 1.7, 1.9); window(home, 2.75, -2.55, 1.7, 1.7, 1.9)
    for x in (-2.75, 2.75):
        bx = empty(home, (x, -2.95, 1.2)); put(box(2.0, .5, .42, .06), "navy", bx); [(put(rod(.035, .45, .01), "leaf", bx, (-.75 + k * .3, 0, .35)), put(ball(.15), ("red", "orange", "white")[k % 3], bx, (-.75 + k * .3, 0, .85))) for k in range(6)]

    class Peg:
        """A turned body, a ball head, and hardly a face."""
        def __init__(self, h, coat, skin, hair, style):
            self.h, self.node = h, empty(root); self.body = b = empty(self.node); r = .34 * h; put(lathe([(0, 0), (r * 1.02, 0), (r * 1.08, .05 * h), (r * .98, .2 * h), (r * .72, .48 * h), (r * .42, .60 * h), (r * .30, .64 * h), (0, .65 * h)], 48), coat, b); put(lathe([(r * 1.075, .06 * h), (r * 1.10, .075 * h), (r * 1.06, .12 * h), (r * 1.03, .125 * h)], 48), "white", b)
            self.head = hd = empty(b, (0, 0, .62 * h)); q = self.q = .265 * h; put(ball(q), skin, hd, (0, 0, q * .86)); f = lambda x, z, o=1.: (x * q, -math.sqrt(max(0, 1 - x * x - (z - .86) ** 2)) * q * o, z * q)
            self.eyes = [put(ball(q * .115, (1, .6, 1.25)), black, hd, f(s * .34, 1.0)) for s in (-1, 1)]; [put(ball(q * .16, (1, .35, .8)), "pink", hd, f(s * .60, .68, .97)) for s in (-1, 1)]; self.mouth = put(ball(q * .25, (1, .45, 1)), gum, hd, f(0, .52, .96)); self.smile = put(tube([f(x, .60 - .16 * (1 - (x / .3) ** 2), 1.0) for x in (-.3, -.18, 0, .18, .3)], q * .04, 8), black, hd); self.frown = put(tube([f(x, .50 + .12 * (1 - (x / .26) ** 2), 1.0) for x in (-.26, -.14, 0, .14, .26)], q * .04, 8), black, hd)
            self.brows = [put(tube([(-.15 * q, 0, 0), (.15 * q, 0, 0)], q * (.07 if style == "old" else .05), 8), "white" if style == "old" else hair, hd, f(s * .34, 1.36, 1.0)) for s in (-1, 1)]
            cap = lambda a: lathe([(q * 1.06 * math.cos(x), q * 1.06 * math.sin(x)) for x in [math.radians(a + (90 - a) * k / 12) for k in range(13)]], 40)
            if style == "old":
                put(cap(30), "navy", hd, (0, q * .06, q * .90), (-.12, 0, 0), 80); put(box(q * 1.3, q * .6, q * .08, .02, q * .28), "navy", hd, (0, -q * 1.05, q * 1.24), (.25, 0, 0)); [put(ball(q * .3, (.6, 1.1, .9)), "white", hd, (s * q * .92, q * .15, q * .8)) for s in (-1, 1)]; put(tube([f(x, .70 - .06 * abs(x) * 3, 1.06) for x in (-.36, -.16, 0, .16, .36)], q * .11, 10), "white", hd); self.mouth.location.z -= q * .06
            elif style == "cap":
                put(cap(22), hair, hd, (0, q * .05, q * .88), (-.1, 0, 0), 80); put(box(q * 1.2, q * .8, q * .08, .02, q * .3), hair, hd, (0, -q * 1.12, q * 1.2), (.16, 0, 0))
            elif style == "tails":
                put(cap(2), hair, hd, (0, q * .07, q * .87), (-.72, 0, 0), 80); [put(ball(q * .36, (.8, .8, 1.3)), hair, hd, (s * q * 1.18, q * .12, q * .95), (0, s * .5, 0)) for s in (-1, 1)]; [put(ball(q * .14), "red", hd, (s * q * .98, q * .08, q * 1.22)) for s in (-1, 1)]
            else:
                put(cap(4), hair, hd, (0, q * .07, q * .87), (-.70, 0, 0), 80); [put(lathe([(0, 0), (q * .17, 0), (0, q * .5)], 12), hair, hd, (q * .6 * math.cos(a), q * .2 + q * .5 * math.sin(a), q * 1.68), (-.5 * math.sin(a), .5 * math.cos(a), 0)) for a in (0, 1.2, 2.4, 3.6, 5)]
            self.arms = []
            for s in (-1, 1):
                j = empty(b, (s * r * .52, 0, .53 * h)); put(tube([(0, 0, 0), (s * .05 * h, 0, -.12 * h), (s * .06 * h, 0, -.27 * h)], .05 * h, 12), coat, j); put(ball(.068 * h), skin, j, (s * .06 * h, 0, -.30 * h)); self.arms.append(j)

        def at(self, x, y, turn=0., z=0., hop=0., lean=0., side=0.):
            """hop: 0 on the ground .. 1 at the top of a jump; it squashes when it lands."""
            self.node.location, self.node.rotation_euler = (x, y, z + hop * .42 * self.h), (0, 0, math.radians(turn)); q = .10 * max(0, 1 - hop * 5) if hop else 0; self.body.scale = (1 + q, 1 + q, 1 - q * 1.3 + .05 * hop); self.body.rotation_euler = (math.radians(lean), math.radians(side), 0)

        def arm(self, l, r, out_=(0, 0)):
            for j, a, o, s in zip(self.arms, (l, r), out_, (-1, 1)):
                j.rotation_euler = (math.radians(a), math.radians(-s * o), 0)

        def act(self, t, who=None, loud=None, mood=0, turn=0., nod=0., tilt=0., shut=False):
            """mood: 1 smiling, 0 flat, -1 cross."""
            a = loud if loud is not None else clip.amp(who, t) if who else 0; self.mouth.scale = (.7 + .5 * a, 1, .2 + 1.1 * a); talk = a > .12; self.mouth.hide_render = not talk; self.smile.hide_render = talk or mood < 0; self.frown.hide_render = talk or mood >= 0; self.head.rotation_euler = (math.radians(nod - 5 * a), math.radians(tilt), math.radians(turn)); sh = .12 if shut or (int(t * 12) + int(self.h * 9)) % 37 == 0 else 1
            for e in self.eyes:
                e.scale = (1, 1, sh)
            for b, s in zip(self.brows, (-1, 1)):
                b.rotation_euler = (0, math.radians(s * (24 if mood < 0 else -8)), 0)
    old = Peg(3.1, "blue", "skin", "white", "old"); kids = [Peg(2.0, "red", "skin3", "dark", "spike"), Peg(1.85, "orange", "skin", "dark", "tails"), Peg(2.1, "green", "skin2", "red", "cap")]
    shout = [put(letters("AAAH!", 1.25, .12, .02), m, sharp=30) for m in ("red", "orange", "navy")]
    coins = []
    for text, r, m in (("$1", .55, goldm), ("$1", .55, goldm), ("$1", .55, goldm), ("50¢", .46, silver), ("50¢", .46, silver), ("50¢", .46, silver), ("10¢", .30, silver), ("10¢", .30, silver), ("10¢", .30, silver)):
        e = empty(root); put(join((rod(r, .13, .03, 48), Matrix.Translation((0, .065, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")), (lathe([(r * .86, .13), (r * .9, .17), (r * .97, .17), (r, .1)], 48), Matrix.Translation((0, .065, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))), m, e); put(letters(text, r * (1.15 if len(text) < 3 else .82), .03, .006), solid("ink" + text, "7a4a08" if m is goldm else "40464e", .4), e, (0, -.08, -r * (.42 if len(text) < 3 else .30))); coins.append(e)
    chair = empty(root); put(box(1.9, 1.7, .2, .06), "oak", chair, (0, 0, .9)); [put(box(.2, .16, 2.4, .05), "oak", chair, (x, .85, .9), (-.14, 0, 0)) for x in (-.8, -.4, 0, .4, .8)]; put(box(2.0, .22, .34, .08), "oak", chair, (0, 1.2, 3.15), (-.14, 0, 0))
    for s in (-1, 1):
        put(box(.18, 1.7, .16, .05), "oak", chair, (s * .95, 0, 1.75)); put(box(.16, .16, 1.8, .04), "oak", chair, (s * .9, -.7, .1)); put(box(.16, .16, 1.0, .04), "oak", chair, (s * .9, .7, .1)); put(tube([(s * .9, -1.5, .34), (s * .9, -.7, .06), (s * .9, .2, 0), (s * .9, 1.1, .1), (s * .9, 1.6, .36)], .09, 10), "dark", chair)
    cup = empty(root); put(lathe([(0, .03), (.15, .02), (.2, .1), (.25, .38), (.22, .38), (.18, .12), (0, .1)], 32), "white", cup); put(rod(.215, .02, .005), tea, cup, (0, 0, .30)); put(tube([(.22, 0, .32), (.38, 0, .28), (.36, 0, .14), (.2, 0, .12)], .03, 8), "white", cup)
    moon = put(ball(2.2), solid("moon", "fff0c4", glow=2.2)); sunb = put(ball(2.6), solid("sunball", "ffae1c", glow=1.6)); clouds = []
    for x, y, z, s in ((-9, 34, 22, 1.2), (6, 36, 25, 1.5), (14, 34, 19, 1.0), (-2, 36, 18, .8)):
        c = empty(root, (x, y, z)); c.scale = (s, s, s); [put(ball(r), "white", c, (a, 0, b), sharp=80) for a, b, r in ((-1.8, 0, 1.0), (-.5, .5, 1.4), (1.0, .25, 1.15), (2.1, -.1, .8))]; clouds.append((c, x))
    bird = empty(root); put(ball(.3, (1, 1.3, 1)), "red", bird, (0, 0, .34)); put(ball(.2), "red", bird, (0, -.32, .66)); put(lathe([(0, 0), (.07, 0), (0, .2)], 12), "orange", bird, (0, -.5, .64), (1.57, 0, 0)); [put(ball(.03), black, bird, (s * .12, -.46, .72)) for s in (-1, 1)]; put(box(.2, .5, .06, .02), "dark", bird, (0, .5, .42), (-.4, 0, 0))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.angle = math.radians(2.5); T = clip.wd

    def sky(k=.35):
        """k: where the day is. 0 dawn, .35 morning, .5 noon, 1 dusk; above 1 it is night."""
        night = cl((k - 1) * 6) * cl((2 - k) * 6); a = math.pi * (k % 1 if k < 1 else .5); sun.rotation_euler = (math.radians(48), 0, 0) if False else (Vector((math.cos(a) * 1.1, .9, -.35 - math.sin(a) * 1.1))).to_track_quat("-Z", "Y").to_euler(); low = 1 - math.sin(a); sun.data.energy = lerp(6.0, 2.4, night); sun.data.color = mix(mix((1, .95, .84), (1, .66, .38), low), (.5, .62, 1), night); c = mix(mix((.16, .50, .92), (.95, .55, .36), low * .6), (.03, .05, .14), night); b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = lerp(.75, 1.6, night)
        sunb.location = (-math.cos(a) * 16, 38, 8 + 16 * math.sin(a)) if night < .5 else (0, 90, -40); moon.location = (5, 38, 23) if night > .3 else (0, 90, -40)
    hopper = lambda s, rate, ph=0.: abs(math.sin(math.pi * (s * rate + ph)))

    def aah(t, s, base=(-3.2, 0, 3.2), amount=1.):
        for i, (w, k) in enumerate(zip(shout, kids)):
            u = (s * 1.25 + i * .37) % 1; p = k.node.location; w.location = (p.x * .82, p.y - .9, p.z + k.h * 1.05 + 2.1 * u); g_ = amount * math.sin(math.pi * min(1, u * 1.25)) ** .5 * .72 if u < .8 else 0; w.scale = (g_, g_, g_) if g_ > .02 else (0, 0, 0); w.rotation_euler = (0, math.radians((i - 1) * -12 + 6 * math.sin(s * 22 + i)), math.radians((1 - i) * 8))

    def scream(t, s, loud=1., y=-1.4):
        for i, k in enumerate(kids):
            h = hopper(s, 2.2, i * .33); k.at((-2.7, 0, 2.7)[i], y - (i == 1) * .7, (12, 0, -12)[i] + 8 * math.sin(s * 5 + i), 0, h); k.arm(-150 - 20 * h, -150 - 20 * h, (14, 14)); k.act(t, None, loud * (.65 + .35 * math.sin(s * 17 + i * 2)), 1, 10 * math.sin(s * 6 + i), -10)

    def noisy(t, s):
        sky(.36); scream(t, s); aah(t, s); hinge.rotation_euler = (0, 0, 0); look = t > T("a", 7) - .1; old.at(-2.75, 6.15, 0, .34); old.arm(-172, -172, (-8, -8)); old.act(t, None, 0, -1, 8 * math.sin(s * 9), 6, 0, True)
        shoot(mix((0, -14.2, 2.6), (-.4, -14.6, 3.6), io(seg(s, 0, 3.6))), mix((0, 0, 3.3), (-.6, 2, 3.7), io(seg(s, 1.2, 3.2))), 36, 2.2, (0, -1.6, 2))

    def opens(t, s):
        sky(.38); k = out(seg(s, .05, .35)); hinge.rotation_euler = (0, 0, math.radians(-105 * k)); g = io(seg(s, .2, .9)); st = int(s * 12) / 12; old.at(0, lerp(6.2, 3.4, g), 0, .34, hopper(g * 3, 1) * .35 * (g < 1)); coins[0].location = (1.05, lerp(6.2, 3.4, g) - 1.1, 2.35); coins[0].rotation_euler = (0, 0, math.radians(20 * math.sin(s * 8))); old.arm(-12, -95 * seg(s, .7, 1.0)); old.act(t, None, 0, 1, 0, 0, 5 * math.sin(s * 6)); coins[0].scale = (1, 1, 1) if s > .8 else (0, 0, 0)
        for i, q in enumerate(kids):
            q.at((-2.7, 0, 2.7)[i] * .95, -2.2 - (i == 1) * .6, 180 + (14, 0, -14)[i]); q.act(t)
        shoot(mix((.5, -10.5, 4.2), (.3, -8.6, 4.0), s / 1.7), (0, 4, 3.2), 34, 2.4, (0, 3.2, 2.8))

    def gives(t, s):
        sky(.40); old.at(0, 1.6, 0, 0, 0, 4); give = T("c", 4); old.arm(-30 - 70 * seg(t, give - .2, give), -30 - 70 * seg(t, give - .2, give), (12, 12)); old.act(t, "old", None, 1, 6 * math.sin(s * 2.4), 6, 4 * math.sin(s * 3)); joy = t > T("c", 5) + .5
        for i, q in enumerate(kids):
            x = (-2.6, .1, 2.6)[i]; q.at(x, -1.7 - (i == 1) * .9, (150, 178, 210)[i] if t < give else (28, 0, -28)[i], 0, hopper(s, 2.4, i * .3) * (.9 if joy else 0)); q.arm(-130 if t > give + .3 else -10, -10 - 120 * joy, (6, 6)); q.act(t, None, (.7 * joy) * (.6 + .4 * math.sin(s * 15 + i)), 1, 0, -6); u = seg(t, give - .05 + i * .1, give + .4 + i * .1); c = coins[i]
            if u > 0:
                c.location = mix((0, .4, 2.0), (x - .72, -2.5 - (i == 1) * .9, q.h * 1.12 + q.node.location.z), io(u)); c.location.z += 1.5 * math.sin(math.pi * u); c.rotation_euler = (0, 0, math.radians(720 * (1 - u) + 8 * math.sin(s * 9 + i))); c.scale = (1, 1, 1)
        shoot(mix((-.4, -15.8, 4.9), (.2, -13.6, 4.5), io(seg(s, 0, 3.6))), (0, 0, 3.0), 38, 2., (0, -1.6, 2.2))

    def less(t, s):
        ten = T("d", 7) - .1; base = t < ten; a = clip.t0("d") - .1; k = seg(t, a, a + .95); sky(lerp(.45, 2.36, io(k)) if base else .42); k2 = out(seg(t, T("d", 5) - .05, T("d", 5) + .2)) if base else out(seg(t, ten, ten + .18)); old.at(0, 1.6, 0, 0, 0, 5); old.arm(-100, -20, (4, 0)); old.act(t, None, 0, 0, -10, 10)
        g = coins[3:6] if base else coins[6:9]
        for i, q in enumerate(kids):
            x = (-2.6, .1, 2.6)[i]; q.at(x, -1.7 - (i == 1) * .9, (28, 0, -28)[i]); q.arm(-125 if k2 > .3 else -10, -10, (6, 0)); q.act(t, None, 0, 0 if base else -1, 12 if k2 > .3 else 0, 0 if base else 6); c = g[i]; c.location = (x - .72, -2.6 - (i == 1) * .9, q.h * 1.10); c.scale = [1.15 * k2] * 3; c.rotation_euler = (0, 0, math.radians(90 * (1 - k2) + 6 * math.sin(s * 6 + i)))
        shoot(mix((.3, -14.2, 4.3), (.1, -12.8, 4.1), s / 3), (0, 0, 3.0 if base else 2.7), 38 if base else 46, 2., (0, -1.8, 2.2))

    def broke(t, s):
        sky(.45); old.at(0, 1.0, 0, 0, 0, 0, 3 * math.sin(s * 2)); k = out(seg(t, T("e", 3) - .1, T("e", 3) + .15)); old.arm(-20 - 50 * k, -20 - 50 * k, (10 + 46 * k, 10 + 46 * k)); old.act(t, "old", None, 0, 8 * math.sin(s * 1.7), 6, -8)
        for i, q in enumerate(kids):
            q.at((-2.5, 0, 2.5)[i], -3.4 - (i == 1) * .7, 180 + (16, 0, -16)[i]); q.arm(-12, -12); q.act(t, None, 0, -1, 0, 0, (-8, 0, 8)[i])
        shoot(mix((.4, -10.2, 4.0), (0, -8.2, 3.8), s / 2.6), (0, 1, 3.0), 40, 2., (0, .6, 2.6))

    def strike(t, s):
        sky(.46); go = T("f", 5); w = io(seg(t, clip.t1("f") - .35, clip.t1("f") + .85))
        for i, q in enumerate(kids):
            h = hopper(s, 2.6, i * .25) * (.5 if s > .25 else 0) if w == 0 else hopper(w * 5, 1, i * .2) * .7; q.at(lerp((-2.5, 0, 2.5)[i], (-2.5, 0, 2.5)[i] - 13, w), -2.6 - (i == 1) * .9, lerp((8, 0, -8)[i], -82, seg(w, 0, .15)), 0, h, 8 * (w == 0)); q.arm(-60 - 30 * math.sin(s * 14 + i), -100 - 30 * math.sin(s * 12 + i), (10, -10)); q.act(t, "kid" if i == 0 else None, None if i == 0 else .5 * clip.amp("kid", t), -1, 0, -4, 5 * math.sin(s * 13 + i))
        old.at(2.9, 3.4, -10, .2); old.arm(-14, -14); old.act(t, None, 0, 0, -20 * w, 4); shoot(mix((0, -13.4, 3.6), (-.5, -12.2, 3.5), s / 4), (0, -1, 2.7), 38, 1.8, (0, -2.7, 1.9))

    def peace(t, s):
        sky(lerp(.55, .80, io(seg(s, 0, 4)))); r = math.radians(5 * math.sin(s * 2.4)); chair.location, chair.rotation_euler = (-.2, 4.0, .34), (r, 0, math.radians(10)); sip = io(seg(t, clip.t1("g") + .05, clip.t1("g") + .4)); old.at(-.2, 3.85, 10, 1.32); old.node.rotation_euler = (r, 0, math.radians(10)); old.arm(-16, -70 - 58 * sip, (0, -6 - 14 * sip)); old.act(t, None, 0, 1, 0, -4 * sip, 0, sip > .6)
        a = old.arms[1]; bpy.context.view_layer.update(); cup.location = a.matrix_world @ Vector((.06 * 3.1, -.10, -.34 * 3.1)); cup.rotation_euler = (math.radians(26 * sip), 0, math.radians(-30)); bird.location = (2.6, 2.0, 0 + .5 * hopper(s, 1.1) * (s % 1.8 < .9)); bird.rotation_euler = (0, 0, math.radians(-40))
        shoot(mix((1.2, -5.8, 3.6), (1.9, -12.5, 5.6), io(seg(s, .5, 3.7))), mix((-.1, 4, 3.1), (0, 5, 4.2), io(seg(s, .5, 3.7))), 40, 2., (-.2, 3.6, 3))
    shots = [(0, noisy), (clip.t0("b") - .12, opens), (clip.t0("c") - .12, gives), (clip.t0("d") - .12, less), (clip.t0("e") - .12, broke), (clip.t0("f") - .12, strike), (clip.t0("g") - .12, peace)]

    def pose(t):
        start, fn = [x for x in shots if t >= x[0]][-1]
        for o in (*shout, *coins):
            o.scale = (0, 0, 0)
        for o in (chair, cup, bird):
            o.location = (0, 90, -40)
        for c, x in clouds:
            c.location.x = x + t * .25
        hinge.rotation_euler = (0, 0, math.radians(-105) if fn in (gives, broke) else 0)
        for p in (old, *kids):
            p.at(0, 90, 0, -40)
        fn(t, t - start)
    return pose
