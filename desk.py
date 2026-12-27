"""Berkshire as the desk of the man who built it, in window light. A ledger lies open and a fountain pen writes each move into it
as it is told; the papers of each move arrive beside it: the mill's share certificate, its cash, the insurance policy, bundles of
float stacking up, a box of chocolates, the certificate of every business after, until the desk is covered."""
from goods import note, shelf
from plot import Buffett
from stage import *

EXPOSURE, GRADE = .1, "AgX - Medium High Contrast"
LW, LD = .62, .42                     # the ledger's open spread, metres
SW, SH, TOP, LH, ML = 2400, 1600, 160, 236, 170   # its page picture: size, first line, line height, margin (pixels)
ENTRIES = [("1965  Berkshire Hathaway", "textile mill, losing money"), ("Stop feeding the mill.", "Take its cash."), ("1967  Insurance company", "$8.6 million"),
           ("Premiums in today.", "Claims years later."), ("The money in between:", "FLOAT. Invest it."), ("1972  See's Candies", "$25 million"),
           ("Its profits buy the next", "business. And the next."), ("More insurers. More float.", "Never had to borrow."), ("2024  Float", "$171 billion"), ("Worth over", "$1 trillion")]
CERT, CASH, POLICY, STACKS, CANDY = (-.56, .2), (-.5, -.12), (.56, .22), (.58, -.2), (-.62, -.33)


def pictures():
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, s: ImageFont.truetype(str(ROOT / n), s)
    if not (ROOT / "page.png").exists():
        im = Image.new("RGB", (SW, SH), (241, 233, 214)); d = ImageDraw.Draw(im)
        for y in range(TOP + 80, SH - 40, LH // 2):
            d.line([(60, y), (SW - 60, y)], fill=(166, 184, 204), width=3)
        for x in (ML - 30, SW // 2 + ML - 30):
            d.line([(x, 40), (x, SH - 40)], fill=(204, 120, 110), width=3)
        d.text((ML, 48), "BERKSHIRE HATHAWAY", font=F("serif.ttf", 64), fill=(60, 44, 36)); d.text((SW // 2 + ML, 48), "THE MOVES", font=F("serif.ttf", 64), fill=(60, 44, 36))
        for x in range(0, SW, 3):  # the gutter's shade and a little foxing
            g = math.exp(-((x - SW / 2) / 70) ** 2) * 60
            if g > 2:
                d.line([(x, 0), (x, SH)], fill=(int(241 - g), int(233 - g), int(214 - g)))
        im.save(ROOT / "page.png")
        ink = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ink); h = F("hand.ttf", 92)
        for i, (a, b) in enumerate(ENTRIES):
            x = (SW // 2 if i >= 5 else 0) + ML; y = TOP + (i % 5) * LH
            d.text((x, y + 4), a, font=h, fill=(24, 38, 92, 255)); d.text((x + 30, y + LH // 2 + 2), b, font=h, fill=(24, 38, 92, 255))
        ink.save(ROOT / "ink.png")
    for name, (w, h), ink, edge, big, small in (("cert.png", (1500, 1050), (34, 84, 62), (238, 229, 205), "BERKSHIRE HATHAWAY INC.", "SHARES OF COMMON STOCK"),
                                                ("biz.png", (1500, 1050), (120, 52, 38), (240, 232, 210), "", "SHARES OF COMMON STOCK"), ("policy.png", (1100, 1500), (40, 40, 44), (250, 249, 244), "INSURANCE POLICY", "")):
        if (ROOT / name).exists():
            continue
        im = Image.new("RGB", (w, h), edge); d = ImageDraw.Draw(im)
        if name != "policy.png":
            d.rectangle((24, 24, w - 25, h - 25), outline=ink, width=14); d.rectangle((60, 60, w - 61, h - 61), outline=ink, width=4)
            for k in range(26):
                d.line([(90 + x * 6, h / 2 + (h / 2 - 120) * math.sin(x / 13 + k * .37) * (.15 + k / 40)) for x in range((w - 180) // 6)], fill=tuple(min(255, c + 70) for c in ink), width=2)
            d.ellipse((w / 2 - 170, h / 2 - 170, w / 2 + 170, h / 2 + 170), fill=edge, outline=ink, width=8)
            if big:
                d.text((w / 2, 190), big, font=F("serif.ttf", 82), fill=ink, anchor="mm")
            d.text((w / 2, h - 170), small, font=F("text.ttf", 40), fill=ink, anchor="mm")
        else:
            d.text((110, 120), big, font=F("mono.ttf", 64), fill=ink); d.line([(110, 220), (w - 110, 220)], fill=ink, width=4)
            rnd = random.Random(3)
            for y in range(290, h - 200, 52):  # the small print as grey bars: nothing to read, only its shape
                d.rounded_rectangle((110, y, 110 + rnd.randint(500, 880), y + 18), 9, fill=(150, 150, 156))
            d.ellipse((w - 400, h - 420, w - 120, h - 140), outline=(178, 34, 30), width=12)
        im.save(ROOT / name)


def paper(w, h):
    return mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])


def build(clip):
    P = Buffett(clip); pictures(); world("2a2420", .35); rnd = np.random.default_rng(3)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 3.4, math.radians(1.5), rgb("fff0dc")[:3]
    sun.rotation_euler = Vector((-1., .55, .8)).to_track_quat("Z", "Y").to_euler()
    frame = solid("frame", "1b1714", .8)
    for k in range(4):  # the window the light comes through, out of shot: its bars cast the shadows across the desk
        add(box(.05, 3.2, .05, 0), frame, None, (-1.6, .1, .5 + k * .55)); add(box(.05, .05, 2.4, 0), frame, None, (-1.6, -1.2 + k * .85, .3))
    area(60, "dfe6f2", 2.4, 1.4, (1.4, -.8, 1.3), (0, 0, 0)); area(25, "ffe2c0", 1., 1., (0, 1.4, 1.5), (0, 0, 0))

    m, nd, l = nodes("walnut"); p = nd["Principled BSDF"]; tc, mp, wv, nz, mx, rp = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeMapping"), nd.new("ShaderNodeTexWave"), nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeMixRGB"), nd.new("ShaderNodeValToRGB")
    mp.inputs["Scale"].default_value = (.35, 1., 1.); wv.wave_type, wv.bands_direction = "BANDS", "Y"; wv.inputs["Scale"].default_value = 9.; wv.inputs["Distortion"].default_value = 2.2; wv.inputs["Detail"].default_value = 4.; nz.inputs["Scale"].default_value = 30.
    mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .55; rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = rgb("2a160b"), rgb("7a4a2a")
    l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], wv.inputs["Vector"]); l.new(mp.outputs[0], nz.inputs["Vector"]); l.new(wv.outputs["Color"], mx.inputs[1]); l.new(nz.outputs["Color"], mx.inputs[2]); l.new(mx.outputs[0], rp.inputs["Fac"])
    l.new(rp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .32; p.inputs["Coat Weight"].default_value = .7; p.inputs["Coat Roughness"].default_value = .08
    add(box(2.4, 1.5, .05, .008), m, None, (0, .05, -.05))
    add(box(.9, .62, .004, .002), solid("blotter", "1d3a2c", .55, bump=(120, .15)), None, (0, .02, 0))

    # the ledger
    add(box(LW + .03, LD + .03, .012, .003), solid("cover", "5a1a16", .5, bump=(80, .2)), None, (0, .02, .004))
    nx, ny = 48, 24; v, uv, f = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx; x = (u - .5) * LW; a = abs(x) / (LW / 2); v.append((x, (j / ny - .5) * LD, .016 + .02 * a ** .35 * (1 - a ** 6))); uv.append((u, j / ny))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    lm, nd, l = nodes("ledger"); p = nd["Principled BSDF"]; p.inputs["Roughness"].default_value = .75; pg, ik = nd.new("ShaderNodeTexImage"), nd.new("ShaderNodeTexImage"); pg.image = bpy.data.images.load(str(ROOT / "page.png")); ik.image = bpy.data.images.load(str(ROOT / "ink.png"))
    tc = nd.new("ShaderNodeTexCoord"); l.new(tc.outputs["UV"], pg.inputs[0]); l.new(tc.outputs["UV"], ik.inputs[0]); sx = nd.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sx.inputs[0]); oi = nd.new("ShaderNodeObjectInfo"); sc = nd.new("ShaderNodeSeparateColor"); l.new(oi.outputs["Color"], sc.inputs[0])

    def M(op, a, b=None):
        n_ = nd.new("ShaderNodeMath"); n_.operation = op
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n_.inputs[k].default_value = x
            else:
                l.new(x, n_.inputs[k])
        return n_.outputs[0]
    U, V, R = sx.outputs[0], sx.outputs[1], sc.outputs[0]   # R: how many lines are written, 3.4 = three and most of the fourth
    right = M("GREATER_THAN", U, .5); line = M("ADD", M("FLOOR", M("DIVIDE", M("SUBTRACT", M("MULTIPLY", M("SUBTRACT", 1., V), SH), TOP), LH)), M("MULTIPLY", right, 5.))
    across = M("SUBTRACT", M("MULTIPLY", U, 2.), right); done = M("LESS_THAN", line, M("FLOOR", R)); now = M("MULTIPLY", M("COMPARE", line, M("FLOOR", R)), M("LESS_THAN", across, M("FRACT", R)))
    show = M("MULTIPLY", M("MAXIMUM", done, now), ik.outputs["Alpha"]); mc = nd.new("ShaderNodeMix"); mc.data_type = "RGBA"; l.new(show, mc.inputs[0]); l.new(pg.outputs["Color"], mc.inputs[6]); mc.inputs[7].default_value = rgb("1a2a62")
    l.new(mc.outputs[2], p.inputs["Base Color"])
    book = add(mesh(v, f, uv), lm, smooth=True); book.data.polygons.foreach_set("use_smooth", [True] * len(book.data.polygons))

    # the fountain pen
    pen = empty(None, (0, 0, 0)); black, gold = solid("lacquer", "0c0c0e", .12, coat=1.), solid("gold", "e0b35a", .18, metal=1.)
    for me_, m_, z in ((rod(.0062, .075, .001, 24), black, .012), (rod(.0066, .006, .0008, 24), gold, .087), (rod(.0058, .05, .001, 24), black, .093), (lathe([(.0045, 0), (.0008, .012), (0, .0125)], 16), gold, 0.)):
        add(me_, m_, pen, (0, 0, z), smooth=True)
    add(box(.0012, .007, .03, .0003), gold, pen, (.0058, 0, .1))

    cert, biz, pol = printed("cert.png", .7), printed("biz.png", .7), printed("policy.png", .7)
    certo = add(paper(.3, .21), cert, None, (*CERT, .003), (0, 0, .08))
    bills = [add(paper(.3, .21), biz, None, (CERT[0] + .02 * k - .05, CERT[1] + .2 + .012 * k, .004 + .0008 * k), (0, 0, -.35 + .09 * k)) for k in range(8)]
    pols = [add(paper(.21, .29), pol, None, (POLICY[0] + .03 * k, POLICY[1] + .012 * k, .003 + .0008 * k), (0, 0, -.12 + .1 * k)) for k in range(4)]
    green, band, top = solid("bundle", "a9b892", .7), solid("strap", "e8dfc8", .6), note()
    bundle = [(box(.156, .066, .012, .001), green), (paper(.155, .065), top), (box(.03, .068, .0125, .0005), band)]
    for i, (me_, m_) in enumerate(bundle):
        if i == 1:
            me_.transform(Matrix.Translation((0, 0, .0122)))
    slots = [(STACKS[0] + (c % 3) * .17 - .17, STACKS[1] + (c // 3) * .075 - .04, h * .0125) for c in range(9) for h in range(14)]
    slots = np.array(sorted(slots, key=lambda s: (s[2], rnd.random()))); heap = crowd("float", bundle, len(slots)); turns = np.c_[np.zeros(len(slots)), np.zeros(len(slots)), rnd.normal(0, .05, len(slots))]
    cash1 = crowd("millcash", bundle, 6); c1 = np.array([(CASH[0] + (k % 2) * .16, CASH[1], (k // 2) * .0125) for k in range(6)])
    candy = empty(None, (*CANDY, 0)); candy.scale = (.075, .075, .075)
    for me_, m_, loc in shelf(solid("steel", "c9ccd1", .18, metal=1.))[0]:
        add(me_, m_, candy, loc, smooth=True)
    lampb = empty(None, (-.82, .5, 0)); brass = solid("brass", "c9a25a", .25, metal=1.); shade = solid("shade", "1f6b45", .2, coat=1., glow=.0)
    add(rod(.07, .02, .004), brass, lampb); add(rod(.008, .3, .002, 12), brass, lampb); add(lathe([(.11, 0), (.1, .02), (.03, .07), (0, .075)], 32), shade, lampb, (0, 0, .29), smooth=True)
    add(rod(.012, .2, .002, 12), solid("bulbglow", "ffd59a", glow=40.), lampb, (-.1, 0, .3), (0, math.pi / 2, 0)); lamp(6, "ffc98a", .02, (-.82, .5, .27))

    shots = [("h", (.05, -.4, .9), (.02, .06, 0), 32), ("m1", (-.42, -.28, .42), (CERT[0], CERT[1], 0), 50), ("m2", (-.28, -.42, .4), (CASH[0] + .05, CASH[1], .01), 50), ("m3", (.42, -.2, .45), (POLICY[0], POLICY[1], 0), 50),
             ("m4", (.08, -.34, .52), (.08, .02, .02), 48), ("m5", (.3, -.6, .42), (STACKS[0], STACKS[1], .04), 46), ("m6", (-.36, -.72, .4), (CANDY[0], CANDY[1], .02), 46), ("m7", (-.25, -.34, .78), (-.45, .25, 0), 40),
             ("m8", (.32, -.34, .74), (.5, .22, 0), 40), ("m9", (.18, -.82, .5), (STACKS[0], STACKS[1], .1), 40), ("m10", (.06, -.46, .98), (.02, .06, 0), 32), ("z", (.06, -.5, 1.06), (.02, .06, 0), 32)]

    def pose(t):
        bought, dying = P.mill(t); s, back = P.sees(t); b = P.ins(t); w = P.float(t)
        R = 10. if P.flash(t) else sum(seg(t, clip.t0(f"m{k}") + .4, clip.t0(f"m{k}") + 3.2) for k in range(1, 11)); book.color = (min(R, 9.999), 0, 0, 1)
        n, fr = int(min(R, 9.999)), min(R, 9.999) % 1; side = n >= 5; px = (-.5 + (.5 if side else 0) + (ML + 30 + fr * 900) / SW) * LW; py = (.5 - (TOP + (n % 5) * LH + LH * .55) / SH) * LD
        pen.location = (px, py, .02 + .004 * math.sin(t * 9)) if 0 < fr < .999 else (px + .06, py - .05, .03); pen.rotation_euler = (math.radians(-38), math.radians(14), math.radians(25))
        certo.hide_render = bought < .01; certo.location.x = CERT[0] - .4 * (1 - out(bought))
        cash1(c1, np.zeros((6, 3)), np.ones(6) * (P.cash(t)[0] > .02) * (1 - (b > .5)))
        for k, o in enumerate(pols):
            on = b if k == 0 else P.ins2(t, k - 1); o.hide_render = on < .01; o.location.x = POLICY[0] + .03 * k + .4 * (1 - out(on))
        vis = (np.arange(len(slots)) < int(len(slots) * w * (b > .5))).astype(np.float32); heap(slots, turns, vis)
        candy.hide_render = s < .01; candy.location.z = .12 * (1 - out(s))
        for c in candy.children:
            c.hide_render = s < .01
        for k, o in enumerate(bills):
            on = P.biz(t, k); o.hide_render = on < .01
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 2.8 if lens < 45 else 2.)
    return pose
