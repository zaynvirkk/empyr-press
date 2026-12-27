"""Berkshire as the plan on a cork board, lit through half-open blinds on a green wall. Each move goes up as it is told, on its own
kind of paper (an index card, a torn notepad sheet, graph paper, a kraft tag), key figures circled in red marker; newspaper cuttings
and the papers of each deal go up beside them, stamped when bought; red string runs from pin to pin, and
the camera moves across the board at an angle, the light falling in stripes over curling paper."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.25, "AgX - Medium High Contrast"
BW, BH = 1.5, 2.3                     # the board
CARDS = {"m1": ((-.36, .78), "index", ("1965", "Berkshire Hathaway", "a textile mill,", "losing money")), "m2": ((.3, .86), "note", ("Stop feeding", "the mill.", "Take its cash.")),
         "m3": ((.36, .38), "index", ("1967", "National Indemnity", "insurance", "$8.6 million")), "m4": ((.42, -.02), "graph", ("Premiums in", "today. Claims", "paid years later.")),
         "m5": ((0, -.12), "float", ("FLOAT",)), "m6": ((-.4, -.48), "kraft", ("1972", "See's Candies", "$25 million")), "m7": ((.38, -.46), "note", ("Its profits buy", "the next business.", "And the next.")),
         "m8": ((-.38, .2), "graph", ("More insurers.", "More float.", "Never borrowed.")), "m9": ((-.42, -.9), "kraft", ("2024", "float", "$171 billion")), "m10": ((.44, -.95), "index", ("Worth over", "$1 trillion"))}
ORDER = list(CARDS)
LINKS = [("m1", "m2"), ("m2", "m3"), ("m3", "m4"), ("m4", "m5"), ("m3", "m5"), ("m5", "m6"), ("m6", "m7"), ("m5", "m7"), ("m5", "m8"), ("m8", "m3"), ("m7", "m9"), ("m5", "m9"), ("m9", "m10"), ("m7", "m10")]
CIRCLE = {"m3": 3, "m6": 2, "m9": 2, "m10": 1}                  # the line circled in red marker
CUTS = [((-.04, .96), "1965", ("TEXTILE MILL", "LOSING MONEY"), "m1"), ((.53, .6), "1967", ("BERKSHIRE BUYS", "AN INSURER"), "m3"), ((-.6, -.22), "1972", ("SEE'S CANDIES", "SOLD FOR", "$25 MILLION"), "m6")]


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(ROOT / name), size)


def card(key, kind, lines):
    from PIL import Image, ImageDraw
    f = f"card3_{key}.png"
    if (ROOT / f).exists():
        return printed(f, .8)
    rnd = random.Random(key); ink, red = (22, 30, 70), (178, 24, 24)
    w, h = (900, 900) if kind == "float" else (1000, 700); bg = {"index": (247, 243, 232), "note": (251, 250, 246), "graph": (246, 247, 244), "kraft": (196, 158, 112), "float": (250, 248, 242)}[kind]
    if kind == "kraft":
        ink = (38, 28, 20)
    im = Image.new("RGBA", (w, h), bg + (255,)); d = ImageDraw.Draw(im)
    if kind == "index":
        d.line([(0, 130), (w, 130)], fill=(212, 92, 84), width=4)
        for y in range(204, h, 74):
            d.line([(0, y), (w, y)], fill=(170, 196, 220), width=3)
    elif kind == "graph":
        for x in range(0, w, 40):
            d.line([(x, 0), (x, h)], fill=(186, 206, 224), width=2 if x % 200 else 4)
        for y in range(0, h, 40):
            d.line([(0, y), (w, y)], fill=(186, 206, 224), width=2 if y % 200 else 4)
    elif kind == "note":
        for x in range(10, w, 28):   # the torn perforation along the top
            d.ellipse((x - 9, -9, x + 9, 9), fill=(0, 0, 0, 0))
        d.line([(0, 40), (w, 40)], fill=(220, 220, 214), width=3)
    elif kind == "kraft":
        d.polygon([(0, 0), (150, 0), (0, 150)], fill=(0, 0, 0, 0)); d.polygon([(w, 0), (w - 150, 0), (w, 150)], fill=(0, 0, 0, 0))
        d.ellipse((w / 2 - 46, 34, w / 2 + 46, 126), fill=(232, 222, 200, 255)); d.ellipse((w / 2 - 22, 58, w / 2 + 22, 102), fill=(0, 0, 0, 0))
    for _ in range(900 if kind == "kraft" else 300):   # fibres and wear
        x, y = rnd.randrange(w), rnd.randrange(h); c = tuple(max(0, v - rnd.randint(6, 22)) for v in bg)
        if im.getpixel((x, y))[3]:
            d.point((x, y), fill=c + (255,))
    if kind == "float":
        d.rectangle((14, 14, w - 15, h - 15), outline=(30, 30, 34), width=6)
        d.text((w / 2, h / 2 - 50), "FLOAT", font=font("hand.ttf", 260), fill=red, anchor="mm")
        for k in range(3):
            d.line([(160, h / 2 + 95 + k * 6), (w - 160, h / 2 + 105 + k * 4)], fill=red, width=7)
        d.text((w / 2, h / 2 + 210), "the money in between", font=font("hand.ttf", 76), fill=ink, anchor="mm")
    else:
        top = 150 if kind == "kraft" else 70
        for i, s in enumerate(lines):
            y = top + i * 128; c = red if i == 0 and s[:2] in ("19", "20") else ink; d.text((70, y), s, font=font("hand.ttf", 120 if i == 0 else 104), fill=c)
            if CIRCLE.get(key) == i:
                x1 = 70 + d.textlength(s, font=font("hand.ttf", 104))
                for k in range(3):
                    d.ellipse((40 + k * 4, y - 6 + k * 3, x1 + 40 - k * 5, y + 140 - k * 2), outline=red, width=6)
    im.save(ROOT / f)
    return printed(f, .8)


def cutting(i, year, head):
    """A newspaper cutting: torn edges, a headline, the body only as grey lines of type."""
    from PIL import Image, ImageDraw
    f = f"cut_{i}.png"
    if not (ROOT / f).exists():
        rnd = random.Random(i); w, h = 760, 860; im = Image.new("RGBA", (w, h), (233, 228, 212, 255)); d = ImageDraw.Draw(im)
        d.text((40, 36), year, font=font("mono.ttf", 34), fill=(70, 66, 60)); d.line([(40, 86), (w - 40, 86)], fill=(40, 38, 36), width=3)
        for k, s in enumerate(head):
            size = 84
            while d.textlength(s, font=font("serif.ttf", size)) > w - 90:
                size -= 4
            d.text((40, 104 + k * 92), s, font=font("serif.ttf", size), fill=(24, 22, 20))
        y0 = 120 + len(head) * 92
        for col in range(2):
            for y in range(y0, h - 40, 30):
                d.rectangle((40 + col * 350, y, 40 + col * 350 + rnd.randint(250, 320), y + 12), fill=(120, 116, 108))
        for side in range(4):   # tear the edges
            for k in range(0, w if side < 2 else h, 6):
                r = rnd.randint(2, 12); x, y = ((k, 0 if side == 0 else h) if side < 2 else (0 if side == 2 else w, k))
                d.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 0))
        im.save(ROOT / f)
    return printed(f, .9)


def label():
    """The chocolate box's lid: cream with a red ribbon and a hand-lettered name."""
    from PIL import Image, ImageDraw
    if not (ROOT / "lid.png").exists():
        w, h = 900, 600; im = Image.new("RGB", (w, h), (245, 238, 226)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w - 1, h - 1), outline=(40, 34, 30), width=26); d.rectangle((w // 2 - 40, 0, w // 2 + 40, h), fill=(196, 22, 40)); d.rectangle((0, h // 2 - 40, w, h // 2 + 40), fill=(196, 22, 40))
        d.ellipse((w / 2 - 190, h / 2 - 120, w / 2 + 190, h / 2 + 120), fill=(245, 238, 226), outline=(40, 34, 30), width=8)
        d.text((w / 2, h / 2 - 20), "See's", font=font("serif.ttf", 120), fill=(40, 34, 30), anchor="mm"); d.text((w / 2, h / 2 + 70), "CANDIES", font=font("text.ttf", 42), fill=(40, 34, 30), anchor="mm")
        im.save(ROOT / "lid.png")
    return printed("lid.png", .5)


def stamped(src, year):
    from PIL import Image, ImageDraw
    f = f"stamp_{src[:-4]}_{year or 'x'}.png"
    if not (ROOT / f).exists():
        im = Image.open(ROOT / src).convert("RGBA"); st = Image.new("RGBA", (620, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(st); red = (184, 24, 30, 215)
        d.rounded_rectangle((10, 10, 610, 250), 22, outline=red, width=14); d.text((310, 105 if year else 130), "BOUGHT", font=font("black.ttf", 120), fill=red, anchor="mm")
        if year:
            d.text((310, 200), year, font=font("mono.ttf", 56), fill=red, anchor="mm")
        st = st.rotate(14, expand=True, resample=Image.BICUBIC); im.alpha_composite(st, (im.width - st.width - 60, im.height - st.height - 40)); im.save(ROOT / f)
    return printed(f, .7)


def paper(w, h, curl, lean):
    """A sheet hanging from its pin: flat at the top, its lower corners lifting off the board."""
    nx, ny = 10, 8; v, uv = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, q = i / nx, j / ny; d = curl * (1 - q) ** 2.4 * (.45 + .55 * (u if lean > 0 else 1 - u)) + .0015 * math.sin(math.pi * u)
            v.append(((u - .5) * w, -d, (q - .5) * h)); uv.append((u, q))
    return mesh(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], uv)


def docs(P, when):
    """Berkshire's deal papers beside its cards: each paper, where it is pinned, its size, and how far it is up at time t."""
    biz = lambda k: (lambda t: P.on(t, when[k]) if k in when else P.biz(t, k))
    mill, sees = (lambda t: P.mill(t)[0]), (lambda t: P.sees(t)[0])
    d = [(stamped("cert.png", "1965"), (-.02, .56), .34, .238, mill), (stamped("policy.png", "1967"), (.08, .2), .2, .27, P.ins), (label(), (-.22, -.70), .24, .16, sees)]
    d += [(stamped("biz.png", ""), (.0 + .17 * (k % 2), -.63 - .11 * (k // 2)), .15, .105, biz(k)) for k in range(8)]   # the businesses bought, in a grid
    return d + [(cutting(i, year, head), at, .23, .26, {"m1": mill, "m3": P.ins, "m6": sees}[key]) for i, (at, year, head, key) in enumerate(CUTS)]


def pinboard(clip, P, rnd, root, frame=True, when=None, story=None):
    """The board itself under root, in its own frame (face at y = 0, looking to -y, x across, z up): cork in an oak frame (frame False:
    the papers alone, for a wall that is cork already), the move cards, the deal papers, pins and red string. WHEN may give the second
    a card (by key) or a business bought (by number) goes up. STORY gives the CARDS, LINKS and docs(P, when) (Berkshire's, here, by
    default). Returns pose(t) and the cards {key: (object, at, pin)}."""
    when, story = when or {}, story or sys.modules[__name__]
    import desk
    desk.pictures()
    if frame:
        add(box(BW, BH, .02, .002), corkmat(), root, (0, .03, 0), (math.pi / 2, 0, 0))
    oak = solid("oak", "9a6a3e", .45, coat=.3, bump=(40, .1))
    for x, y, w_, h_ in ((0, BH / 2 + .02, BW + .08, .045), (0, -BH / 2 - .02, BW + .08, .045), (-BW / 2 - .02, 0, .045, BH), (BW / 2 + .02, 0, .045, BH)) if frame else ():
        add(box(w_, .045, h_, .005), oak, root, (x, .0, y - h_ / 2))
    red = solid("pinred", "c8102e", .25, coat=1.)
    pin = join((ball(.011, (1, 1, .8), 16), (0, -.012, 0)), (rod(.007, .012, .002, 12), Matrix.Rotation(math.pi / 2, 4, "X")))
    pins = crowd("pins", [(pin, red)], 100); pins.obj.parent = root

    def pinned(m, w, h, at, tilt, z, curl):
        o = add(paper(w, h, curl, rnd.choice((-1, 1))), m, root, (at[0], z, at[1]), (0, tilt, 0)); o["y"] = z
        return o
    cards = {}
    for k, (key, (at, kind, lines)) in enumerate(story.CARDS.items()):
        w, h = (.36, .36) if kind == "float" else (.4, .28); o = pinned(card(key, kind, lines), w, h, at, rnd.normal(0, .05), -.02 - k * .0012, .004 if kind == "float" else .012)
        cards[key] = (o, at, (at[0], at[1] + h / 2 - .035))
    papers = [(pinned(m, w, h, at, rnd.normal(0, .07), -.004 - i * .0006, .004), at, (at[0], at[1] + h / 2 - .025), up) for i, (m, at, w, h, up) in enumerate(story.docs(P, when))]
    sm = drawn_string()

    def string(a, b):
        A, B = Vector((a[0], -.035, a[1])), Vector((b[0], -.035, b[1])); k = 40; sag = .012 * (B - A).length; pts = [A.lerp(B, i / (k - 1)) + Vector((0, 0, -sag * math.sin(math.pi * i / (k - 1)))) for i in range(k)]
        me_ = tube(pts, .0022, 6); o = add(me_, sm, root); vs = [v.co for v in me_.vertices]; L = (B - A).length
        me_.attributes.new("u", "FLOAT", "POINT").data.foreach_set("value", [max(0., min(1., (Vector(v) - A).dot(B - A) / L / L)) for v in vs]); o.color = (0, 0, 0, 1)
        return o
    strings = [(a, b, string(cards[a][2], cards[b][2])) for a, b in story.LINKS]

    def pose(t):
        pp = []
        for key in cards:
            o, at, top = cards[key]; on = P.on(t, when.get(key, clip.t0(key) + .3), .7); o.hide_render = on < .01; o.location.y = o["y"] - .25 * (1 - out(on)); pp.append((top, on, o["y"]))
        for o, at, top, up in papers:
            on = up(t); o.hide_render = on < .01; o.location.y = o["y"] - .25 * (1 - out(on)); pp.append((top, on, o["y"]))
        for a, b, o in strings:
            u = when.get(b, clip.t0(b) + .3); o.color = (1.001 * (P.on(t, u) if P.flash(t) else seg(t, u + .7, u + 2.1)), 0, 0, 1)   # in the hook a string is up when its card is
        xyz = [(x, y - .002, z) if on > .99 else (0, 50, 0) for (x, z), on, y in pp][:100]; xyz += [(0, 50, 0)] * (100 - len(xyz)); pins(xyz, np.zeros((100, 3)), np.ones(100))
    return pose, cards


def corkmat(name="cork"):
    """Cork in the object's own coordinates, so a board and a plain of any size share its grain."""
    cork, nd, l = nodes(name); p = nd["Principled BSDF"]; vr, nz, rp, bp, tc = nd.new("ShaderNodeTexVoronoi"), nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB"), nd.new("ShaderNodeBump"), nd.new("ShaderNodeTexCoord")
    l.new(tc.outputs["Object"], vr.inputs["Vector"]); l.new(tc.outputs["Object"], nz.inputs["Vector"])
    vr.inputs["Scale"].default_value = 347.; nz.inputs["Scale"].default_value = 60.; nz.inputs["Detail"].default_value = 8; mx = nd.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    l.new(vr.outputs["Distance"], mx.inputs[0]); l.new(nz.outputs["Fac"], mx.inputs[1]); l.new(mx.outputs[0], rp.inputs["Fac"]); rp.color_ramp.elements[0].color = rgb("7a5232"); rp.color_ramp.elements[1].position = .5; rp.color_ramp.elements[1].color = rgb("b48659")
    l.new(rp.outputs["Color"], p.inputs["Base Color"]); l.new(mx.outputs[0], bp.inputs["Height"]); bp.inputs["Strength"].default_value = .25; l.new(bp.outputs[0], p.inputs["Normal"]); p.inputs["Roughness"].default_value = .9
    return cork


def drawn_string(color="b3121c", rough=.7):
    """Red string that is only there up to the object's red channel along its u (0 at its start, 1 at its end)."""
    sm, nd, l = nodes("string"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb(color); p.inputs["Roughness"].default_value = rough
    at_, oi, sc, lt, tr, mx2 = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    at_.attribute_name = "u"; l.new(oi.outputs["Color"], sc.inputs[0]); lt.operation = "LESS_THAN"; l.new(at_.outputs["Fac"], lt.inputs[0]); l.new(sc.outputs[0], lt.inputs[1])
    l.new(lt.outputs[0], mx2.inputs[0]); l.new(tr.outputs[0], mx2.inputs[1]); l.new(p.outputs[0], mx2.inputs[2]); l.new(mx2.outputs[0], nd["Material Output"].inputs["Surface"])
    return sm


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(4); world("c9c2b4", .25)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 7., math.radians(1.), rgb("ffe9cc")[:3]
    sun.rotation_euler = Vector((-1., -.5, .55)).to_track_quat("Z", "Y").to_euler()   # low from the left, through the blinds
    slat = solid("slat", "e8e2d6", .6)
    for z in np.arange(-2.2, 3.2, .085):   # the blinds: unseen, only their stripes fall across the board
        o = add(box(.06, 2.2, .004, 0), slat, None, (-1.7, -.7, z), (0, math.radians(-18), 0)); o.visible_camera = False; o.visible_glossy = False
    area(40, "e8eef6", 2, 2, (1.4, -2.2, .4), (0, 0, 0))
    add(box(6, .2, 6, 0), solid("wall", "2f4a44", .85, bump=(6, .1)), None, (0, .14, -3))
    haze, nd, l = nodes("haze"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .02; vol.inputs["Anisotropy"].default_value = .6
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(2.6, 1.3, 3., 0), haze, None, (0, -.7, -1.5))
    pose_board, cards = pinboard(clip, P, rnd, empty())
    oak = solid("ledge", "9a6a3e", .45, coat=.3, bump=(40, .1))
    # the ledge under the board: the spool of red string, a tin of pins, a marker
    add(box(BW + .1, .17, .028, .004), oak, None, (0, -.08, -BH / 2 - .07))
    zl = -BH / 2 - .042; red, steel = solid("pinred", "c8102e", .25, coat=1.), solid("pinsteel", "c9ccd1", .2, metal=1.)
    sp = empty(None, (.42, -.09, zl), (0, 0, .4)); wd = solid("spoolwood", "c49a68", .5)
    add(rod(.045, .008, .002, 32), wd, sp); add(rod(.032, .06, .004, 32), solid("thread", "b3121c", .8, bump=(600, .3)), sp, (0, 0, .008)); add(rod(.045, .008, .002, 32), wd, sp, (0, 0, .068))
    tin = empty(None, (.2, -.07, zl)); add(rod(.05, .028, .004, 40), steel, tin)
    for k in range(9):
        a, r = rnd.uniform(0, TAU), rnd.uniform(0, .035); add(ball(.009, u=12), red, tin, (r * math.cos(a), r * math.sin(a), .028))
    mk = empty(None, (-.3, -.1, zl + .009), (0, math.pi / 2, .25)); add(rod(.009, .13, .003, 16), solid("marker", "141414", .3, coat=.6), mk); add(rod(.0095, .045, .003, 16), red, mk, (0, 0, .135))
    # a clamp lamp on the frame's corner, its warm pool on the board
    la = empty(None, (-.7, -.03, BH / 2 + .02)); add(rod(.01, .32, .003, 12), steel, la, (0, 0, 0), (math.radians(-55), 0, 0))
    shade = empty(None, (0, 0, 0)); aim(shade, (-.55, -.3, BH / 2 + .2), (-.2, 0, .5)); add(lathe([(.11, 0), (.1, .02), (.05, .1), (.02, .13), (0, .135)], 40), solid("shade", "1c2a26", .3, coat=.8), shade, smooth=True)
    add(ball(.03, u=16), solid("bulb", "ffd9a0", glow=25.), shade, (0, 0, .05)); sl = Vector((-.55, -.3, BH / 2 + .2)); spot(60, "ffc98a", 70, .02, sl + (Vector((-.2, 0, .5)) - sl).normalized() * .05, (-.2, 0, .5))


    def near(key, lens=38):  # at an angle across the board, from its middle outwards, the card low in the frame for the words above it
        (cx, cz), s = CARDS[key][0], (1 if CARDS[key][0][0] < 0 else -1)
        return (key, (cx + .4 * s, -.8, cz + .16), (cx - .05 * s, 0, cz + .08), lens)
    shots = [("h", (.75, -1.05, -.05), (-.05, 0, -.2), 26)] + [near(k) for k in ORDER[:9]]
    shots[5] = ("m5", (.42, -.85, -.32), (-.02, 0, -.06), 34); shots[7] = ("m7", (-.4, -.9, -.4), (.2, 0, -.55), 34); shots[8] = ("m8", (.0, -.85, .16), (.4, 0, .02), 36)
    shots += [("m10", (.45, -2.3, .1), (0, 0, -.05), 30), ("z", (.5, -2.65, .12), (0, 0, -.05), 30)]

    def pose(t):
        pose_board(t)
        loc, at, lens = glide(t, clip, shots, 1.8, .07); shoot(loc, at, lens, 2.4 if lens < 34 else 1.8)
    return pose
