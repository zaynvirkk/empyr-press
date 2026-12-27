"""Berkshire painted as an old ink map on cream rice paper, seen from above in window light. A faint land of coasts, rivers and
mountains; where he takes hold, black ink blooms into the paper and a red seal is pressed beside it; brush strokes carry the
money from place to place; the insurer's ink spreads into a pool as the float grows, until his ink covers the land."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.45, "AgX - Medium High Contrast"
PW, PH = 1.2, 1.6
MILL, INS, SEES = (-.27, .46), (.04, .06), (-.31, -.27)
BIZ = [(.3, .42), (.38, .12), (.36, -.24), (.12, -.46), (-.16, -.52), (-.46, -.02), (-.44, .22), (.16, .5)]
INS2 = [(.17, -.1), (-.09, -.15), (-.06, .24)]
SPOTS = [MILL, INS, SEES, *BIZ]


def land():
    """The map under everything, drawn once: paper, a coast, mountains as little peaks, rivers, all in faint grey-brown ink."""
    from PIL import Image, ImageDraw, ImageFilter
    if (ROOT / "inkland.png").exists():
        return
    W, H = 2400, 3200; rnd = random.Random(4); px = lambda x, y: ((x / PW + .5) * W, (.5 - y / PH) * H)
    im = Image.new("RGB", (W, H), (240, 231, 210)); fib = Image.effect_noise((W, H), 28).filter(ImageFilter.GaussianBlur(1.2)).convert("L")
    im = Image.composite(Image.new("RGB", (W, H), (226, 215, 192)), im, fib.point(lambda v: max(0, v - 120))); wash = Image.new("L", (W, H), 0); d = ImageDraw.Draw(wash)
    coast = [px((.5 + .05 * math.sin(a * 5) + .03 * math.sin(a * 13)) * .62 * math.cos(a) * 1.05, (.5 + .05 * math.sin(a * 7 + 1)) * .78 * math.sin(a) * 1.0) for a in np.linspace(0, TAU, 240)]
    d.line(coast + coast[:1], fill=150, width=9)
    for k in range(5):  # sea ripples off the coast
        d.line([(x + (x - W / 2) * (.05 + .045 * k), y + (y - H / 2) * (.05 + .045 * k)) for x, y in coast[::2]], fill=60 - 10 * k, width=4)
    d.polygon(coast, fill=26)
    for _ in range(900):  # mountains: peaks drawn as two strokes and a little wash
        x, y = rnd.uniform(-.45, .45), rnd.uniform(-.6, .65)
        if min(math.dist((x, y), s) for s in SPOTS + INS2) < .09 or (x / .62) ** 2 + (y / .78) ** 2 > .23:
            continue
        cx, cy = px(x, y); s = rnd.uniform(22, 48)
        d.polygon([(cx - s, cy), (cx - s * .1, cy - s * 1.3), (cx + s * .25, cy - s * .7), (cx + s, cy)], fill=40); d.line([(cx - s, cy), (cx - s * .1, cy - s * 1.3), (cx + s * .25, cy - s * .7), (cx + s, cy)], fill=170, width=5)
    for pts in (((-.5, .55), (-.3, .3), (-.2, .1), (0, .02)), ((.5, -.3), (.3, -.1), (.1, .0)), ((-.1, -.7), (-.05, -.4), (.02, -.1))):  # rivers
        P_ = [px(x, y) for x, y in pts]; fine = [(P_[i][0] + (P_[i + 1][0] - P_[i][0]) * u + 12 * math.sin(u * 9 + i), P_[i][1] + (P_[i + 1][1] - P_[i][1]) * u) for i in range(len(P_) - 1) for u in np.linspace(0, 1, 30)]
        d.line(fine, fill=120, width=6)
    wash = wash.filter(ImageFilter.GaussianBlur(2.5)); ink = Image.new("RGB", (W, H), (86, 72, 60)); im = Image.composite(ink, im, wash.point(lambda v: int(v * .75)))
    im.save(ROOT / "inkland.png")
    seal = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(seal); red = (192, 30, 26, 255)
    d.rounded_rectangle((10, 10, 390, 390), 26, fill=red); d.rounded_rectangle((44, 44, 356, 356), 16, outline=(0, 0, 0, 0), width=18); d.polygon([(110, 300), (290, 96), (310, 116), (130, 320)], fill=(0, 0, 0, 0))
    for y in (140, 200, 260):
        d.rectangle((96, y, 170 + (y % 3) * 10, y + 18), fill=(0, 0, 0, 0))
    seal = seal.filter(ImageFilter.GaussianBlur(1.1)); grain = Image.effect_noise((400, 400), 60).convert("L")
    a = seal.getchannel("A").point(lambda v: v); seal.putalpha(Image.composite(a, Image.new("L", (400, 400), 0), grain.point(lambda v: 255 if v > 70 else 0))); seal.save(ROOT / "seal.png")


def build(clip):
    P = Buffett(clip); land(); world("2b2622", .4); rnd = np.random.default_rng(9)
    area(160, "fff1de", 2.4, 1.6, (-1.6, -.4, 1.4), (0, 0, 0)); area(45, "e4ebf5", 2., 2., (1.4, .6, 1.6), (0, 0, 0))
    add(box(3, 3, .05, .01), solid("table", "2a1d14", .45, coat=.4, bump=(30, .08)), None, (0, 0, -.0508))
    pm = printed("inkland.png", .85); add(mesh([(-PW / 2, -PH / 2, 0), (PW / 2, -PH / 2, 0), (PW / 2, PH / 2, 0), (-PW / 2, PH / 2, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), pm)

    ink, nd, l = nodes("ink"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("070605"); p.inputs["Roughness"].default_value = .85; p.inputs["Specular IOR Level"].default_value = .2
    N = nd.new; tc, vl, nz, nz2, oi, sc, tr, mx = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeObjectInfo"), N("ShaderNodeSeparateColor"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
    vl.operation = "LENGTH"; l.new(tc.outputs["Object"], vl.inputs[0]); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .78; l.new(tc.outputs["Object"], nz.inputs["Vector"])
    nz2.inputs["Scale"].default_value = 14; nz2.inputs["Detail"].default_value = 6; l.new(tc.outputs["Object"], nz2.inputs["Vector"]); l.new(oi.outputs["Color"], sc.inputs[0])

    def M(op, a, b=None):
        n_ = N("ShaderNodeMath"); n_.operation = op
        for k, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n_.inputs[k].default_value = x
            else:
                l.new(x, n_.inputs[k])
        return n_.outputs[0]
    e = M("SUBTRACT", sc.outputs[0], M("ADD", vl.outputs["Value"], M("MULTIPLY", M("SUBTRACT", nz.outputs["Fac"], .5), 1.25)))   # how far inside the bloom's ragged edge
    inside = M("GREATER_THAN", e, 0.); body = M("ADD", M("MULTIPLY", M("EXPONENT", M("MULTIPLY", e, -22.)), .35), M("ADD", .7, M("MULTIPLY", nz2.outputs["Fac"], .22)))   # ink pools darkest at its edge
    alpha = M("MULTIPLY", M("MULTIPLY", inside, M("MINIMUM", body, .96)), sc.outputs[1]); l.new(alpha, mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(p.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nd["Material Output"].inputs["Surface"])
    disc = mesh([(math.cos(a) * 2.3, math.sin(a) * 2.3, 0) for a in np.linspace(0, TAU, 48, endpoint=False)], [tuple(range(48))])

    def bloom(at, R, z):
        o = add(disc, ink, None, (*at, z)); o.scale = (R, R, 1); o.rotation_euler.z = rnd.uniform(0, TAU); o.color = (0, 1, 0, 1)
        return o
    B = {"mill": bloom(MILL, .07, .0004), "ins": bloom(INS, .07, .0005), "sees": bloom(SEES, .06, .0006)} | {f"b{k}": bloom(c, .055, .0007 + k * .00002) for k, c in enumerate(BIZ)} | {f"i{j}": bloom(c, .06, .0009) for j, c in enumerate(INS2)}
    wash = bloom((0, 0), .55, .0012); wash.rotation_euler.z = 1.

    sm, nd, l = nodes("stroke"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("14110f"); p.inputs["Roughness"].default_value = .55
    at_, oi2, sc2, gt, tr2, mx2, nz3 = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader"), nd.new("ShaderNodeTexNoise")
    at_.attribute_name = "u"; l.new(oi2.outputs["Color"], sc2.inputs[0]); gt.operation = "LESS_THAN"; l.new(at_.outputs["Fac"], gt.inputs[0]); l.new(sc2.outputs[0], gt.inputs[1])
    dry = nd.new("ShaderNodeMath"); dry.operation = "GREATER_THAN"; nz3.inputs["Scale"].default_value = 90; nz3.inputs["Detail"].default_value = 3; l.new(nz3.outputs["Fac"], dry.inputs[0]); dry.inputs[1].default_value = .4   # the dry-brush gaps
    both = nd.new("ShaderNodeMath"); both.operation = "MULTIPLY"; l.new(gt.outputs[0], both.inputs[0]); l.new(dry.outputs[0], both.inputs[1])
    l.new(both.outputs[0], mx2.inputs[0]); l.new(tr2.outputs[0], mx2.inputs[1]); l.new(p.outputs[0], mx2.inputs[2]); l.new(mx2.outputs[0], nd["Material Output"].inputs["Surface"])

    def stroke(a, b, bend, w, z=.0015):
        A, Bv = Vector((*a, 0)), Vector((*b, 0)); d = Bv - A; side = Vector((-d.y, d.x, 0)).normalized(); k = 60; v = []
        for i in range(k):
            u = i / (k - 1); c = A + d * u + side * bend * math.sin(math.pi * u) * d.length; ww = w * (.25 + .75 * math.sin(math.pi * min(1, u * 1.15)) ** .6) * (1.15 - .3 * u)
            v.append((c + side * ww / 2, c - side * ww / 2))
        me_ = mesh([p_ + Vector((0, 0, z)) for p_, _ in v] + [q + Vector((0, 0, z)) for _, q in v], [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)])
        uu = [i / (k - 1) for i in range(k)]; me_.attributes.new("u", "FLOAT", "POINT").data.foreach_set("value", uu + uu); o = add(me_, sm); o.color = (0, 0, 0, 1)
        return o
    S = {"cash": stroke(MILL, INS, .18, .05), "sees": stroke(INS, SEES, -.15, .036), "back": stroke(SEES, INS, -.32, .018)} | {f"b{k}": stroke(INS, c, .12 * (-1) ** k, .028) for k, c in enumerate(BIZ)}
    S |= {f"p{j}": stroke((INS[0] + .19 * math.cos(a), INS[1] + .19 * math.sin(a)), (INS[0] + .08 * math.cos(a + .3), INS[1] + .08 * math.sin(a + .3)), .25, .012, .0016) for j, a in enumerate(np.linspace(.3, TAU + .3, 9, endpoint=False))}   # premiums coming in from all round

    seal = printed("seal.png", .5)
    seals = []
    for k, c in enumerate([MILL, INS, SEES] + BIZ):
        o = add(mesh([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), seal, None, (c[0] + .075, c[1] - .055, .002), (0, 0, rnd.uniform(-.12, .12)))
        s_ = .05 if k < 3 else .036; o.scale = (s_, s_, 1); seals.append(o)
    brush = empty(None, (.66, -.45, .008), (0, 0, .35)); add(rod(.006, .26, .001, 16), solid("bamboo", "b8955a", .5, bump=(200, .1)), brush, (0, 0, 0), (0, math.pi / 2, 0), smooth=True)
    add(lathe([(.007, 0), (.0075, .02), (.0035, .05), (0, .06)], 16), solid("hair", "141210", .7), brush, (.26, 0, 0), (0, math.pi / 2, 0), smooth=True)
    add(box(.18, .26, .025, .004), solid("slate", "1c1c1e", .35, coat=.4), None, (-.72, -.55, 0)); add(box(.13, .08, .002, .001), solid("inkpool", "060606", .03, coat=1.), None, (-.72, -.47, .025))

    shots = [("h", (.04, -.32, 1.72), (0, .02, 0), 30), ("m1", (MILL[0] + .05, MILL[1] - .32, .42), (MILL[0], MILL[1], 0), 45), ("m2", (-.08, -.12, .78), ((MILL[0] + INS[0]) / 2, (MILL[1] + INS[1]) / 2, 0), 40),
             ("m3", (INS[0] + .04, INS[1] - .3, .42), (*INS, 0), 45), ("m4", (INS[0], INS[1] - .5, 1.0), (*INS, 0), 36), ("m5", (INS[0] + .05, INS[1] - .28, .5), (*INS, 0), 42),
             ("m6", (SEES[0] + .05, SEES[1] - .3, .44), (*SEES, 0), 45), ("m7", (.06, -.42, 1.25), (.02, 0, 0), 32), ("m8", (INS[0], INS[1] - .34, .7), (*INS, 0), 40),
             ("m9", (INS[0] + .02, INS[1] - .38, .82), (*INS, 0), 38), ("m10", (.04, -.36, 1.8), (0, .02, 0), 30), ("z", (.04, -.4, 2.0), (0, .02, 0), 30)]

    def pose(t):
        bought, dying = P.mill(t); s, back = P.sees(t); b = P.ins(t); w = P.float(t); town = P.town(t)
        B["mill"].color = (bought * 1.0, 1 - .65 * dying, 0, 1); B["ins"].color = (b * (.75 + 1.1 * w), 1, 0, 1); B["sees"].color = (s, 1, 0, 1)
        for k in range(P.BIZ):
            B[f"b{k}"].color = (P.biz(t, k), 1, 0, 1)
        for j in range(P.INS2):
            B[f"i{j}"].color = (P.ins2(t, j) * (.8 + .5 * w), 1, 0, 1)
        wash.color = (town * 1.0, .32, 0, 1)
        S["cash"].color = (P.cash(t)[1] * 1.001, 0, 0, 1); S["sees"].color = (P.on(t, P.c("m6", 2), 1.4) * 1.001, 0, 0, 1); S["back"].color = (back * 1.001, 0, 0, 1)
        for k in range(P.BIZ):
            S[f"b{k}"].color = (P.on(t, P.c("m7", 2) + k * .35 - .4, 1.) * 1.001, 0, 0, 1)
        for j in range(9):
            S[f"p{j}"].color = (P.on(t, P.t0("m4") + .4 + j * .12, 1.) * 1.001, 0, 0, 1)
        for k, o in enumerate(seals):
            on = [bought, b, s][k] if k < 3 else P.biz(t, k - 3); o.hide_render = on < .5; o.location.z = .002 + .03 * (1 - seg(on, .5, 1.))
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 2.2 if lens > 38 else 5.)
    return pose
