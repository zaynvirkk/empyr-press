"""TSMC in the dive (dive.py): Morris Chang's plan on the board, and behind its photographs four places seen once each, in the order
the story reaches them, each in its own hour: the science park as it stands today, by night, its fabs lit and steaming;
Hsinchu in 1985 at sunset, flooded rice paddies under green hills, a brick farmhouse, a roadside shrine, egrets and betel palms;
the first fab standing in those paddies in 1987, at dusk, its lights coming on as it opens; and the cleanroom inside, where every customer's order rides the rails.
Across the board the designs go to the factory, every company's order goes in, the wafers come back out to them, and Intel, which
said no, ends up paying."""
import board
from dive import ground, haze, street
from estate import lit, masonry
from stage import *
from mathutils import Euler

PAPER = {  # each move's paper: its kind, its typed lines, the line run over with highlighter, its figure circled in marker
    "m1": ("index", ("Taiwan asks", "Morris Chang to build", "a chip industry."), 2, None),
    "m2": ("sticky0", ("Can't beat Intel", "at design.", "So don't design."), 2, None),
    "m3": ("note", ("Only make chips.", "For anyone", "who designs one."), 0, None),
    "m4": ("graph", ("Asked to invest:", "Intel, TI,", "Motorola."), None, "No"),
    "m5": ("float", ("opened in 1987",), None, "TSMC"),
    "m6": ("index", ("We will never", "compete with", "our customers."), 1, None),
    "m7": ("sticky1", ("Nvidia never", "built a factory."), 1, None),
    "m8": ("note", ("Every order makes", "the factories", "better."), 2, None),
    "m9": ("kraft", ("Intel said no.", "Now it pays TSMC", "to make some", "of its chips."), None, None),
    "m10": ("index", ("Worth over",), None, "$1T"),
}
YEAR = {"m1": "1985"}
HEADS = {}
CARDS = {"m1": ((-.30, .82), "index", ()), "m2": ((.30, .86), "note", ()), "m3": ((.34, .50), "note", ()), "m4": ((-.37, .22), "graph", ()), "m5": ((0, -.08), "float", ()),
         "m6": ((.40, -.36), "index", ()), "m7": ((-.40, -.48), "note", ()), "m8": ((.40, -.66), "graph", ()), "m9": ((-.36, -.92), "kraft", ()), "m10": ((.44, -.97), "index", ())}
LINKS = [("m1", "m2"), ("m2", "m3"), ("m3", "m5"), ("m4", "m5"), ("m5", "m6"), ("m6", "m7"), ("m5", "m8"), ("m3", "m8"), ("m4", "m9"), ("m9", "m5"), ("m8", "m10"), ("m9", "m10")]
CUTS = [((-.62, .92), "1983", ("25 years at", "Texas", "Instruments"), "m1"), ((.40, -.04), "1987", ("Philips and", "Taiwan back", "TSMC"), "m5")]
FIRMS = ("Apple", "Nvidia", "AMD", "Qualcomm", "MediaTek", "Broadcom")   # chip companies TSMC makes for
TAGS = [(-.06 + .16 * (k % 2), -.42 - .1 * (k // 2)) for k in range(6)]
INTEL = (-.06, -.72)
SUN = (-.55, -.5, .5)                       # the board's sun
WSUN = ((-.25, .95, .2), "ff9a55", 5.5, 2.)    # the places' sun: setting over the hills ahead of the paddies, a deep gold, its shadows soft (2 degrees across)
VIEW, GRADE, EXPOSURE = "ACES", "None", .9     # the ACES 1.0 filmic tone map, board and places alike, so every photo matches its place
FINISH = {"glow": 1.1, "size": 7, "lift": (.985, 1., 1.025), "gamma": (1., 1., 1.), "gain": (1.03, 1., .96)}
PHOTOS = {"park": (.66, .24, .03), "land": (-.65, .55, -.04), "fab": (-.64, -.06, .05), "clean": (.66, -.6, .04)}
LAND, CLEAN = Vector((20000, 0, 0)), Vector((40000, 0, 0))
WORLD = {"park": LAND, "land": LAND, "fab": LAND, "clean": CLEAN}
ENTRY = {"park": ((-280, 450, 70), (60, 820, 18)), "land": ((-17, -60, 2.8), (-28, 60, 7)), "fab": ((57, 92, 3.2), (50, 200, 14)), "clean": ((-1.4, -6, 1.9), (0, 40, 1.3))}
FOCUS = {"park": ((40, 760, 20), 11.), "land": ((-30, 42, 4), 4.), "fab": ((45, 165, 12), 5.6), "clean": ((0, 14, 1.3), 1.8)}   # each place's focus and aperture
HOUSE, FIRST, SHRINE = (-30, 52), (75, 230), (7, -17.5)        # the farmhouse; the first fab; the roadside shrine
PARK = [(-420, 700, 230, 130, 30), (-60, 640, 260, 150, 34), (330, 700, 220, 130, 30), (-300, 980, 250, 140, 32), (120, 950, 270, 150, 34),
        (520, 980, 230, 140, 32), (-620, 1000, 200, 120, 28), (-180, 1260, 240, 140, 32), (300, 1250, 240, 140, 32)]   # today's fabs: x, y, w, d, h


class Plot:
    def __init__(self, clip):
        self.t0 = clip.t0

    def flash(self, t):   # before the first move the board shows the whole plan, as the hook
        return t < self.t0("m1")

    def on(self, t, a, d=.8):
        return 1. if self.flash(t) else seg(t, a, a + d)


def up(clip, C):
    return {k: C[k] for k in CARDS} | {f"tag{k}": C["tags"] + .12 * k for k in range(6)} | {"intel": C["intel"]}


def tag(name):
    """A white card pinned up for each chip company, its name in black marker."""
    from PIL import Image, ImageDraw
    f = f"tsmc_tag_{name}.png"
    if not (ROOT / f).exists():
        rnd = random.Random(name); w, h = 700, 490; im = Image.new("RGBA", (w, h), (248, 242, 232, 255)); d = ImageDraw.Draw(im)
        d.line([(0, 96), (w, 96)], fill=(206, 72, 66), width=4)
        fn = board.font("marker.ttf", 140)
        while d.textlength(name, font=fn) > w - 110:
            fn = board.font("marker.ttf", fn.size - 6)
        d.text((w / 2 + rnd.uniform(-10, 10), h / 2 + 40), name, font=fn, fill=(26, 24, 28), anchor="mm")
        for _ in range(700):
            x, y = rnd.randrange(w), rnd.randrange(h); c = im.getpixel((x, y)); k = rnd.randint(5, 16); d.point((x, y), fill=tuple(max(0, v - k) for v in c[:3]) + (255,))
        im.save(ROOT / f)
    return printed(f, .8)


def docs(P, when):
    """The cuttings, and a card for every chip company that sends its designs."""
    d = [(board.cutting(i, year, head), at, .23, .26, (lambda t, k=key: P.on(t, when[k] + .3))) for i, (at, year, head, key) in enumerate(CUTS)]
    d += [(tag(n), TAGS[k], .15, .105, (lambda t, k=k: P.on(t, when[f"tag{k}"], .5))) for k, n in enumerate(FIRMS)]
    return d + [(tag("Intel"), INTEL, .15, .105, lambda t: P.on(t, when["intel"], .5))]


def design():
    """A chip design as its makers send it: a blue sheet of white cells and wires."""
    from PIL import Image, ImageDraw
    if not (ROOT / "tsmc_design.png").exists():
        rnd = random.Random(7); w, h = 700, 500; im = Image.new("RGB", (w, h), (30, 64, 140)); d = ImageDraw.Draw(im); ink = (226, 234, 248)
        d.rectangle((14, 14, w - 15, h - 15), outline=ink, width=5)
        for _ in range(26):
            x, y = rnd.randrange(40, w - 160), rnd.randrange(40, h - 120); d.rectangle((x, y, x + rnd.randint(40, 130), y + rnd.randint(30, 90)), outline=ink, width=3)
        for _ in range(40):
            x, y = rnd.randrange(30, w - 30), rnd.randrange(30, h - 30); x2, y2 = (x + rnd.randint(-160, 160), y) if rnd.random() < .5 else (x, y + rnd.randint(-120, 120)); d.line([(x, y), (x2, y2)], fill=ink, width=2)
        im.save(ROOT / "tsmc_design.png")
    return printed("tsmc_design.png", .7)


def order():
    """An order slip: ORDER across the top in red marker, its lines filled in with blue ballpoint scrawl."""
    from PIL import Image, ImageDraw
    if not (ROOT / "tsmc_order.png").exists():
        rnd = random.Random(11); w, h = 620, 440; im = Image.new("RGB", (w, h), (250, 247, 240)); d = ImageDraw.Draw(im)
        d.text((w / 2, 70), "ORDER", font=board.font("marker.ttf", 104), fill=(200, 40, 46), anchor="mm"); d.line([(30, 128), (w - 30, 128)], fill=(200, 40, 46), width=4)
        for k in range(4):
            y = 190 + 64 * k; d.line([(40, y + 14), (w - 40, y + 14)], fill=(190, 196, 206), width=2); x, end, pts = 52., w - 60 - rnd.randint(0, 220), []
            while x < end:
                pts.append((x, y + rnd.uniform(-10, 6))); x += rnd.uniform(6, 12)
            d.line(pts, fill=(36, 62, 150), width=4, joint="curve")
        im.save(ROOT / "tsmc_order.png")
    return printed("tsmc_order.png", .7)


def wafer(r=.02):
    """A silicon wafer lying flat: its dies a fine grid under a sheen of gold, green and teal, a grey rim and the flat at its foot."""
    from PIL import Image, ImageDraw
    f = "tsmc_wafer.png"
    if not (ROOT / f).exists():
        n = 640; c = n / 2; R = c - 6; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); px = im.load()
        stops = [(0., (196, 168, 92)), (.35, (92, 150, 104)), (.7, (58, 142, 150)), (1., (186, 160, 96))]
        for y in range(n):
            for x in range(n):
                dx, dy = x - c, y - c
                if dx * dx + dy * dy > R * R or dy > R * .93:
                    continue
                k = ((x + .6 * y) / (1.1 * n)) % 1.
                for (k0, c0), (k1, c1) in zip(stops, stops[1:]):
                    if k <= k1:
                        q = (k - k0) / (k1 - k0); col = [round(a + (b - a) * q) for a, b in zip(c0, c1)]; break
                px[x, y] = (*col, 255)
        d = ImageDraw.Draw(im)
        for g in range(int(c % 30), n, 30):
            d.line([(g, 0), (g, n)], fill=(28, 36, 40, 255), width=2); d.line([(0, g), (n, g)], fill=(28, 36, 40, 255), width=2)
        mask = Image.new("L", (n, n), 0); md = ImageDraw.Draw(mask); md.ellipse((c - R, c - R, c + R, c + R), fill=255); md.rectangle((0, c + R * .93, n, n), fill=0)
        rim = Image.new("L", (n, n), 0); rd = ImageDraw.Draw(rim); rd.ellipse((c - R, c - R, c + R, c + R), fill=255); rd.ellipse((c - R + 16, c - R + 16, c + R - 16, c + R - 16), fill=0)
        im.paste((176, 182, 188, 255), (0, 0), rim); im.putalpha(mask); im.save(ROOT / f)
    k = 48; v = [(0, 0, 0)] + [(r * math.cos(TAU * i / k), r * math.sin(TAU * i / k), 0) for i in range(k)]
    uv = [(.5, .5)] + [(.5 + .5 * math.cos(TAU * i / k), .5 + .5 * math.sin(TAU * i / k)) for i in range(k)]
    return mesh(v, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], uv), printed(f, .22)


def money(clip, C, rnd, kit):
    """Designs from every chip company to the factory, their orders into the cleanroom, wafers back out to them, and Intel's money
    to the factory it turned down."""
    ONCARD = kit.ONCARD; ON = .046   # lying on a company's card
    slip = lambda: mesh([(-.035, -.025, 0), (.035, -.025, 0), (.035, .025, 0), (-.035, .025, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])   # one each: a mesh wears one paper
    dm, om = design(), order(); wafer_, wm = wafer()
    FABP, CLEANP = (*PHOTOS["fab"][:2], .05), (*PHOTOS["clean"][:2], .05)
    out = []
    for k, (x, y) in enumerate(TAGS):   # each company's design, off its card and to the factory
        t = C["tags"] + .12 * k + .55
        out.append((add(slip(), dm), [(t, (x, y, ON), rnd.uniform(-.2, .2)), (t + .85, FABP, 0.), None]))
    for k, (x, y) in enumerate(TAGS):   # each company's order, into the cleanroom
        t = C["orders"] + .08 * k
        out.append((add(slip(), om), [(t, (x, y, ON + .001), rnd.uniform(-.2, .2)), (t + .85, CLEANP, 0.), None]))
    for k, (x, y) in enumerate(TAGS):   # and its chips back out, a wafer onto its card
        t = C["wafers"] + .1 * k
        out.append((add(wafer_, wm), [(t, CLEANP, 0.), (t + .85, (x + .056, y + .03, ON), 0.)]))
    for k in range(4):   # Apple's and Nvidia's best chips: two more wafers each
        t = C["apple"] + .14 * k; x, y = TAGS[k % 2]
        out.append((add(wafer_, wm), [(t, CLEANP, 0.), (t + .8, (x + .056 - .011 * (k // 2 + 1), y + .03 + .004 * (k // 2 + 1), ON + .0008 * (k // 2 + 1)), 0.)]))
    for j in range(2):   # Intel pays: two bundles from its card to TSMC's
        t = C["pays"] + .15 * j
        out.append((kit.bundle(), [(t, (*INTEL, ON + .004), .1), (t + .9, (.02 - .03 * j, -.16 + .02 * j, ONCARD + j * .012), -.08 + .1 * j)]))
    t = C["intelchips"]
    out.append((add(wafer_, wm), [(t, CLEANP, 0.), (t + .85, (INTEL[0] + .056, INTEL[1] + .03, ON), 0.)]))   # and gets its chips made
    return out


# ---- materials

def glass(name, tint="c4dad8", rough=.03):
    """Window glass: light passes through it, tinted, and it mirrors the sky."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb(tint); p.inputs["Roughness"].default_value = rough
    p.inputs["Transmission Weight"].default_value = 1.; p.inputs["IOR"].default_value = 1.45
    return m


def clad(name, color, rough=.38):
    """Painted metal cladding: upright ribs every 30 cm across every face, faint streaks of weather."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]
    tc, sx, ad, cb, wv, bp, nz, mx = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeCombineXYZ", "ShaderNodeTexWave", "ShaderNodeBump", "ShaderNodeTexNoise", "ShaderNodeMix"))
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[0], ad.inputs[0]); l.new(sx.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx.outputs[2], cb.inputs[2])
    wv.wave_type, wv.bands_direction, wv.wave_profile = "BANDS", "X", "SIN"; wv.inputs["Scale"].default_value = 1.05; wv.inputs["Distortion"].default_value = 0.; l.new(cb.outputs[0], wv.inputs["Vector"])
    bp.inputs["Strength"].default_value = .3; bp.inputs["Distance"].default_value = .03; l.new(wv.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
    nz.inputs["Scale"].default_value = .08; nz.inputs["Detail"].default_value = 6; l.new(cb.outputs[0], nz.inputs["Vector"]); mx.data_type = "RGBA"; mx.inputs[6].default_value = rgb(color)
    mx.inputs[7].default_value = [c * .86 for c in rgb(color)[:3]] + [1]; l.new(nz.outputs["Fac"], mx.inputs["Factor"])
    ao, dk = nd.new("ShaderNodeAmbientOcclusion"), nd.new("ShaderNodeMix"); ao.samples = 8; ao.inputs["Distance"].default_value = 1.5   # darker in the corners and seams
    dk.data_type, dk.blend_type = "RGBA", "MULTIPLY"; dk.inputs["Factor"].default_value = .7; l.new(mx.outputs[2], dk.inputs[6]); l.new(ao.outputs["AO"], dk.inputs[7]); l.new(dk.outputs[2], p.inputs["Base Color"])
    rn, rr = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeMapRange"); rn.inputs["Scale"].default_value = .6; rn.inputs["Detail"].default_value = 5; l.new(cb.outputs[0], rn.inputs["Vector"])   # a roughness map
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough - .1, rough + .15; l.new(rn.outputs["Fac"], rr.inputs["Value"]); l.new(rr.outputs[0], p.inputs["Roughness"])
    p.inputs["Coat Weight"].default_value = .15
    return m


def leaves(name, c1, c2, rough=.7, thru=.3, sheen=.25):
    """Foliage, each plant its own shade between c1 and c2, its surface broken up by clumps of leaves; thru of the light passes
    through it (thin leaves glowing against the sun), and a warm sheen rims it at grazing angles."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; oi, rp, tc, nz, bp = (nd.new(k) for k in ("ShaderNodeObjectInfo", "ShaderNodeValToRGB", "ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
    rp.color_ramp.elements[0].color = rgb(c1); rp.color_ramp.elements[1].color = rgb(c2); l.new(oi.outputs["Random"], rp.inputs["Fac"]); l.new(rp.outputs["Color"], p.inputs["Base Color"])
    nz.inputs["Scale"].default_value = 16.; nz.inputs["Detail"].default_value = 6; l.new(tc.outputs["Object"], nz.inputs["Vector"]); bp.inputs["Strength"].default_value = .8; l.new(nz.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs[0], p.inputs["Normal"]); p.inputs["Roughness"].default_value = rough; p.inputs["Specular IOR Level"].default_value = .3
    p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Tint"].default_value = rgb("ffe2b0")
    tl, ms = nd.new("ShaderNodeBsdfTranslucent"), nd.new("ShaderNodeMixShader"); l.new(rp.outputs["Color"], tl.inputs["Color"]); l.new(bp.outputs[0], tl.inputs["Normal"])
    ms.inputs[0].default_value = thru; l.new(p.outputs[0], ms.inputs[1]); l.new(tl.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], nd["Material Output"].inputs["Surface"])
    return m


def tiles(name):
    """Curved terracotta roof tiles in rows down the slope."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; tc, wv, bp, nz, mx = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexWave", "ShaderNodeBump", "ShaderNodeTexNoise", "ShaderNodeMix"))
    wv.wave_type, wv.bands_direction, wv.wave_profile = "BANDS", "X", "SIN"; wv.inputs["Scale"].default_value = 1.6; l.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .06; l.new(wv.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
    nz.inputs["Scale"].default_value = 1.2; l.new(tc.outputs["Object"], nz.inputs["Vector"]); mx.data_type = "RGBA"; mx.inputs[6].default_value = rgb("a4502f"); mx.inputs[7].default_value = rgb("6e3a26")
    l.new(nz.outputs["Fac"], mx.inputs["Factor"]); ao, dk, rr = nd.new("ShaderNodeAmbientOcclusion"), nd.new("ShaderNodeMix"), nd.new("ShaderNodeMapRange"); ao.samples = 8; ao.inputs["Distance"].default_value = .5
    dk.data_type, dk.blend_type = "RGBA", "MULTIPLY"; dk.inputs["Factor"].default_value = .8; l.new(mx.outputs[2], dk.inputs[6]); l.new(ao.outputs["AO"], dk.inputs[7]); l.new(dk.outputs[2], p.inputs["Base Color"])
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .5, .78; l.new(nz.outputs["Fac"], rr.inputs["Value"]); l.new(rr.outputs[0], p.inputs["Roughness"])
    return m


def ripples():
    """A tiling normal map of wind ripples: wave trains with whole-number wavenumbers summed into a height field, each pixel the
    surface normal in object space."""
    from PIL import Image
    f = "tsmc_ripples.png"
    if not (ROOT / f).exists():
        n = 512; y, x = np.mgrid[0:n, 0:n] / n * TAU; h = np.zeros((n, n)); r = np.random.default_rng(5)
        for kx, ky in r.integers(-9, 10, (40, 2)):
            if kx or ky:
                h += np.sin(kx * x + ky * y + r.uniform(0, TAU)) / math.hypot(kx, ky) ** 1.6
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3., (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.; L = np.sqrt(gx * gx + gy * gy + 1)
        Image.fromarray((np.dstack([-gx / L, gy / L, 1 / L]) * 127.5 + 127.5).astype(np.uint8)).save(ROOT / f)
    return bpy.data.images.load(str(ROOT / f))


def water(name):
    """Paddy water: clear, so the mud shows through it and the sun's caustics play on the mud, murky green-brown with depth, its
    surface rippled by a normal map and a roughness map, mirroring the sky at grazing angles."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; tc, mp, im, nm, nz, rr, va = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeNormalMap", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeVolumeAbsorption"))
    p.inputs["Base Color"].default_value = (1., 1., 1., 1.); p.inputs["Transmission Weight"].default_value = 1.; p.inputs["IOR"].default_value = 1.33
    mp.inputs["Scale"].default_value = (.3, .3, .3); l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], im.inputs["Vector"]); im.image = ripples(); im.image.colorspace_settings.name = "Non-Color"
    nm.space = "OBJECT"; nm.inputs["Strength"].default_value = .5; l.new(im.outputs["Color"], nm.inputs["Color"]); l.new(nm.outputs[0], p.inputs["Normal"])
    nz.inputs["Scale"].default_value = .05; nz.inputs["Detail"].default_value = 3; l.new(tc.outputs["Object"], nz.inputs["Vector"]); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .01, .07
    l.new(nz.outputs["Fac"], rr.inputs["Value"]); l.new(rr.outputs[0], p.inputs["Roughness"])
    va.inputs["Color"].default_value = rgb("8f9c6a"); va.inputs["Density"].default_value = 3.5; l.new(va.outputs[0], nd["Material Output"].inputs["Volume"])
    return m


def mist(name, at, w, d, h, density):
    """Low mist lying on the paddies: thickest at the water, thinning to nothing at height h, broken into drifts."""
    m, nd, l = nodes(name); nd.remove(nd["Principled BSDF"]); v = nd.new("ShaderNodeVolumePrincipled"); tc, sx, mr, nz, mu = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeTexNoise", "ShaderNodeMath"))
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[2], mr.inputs["Value"]); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0., h; mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = density, 0.
    mr.interpolation_type = "SMOOTHSTEP"; nz.inputs["Scale"].default_value = .015; nz.inputs["Detail"].default_value = 3; l.new(tc.outputs["Object"], nz.inputs["Vector"])
    mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(nz.outputs["Fac"], mu.inputs[1]); l.new(mu.outputs[0], v.inputs["Density"]); v.inputs["Color"].default_value = rgb("f3e2cc")
    l.new(v.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(w, d, h, 0), m, None, at)


def sky(W, r=7000.):
    """The places' sky, a dome round them. By day (sunset): gold at the horizon to deep blue overhead, a glow round the sun and
    the sun's own disc, bright enough to bloom. By night: violet-free dusk blue, a little city light at the horizon. Returns (dome,
    the night switch: 0 sunset, 1 night). It blocks the board's daylight from the places; only the places' own sun is let through it."""
    m, nd, l = nodes("tsmcsky"); nd.remove(nd["Principled BSDF"]); em = nd.new("ShaderNodeEmission")
    tc, nm, sx, mr, rp, rn, dt, gm, pw, mx, dk, ds, dm, nt, nx = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB",
        "ShaderNodeValToRGB", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeValue", "ShaderNodeMix"))
    nm.operation = "NORMALIZE"; l.new(tc.outputs["Object"], nm.inputs[0]); l.new(nm.outputs[0], sx.inputs[0]); l.new(sx.outputs[2], mr.inputs["Value"]); mr.inputs["From Min"].default_value = -.02; mr.inputs["From Max"].default_value = .7
    for ramp, stops in ((rp, (("ff8a3d", 0.), ("ffad6a", .035), ("f0b48c", .09), ("a6b2c4", .25), ("5f84b8", .55), ("3a5f9e", 1.))), (rn, (("3a3a4a", 0.), ("1a2238", .1), ("070b18", 1.)))):
        e = ramp.color_ramp.elements; e[0].color = rgb(stops[0][0]); e[1].position = 1.; e[1].color = rgb(stops[-1][0])
        for c, at in stops[1:-1]:
            e.new(at).color = rgb(c)
        l.new(mr.outputs[0], ramp.inputs["Fac"])
    dt.operation = "DOT_PRODUCT"; l.new(nm.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = Vector(WSUN[0]).normalized()
    gm.inputs["From Min"].default_value = .93; gm.inputs["From Max"].default_value = 1.; l.new(dt.outputs["Value"], gm.inputs["Value"]); pw.operation = "POWER"; pw.inputs[1].default_value = 4.; l.new(gm.outputs[0], pw.inputs[0])
    mx.data_type, mx.blend_type = "RGBA", "ADD"; l.new(pw.outputs[0], mx.inputs["Factor"]); l.new(rp.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = rgb("ffb46a")
    dk.inputs["From Min"].default_value, dk.inputs["From Max"].default_value, dk.inputs["To Max"].default_value = .99955, .9998, 1.; l.new(dt.outputs["Value"], dk.inputs["Value"])   # the sun's disc
    ds.operation = "MULTIPLY"; ds.inputs[1].default_value = 60.; l.new(dk.outputs[0], ds.inputs[0])
    dm.data_type, dm.blend_type = "RGBA", "ADD"; l.new(ds.outputs[0], dm.inputs["Factor"]); l.new(mx.outputs[2], dm.inputs[6]); dm.inputs[7].default_value = rgb("fff0d8")
    nx.data_type = "RGBA"; l.new(nt.outputs[0], nx.inputs["Factor"]); l.new(dm.outputs[2], nx.inputs[6]); l.new(rn.outputs["Color"], nx.inputs[7])
    l.new(nx.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.1; l.new(em.outputs[0], nd["Material Output"].inputs["Surface"])
    o = add(ball(r, u=64), m, None, W)
    return o, em.inputs["Strength"], nt.outputs[0]


# ---- shapes, each made from its parameters

def smooth(me):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
    return me


def foliage(kind):
    """A cluster of leaves painted on a transparent card, each leaf pointed at both ends with a paler midrib: broad (for the trees)
    or blade (long and narrow, for bamboo). Returns its material: the card's own colours, each plant a little lighter or darker,
    light passing through the leaves, nothing where there is no leaf."""
    from PIL import Image, ImageDraw
    f = f"tsmc_leaves_{kind}.png"
    if not (ROOT / f).exists():
        rs = random.Random(kind); n = 1024; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); broad = kind == "broad"
        greens = [(58, 92, 34), (74, 110, 40), (92, 126, 46), (46, 78, 30), (108, 138, 52)]
        for _ in range(80 if broad else 46):
            cx, cy = (min(n - 140, max(140, rs.gauss(n / 2, n * .19))) for _ in range(2)); a = rs.uniform(0, TAU)
            L = rs.uniform(120, 190) if broad else rs.uniform(260, 380); Wd = L * (.24 if broad else .06); ax, ay = math.cos(a), math.sin(a)
            edge = [(q, Wd * math.sin(math.pi * q) ** (.7 if broad else 1.)) for q in [k / 18 for k in range(19)]]
            pts = [(cx + ax * L * (q - .5) - ay * w, cy + ay * L * (q - .5) + ax * w) for q, w in edge] + [(cx + ax * L * (q - .5) + ay * w, cy + ay * L * (q - .5) - ax * w) for q, w in reversed(edge)]
            g = rs.choice(greens); k = rs.uniform(.8, 1.2); col = tuple(min(255, int(c * k)) for c in g)
            d.polygon(pts, fill=col + (255,)); d.line([(cx - ax * L * .45, cy - ay * L * .45), (cx + ax * L * .45, cy + ay * L * .45)], fill=tuple(min(255, c + 30) for c in col) + (255,), width=3)
        im.save(ROOT / f)
    m, nd, l = nodes(f"leafcard_{kind}"); p = nd["Principled BSDF"]; tx, oi, mr, hs, tl, m1, tr, m2 = (nd.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeObjectInfo", "ShaderNodeMapRange", "ShaderNodeHueSaturation",
        "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    tx.image = bpy.data.images.load(str(ROOT / f)); l.new(oi.outputs["Random"], mr.inputs["Value"]); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .8, 1.15
    l.new(tx.outputs["Color"], hs.inputs["Color"]); l.new(mr.outputs[0], hs.inputs["Value"]); l.new(hs.outputs["Color"], p.inputs["Base Color"]); l.new(hs.outputs["Color"], tl.inputs["Color"])
    p.inputs["Roughness"].default_value = .5; p.inputs["Sheen Weight"].default_value = .15; p.inputs["Sheen Tint"].default_value = rgb("ffe2b0")
    m1.inputs[0].default_value = .35; l.new(p.outputs[0], m1.inputs[1]); l.new(tl.outputs[0], m1.inputs[2])
    l.new(tx.outputs["Alpha"], m2.inputs[0]); l.new(tr.outputs[0], m2.inputs[1]); l.new(m1.outputs[0], m2.inputs[2]); l.new(m2.outputs[0], nd["Material Output"].inputs["Surface"])
    return m


def cards(spots, rs, size):
    """Leaf cards: a square at each spot, turned every way but mostly facing up and out, its picture the whole card."""
    v, f, uv = [], [], []
    for c, out in spots:
        rot = Euler((rs.uniform(-1.1, 1.1), rs.uniform(-1.1, 1.1), rs.uniform(0, TAU))).to_matrix(); s = size * rs.uniform(.7, 1.2); n = len(v)
        v += [c + rot @ Vector((x * s / 2, y * s / 2, 0)) + out * .1 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; uv += [(0, 0), (1, 0), (1, 1), (0, 1)]; f.append((n, n + 1, n + 2, n + 3))
    return mesh(v, f, uv)


def tree(seed, h=7.):
    """A broadleaf tree grown from its seed: a trunk forking into five or six limbs, each limb into twigs, and leaf cards clustered
    round the outer twigs, so the crown is ragged and the sky shows through it. Returns (wood, leaves)."""
    rs = random.Random(seed); s = h / 7; wood, spots = [], []
    fork = Vector((rs.uniform(-.3, .3), rs.uniform(-.3, .3), h * rs.uniform(.36, .46)))
    wood.append((tube([(0, 0, 0), (fork.x * .4, fork.y * .4, fork.z * .5), fork], .2 * s, 12, .7), (0, 0, 0)))
    for i in range(rs.randint(5, 6)):
        a = TAU * i / 6 + rs.uniform(-.4, .4); d = Vector((math.cos(a), math.sin(a), 0)); out, up = rs.uniform(1.6, 2.6) * s, rs.uniform(1.8, 3.) * s
        mid, end = fork + d * out * .4 + Vector((0, 0, up * .55)), fork + d * out + Vector((0, 0, up))
        wood.append((tube([fork, mid, end], .11 * s, 8, .35), (0, 0, 0)))
        for _ in range(4):
            base = mid.lerp(end, rs.uniform(0., 1.)); tip = base + (d * rs.uniform(.6, 1.4) + Vector((rs.uniform(-.8, .8), rs.uniform(-.8, .8), rs.uniform(.2, 1.)))) * s
            wood.append((tube([base, tip], .04 * s, 6, .4), (0, 0, 0)))
            for _ in range(9):
                spots.append((base.lerp(tip, rs.uniform(.3, 1.15)) + Vector((rs.gauss(0, .5), rs.gauss(0, .5), rs.gauss(.2, .4))) * s, (d + Vector((0, 0, .6))).normalized()))
    return join(*wood), cards(spots, rs, 1.5 * s)


def palm(seed):
    """A betel palm: a tall slim trunk, ringed and a little bowed, and a crown of drooping fronds, each a midrib with leaflets either
    side. Returns (trunk, crown)."""
    rs = random.Random(seed); h = rs.uniform(8, 11); bow = rs.uniform(-.6, .6); top = Vector((bow, 0, h))
    trunk = tube([(0, 0, 0), (bow * .3, 0, h * .4), (bow * .75, 0, h * .8), top], .13, 12, .75)
    v, f = [], []
    for i in range(11):
        a = TAU * i / 11 + rs.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0)); L = rs.uniform(2.2, 2.9); droop = rs.uniform(1.4, 2.)
        for k in range(16):   # leaflets: narrow blades hanging from the midrib
            q = k / 15; p = top + d * L * q + Vector((0, 0, .9 * q - droop * q * q)); w = .55 * math.sin(math.pi * min(1, q * 1.2)) + .08
            for sg in (-1, 1):
                b = len(v); tip = p + side * sg * w + Vector((0, 0, -.45 * w)) + d * .18; v += [p, p + d * .07, tip + d * .04, tip]; f.append((b, b + 1, b + 2, b + 3))
    return trunk, smooth(mesh(v, f))


def tuft(seed):
    """A clump of young rice: nine blades leaning out from one root, each narrowing to a point."""
    rs = random.Random(seed); v, f = [], []
    for i in range(9):
        a = TAU * i / 9 + rs.uniform(-.3, .3); lean = rs.uniform(.25, .6); h = rs.uniform(.3, .46); d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0)); base = len(v)
        for k in range(5):
            q = k / 4; c = d * lean * h * q * q + Vector((0, 0, h * q)); w = .01 * (1 - .9 * q); v += [c - side * w, c + side * w]
        f += [(base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2) for k in range(4)]
    return mesh(v, f)


def egret(flying=False):
    """A great egret, about 90 cm tall: a slim body tapering to its tail, an S-shaped neck as long as the body, a small head with a
    long dagger bill, black legs with backward-bending ankles and long toes. Flying: wings 1.6 m across, their trailing edge
    scalloped into feathers, the neck folded back, the legs trailing. Returns (white parts, bill, legs)."""
    def shaped(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.)
        for v in bm.verts:
            x, y, z = v.co; k = max(0., -x)
            v.co = Vector((x * .21, y * .075 * (1 - .55 * k), z * .085 * (1 - .45 * k) - .03 * k + .012 * max(0., x)))
    body = smooth(made(shaped)); head = smooth(ball(.032, (1.5, .9, 1.), 20)); bill = tube([(0, 0, 0), (.06, 0, -.002), (.12, 0, -.006)], .009, 10, .12)
    if flying:
        neck = tube([(.17, 0, .02), (.22, 0, .08), (.27, 0, .05), (.3, 0, .06)], .026, 12, .75)
        v, f = [], []
        for i in range(13):
            q = i / 12; y = .05 + .78 * q; lead = Vector((.06 - .12 * q * q, y, .03 + .07 * math.sin(math.pi * q))); trail = Vector((-.17 + .1 * q - .035 * abs(math.sin(q * math.pi * 7)), y, .025 + .05 * math.sin(math.pi * q)))
            v += [lead, trail]
        f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)]
        wing = made(lambda bm: (bm.from_mesh(mesh(v, f)), bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.012)))
        wings = join((wing, (0, 0, 0)), (wing.copy(), Matrix.Scale(-1, 4, (0, 1, 0))))
        legs = join(*[(tube([(-.1, sg * .03, -.02), (-.4, sg * .03, -.03), (-.62, sg * .03, -.02)], .008, 6, .7), (0, 0, 0)) for sg in (-1, 1)])
        return join((body, (0, 0, 0)), (neck, (0, 0, 0)), (head, (.33, 0, .065)), (wings, (0, 0, 0))), join((bill, (.36, 0, .062))), legs
    body.transform(Matrix.Rotation(-.42, 4, "Y"))   # standing, the body tilts up toward the neck
    neck = tube([(.15, 0, .03), (.22, 0, .16), (.15, 0, .32), (.21, 0, .45)], .027, 12, .7)
    legs = []
    for sg in (-1, 1):   # thigh hidden in the feathers; the ankle bends backward; three toes forward, one back
        y = sg * .035; knee, foot = (-.03, y, -.33), (.01, y, -.62)
        legs += [(tube([(0, y, -.05), knee, foot], .013, 8, .75), (0, 0, 0))] + [(tube([foot, (foot[0] + .1 * math.cos(a), y + .1 * math.sin(a), -.625)], .005, 5, .5), (0, 0, 0)) for a in (-.5, 0., .5, math.pi)]
    return join((body, (0, 0, .62)), (neck, (0, 0, .62)), (head, (.24, 0, 1.085))), join((bill, (.27, 0, 1.082))), join(*legs)


def car(kind=0):
    """A car on z = 0, nose to +x: its lower body a side profile pushed out to its width and bevelled; a glass cabin narrower than
    the body under a thin roof; four wheels, tyre and rim; head and tail lights. kind 0 a saloon, 1 a hatchback, 2 a small van.
    Returns (body, glass, tyres, rims, headlights, taillights)."""
    w = 1.8
    low = [((-2.3, .3), (2.3, .3), (2.38, .58), (2.25, .82), (.9, .92), (-1.8, .94), (-2.32, .86), (-2.4, .58)),
           ((-1.95, .3), (2.05, .3), (2.12, .58), (2.0, .84), (.8, .94), (-1.9, .98), (-2.02, .6)),
           ((-2.2, .3), (2.25, .3), (2.32, .6), (2.25, .95), (1.6, 1.05), (-2.2, 1.05), (-2.3, .6))][kind]
    cab = [((.95, .9), (.35, 1.36), (-.8, 1.38), (-1.75, .92)), ((.85, .92), (.3, 1.38), (-1.7, 1.38), (-1.92, .96)), ((1.65, 1.0), (1.2, 1.85), (-2.15, 1.85), (-2.18, 1.02))][kind]

    def extruded(prof, width, bevel):
        def f(bm):
            vs = [bm.verts.new((x, -width / 2, z)) for x, z in prof]; face = bm.faces.new(vs)
            ext = bmesh.ops.extrude_face_region(bm, geom=[face]); bmesh.ops.translate(bm, vec=(0, width, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
            if bevel:
                bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, profile=.5, affect="EDGES", clamp_overlap=True)
        return made(f)
    body, glass_ = extruded(low, w, .07), extruded(cab, w - .22, .03)
    top = max(z for _, z in cab); roof = box(abs(cab[1][0] - cab[2][0]) + .1, w - .16, .05, .02); body = join((body, (0, 0, 0)), (roof, ((cab[1][0] + cab[2][0]) / 2, 0, top - .02)))
    tyre, rim = rod(.33, .22, .05, 24), rod(.21, .235, .02, 18); xs = (low[1][0] - .75, low[0][0] + .75)
    turn = lambda x, y: Matrix.Translation((x, y, .33)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -.11))
    tyres = join(*[(tyre, turn(x, sg * (w / 2 - .12))) for x in xs for sg in (-1, 1)]); rims = join(*[(rim, turn(x, sg * (w / 2 - .11))) for x in xs for sg in (-1, 1)])
    nose, tail = max(x for x, _ in low), min(x for x, _ in low)
    head = join(*[(box(.08, .42, .14, .02), (nose - .06, sg * .58, .68)) for sg in (-1, 1)]); back = join(*[(box(.08, .36, .14, .02), (tail + .04, sg * .6, .74)) for sg in (-1, 1)])
    return body, glass_, tyres, rims, head, back


CARCOLS = ("e9e9e6", "1b1d21", "9a9ea3", "7d1a1c", "2c4a6e", "c9c3b5")


def carkit():
    """The three kinds of car, one material per part and one body paint per colour, shared by every car in every place. Returns (cars
    driving, their lamps lit; cars parked, their lamps dark)."""
    parts = ({k: car(k) for k in range(3)}, {c: solid(f"paint{c}", c, .22, coat=1.) for c in CARCOLS}, glass("carglass", "3a4650", .03), solid("tyre", "1a1a1a", .7), solid("rim", "b8bcc0", .25, metal=1.))
    return parts + (solid("headlamp", "fff4e0", .15, glow=30.), solid("taillamp", "ff2614", .2, glow=18.)), parts + (solid("headlampoff", "d8dcd8", .1, coat=1.), solid("taillampoff", "6a1410", .2, coat=1.))


def fleet(name, kit, n, rs, kinds=(0, 1, 2)):
    """n cars, each of a colour and kind drawn from rs, as one crowd per colour and kind. Returns [(put, which of the n it draws)]."""
    shapes, paint, gl, ty, rm, hl, tl = kit; pick = [(rs.choice(CARCOLS), rs.choice(kinds)) for _ in range(n)]; out = []
    for c, k in sorted(set(pick)):
        mine = [i for i, p_ in enumerate(pick) if p_ == (c, k)]; b, g, t_, r, h, tb = shapes[k]
        out.append((crowd(f"{name}{c}{k}", [(b, paint[c]), (g, gl), (t_, ty), (r, rm), (h, hl), (tb, tl)], len(mine)), np.array(mine)))
    return out


def park_cars(name, kit, spots, turn, rs, kinds=(0, 1, 2)):
    """Cars standing still at the spots, every one turned by turn."""
    for put, mine in fleet(name, kit, len(spots), rs, kinds):
        put([spots[i] for i in mine], [(0, 0, turn)] * len(mine), np.ones(len(mine)))


def swallow(w, d, h, lift=.7):
    """A Taiwanese gabled roof along x, w across the eaves and d long, its ridge sweeping up into swallowtails at both ends."""
    k = 8; v = []
    for i in range(k + 1):
        x = -d / 2 + d * i / k; e = abs(2 * i / k - 1) ** 3
        v += [(x, -w / 2, 0), (x * (1 + .06 * e), 0, h + lift * e), (x, w / 2, 0)]
    f = [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1) for i in range(k)] + [(3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2) for i in range(k)] + [(0, 1, 2), (3 * k + 2, 3 * k + 1, 3 * k)]
    return made(lambda bm: (bm.from_mesh(mesh(v, f)), bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.18)))


def farmhouse(at, rnd):
    """A sanheyuan: a red-brick hall and two wings round a swept courtyard open to -y, swallowtail tile roofs on carved eaves, lamplit
    windows with wooden shutters, and the yard's things: glazed water jars, rice straw stacked in cones, a bicycle against the wall,
    a bench, a wooden cart."""
    e = empty(None, at); brick = masonry("farmbrick", "9a4630", "843b29", "c9b9a2", .24, .07); roof = tiles("farmtiles"); wood = solid("farmwood", "3e2a1e", .6, bump=(30, .2))
    win = lit("farmwin", "ffb46a", 2.6); plaster = solid("plaster", "e3dccd", .8, bump=(8, .1)); stone = solid("stone", "8e8a80", .8, bump=(4, .4))
    add(box(32, 34, .38, .1), ground("yard", "b9a586", "a89474", .5, .9), e, (0, -2, 0))
    for x, y, w, d, h, turn in ((0, 9, 20, 7, 3.8, 0), (-9.5, -4, 15, 6.5, 3.3, 1), (9.5, -4, 15, 6.5, 3.3, -1)):   # w along the building, d across it
        g = empty(e, (x, y, .38), (0, 0, math.pi / 2 * turn))   # turned so its front (local -y) faces the courtyard
        add(box(w, d, h, .06), brick, g); add(box(w + .3, d + .3, .45, .04), stone, g); add(box(w + .1, d + .1, .35, .04), plaster, g, (0, 0, h - .35))
        add(swallow(d + 2.2, w + 1.2, 2.1), roof, g, (0, 0, h)); add(join(*[(box(.14, .5, .14, .02), (-w / 2 - .4 + i * .9, -d / 2 - .25, h - .2)) for i in range(int(w / .9) + 2)]), wood, g)   # rafter ends under the eaves
        add(box(w + 1, 1.4, .12, .03), wood, g, (0, -d / 2 - .7, h - .1))   # the eave's board
        for k in range(int(w / 3.2)):
            px = -w / 2 + 1.8 + k * 3.2
            if turn == 0 and k == int(w / 3.2) // 2:
                add(box(1.8, .3, 2.5, .03), wood, g, (px, -d / 2, 0)); add(box(2.3, .4, .25, .03), wood, g, (px, -d / 2, 2.55)); continue
            o = add(box(1.1, .2, 1.1, .02), win, g, (px, -d / 2, 1.2)); o.color = (1., 1., 1., 1.) if rnd.random() < .6 else (.12, 1., 1., 1.)
            add(join((box(.5, .06, 1.2, .015), (-.85, 0, 0)), (box(.5, .06, 1.2, .015), (.85, 0, 0)), (box(1.3, .12, .1, .02), (0, 0, 1.2))), wood, g, (px, -d / 2 - .12, 1.15))   # shutters and lintel
    glaze = solid("glaze", "5a3a24", .18, coat=.6)
    for k, (x, y) in enumerate(((-6.5, 3.5), (-5.6, 4.2), (6.2, 3.8), (7.1, 3.1), (-2.8, 4.6))):   # glazed water jars
        r = .38 + .06 * (k % 2); add(lathe([(0, 0), (r * .6, 0), (r, r * .9), (r * .95, r * 1.6), (r * .55, r * 1.95), (r * .58, r * 2.05), (0, r * 2.05)], 32), glaze, e, (x, y, .38), smooth=True)
    straw = solid("straw", "c9a45c", .9, bump=(40, .6))
    for x, y, s in ((-14, -14, 1.), (-11.5, -15.5, .85), (13, -15, 1.1)):   # rice straw stacked in cones round a pole
        add(lathe([(0, 0), (1.3 * s, 0), (1.25 * s, 1.2 * s), (.8 * s, 2.3 * s), (.1, 2.9 * s), (0, 2.95 * s)], 28), straw, e, (x, y, .38), smooth=True)
    steel = solid("bike", "24463a", .3, coat=.5); tyre = solid("biketyre", "1c1c1c", .7)
    wheel = join(*[(tube([(.34 * math.cos(TAU * i / 24), 0, .34 * math.sin(TAU * i / 24)) for i in range(25)], .018, 6), (0, 0, 0))])
    frame = join((tube([(0, 0, 0), (.55, 0, 0), (.42, 0, .42), (0, 0, 0)], .016, 6), (0, 0, 0)), (tube([(.55, 0, 0), (.98, 0, 0)], .013, 6), (0, 0, 0)), (tube([(.42, 0, .42), (.42, 0, .58)], .013, 6), (0, 0, 0)),
                 (tube([(0, 0, 0), (-.06, 0, .55), (-.2, 0, .62)], .016, 6), (0, 0, 0)), (tube([(-.32, .25, .62), (-.2, 0, .62), (-.32, -.25, .62)], .012, 6), (0, 0, 0)), (box(.24, .1, .05, .02), (.42, 0, .6)))
    bike = empty(e, (4.5, 5.4, .38), (0, 0, .05)); add(join((wheel, (0, 0, .34)), (wheel, (1.0, 0, .34))), tyre, bike, (0, 0, 0), (math.pi / 2, 0, 0)); add(frame, steel, bike, (.02, 0, .34))
    add(join((box(2.2, .4, .06, .02), (0, 0, .45)), *[(box(.08, .35, .45, .01), (x, 0, 0)) for x in (-.95, .95)]), wood, e, (-3., 4.9, .38))   # a bench
    cart = empty(e, (-12, -9, .38), (0, 0, .4)); add(join((box(2.4, 1.3, .12, .03), (0, 0, .55)), (box(2.4, .08, .4, .02), (0, .62, .67)), (box(2.4, .08, .4, .02), (0, -.62, .67)), (tube([(1.2, 0, .6), (2.8, 0, .4)], .04, 6), (0, .3, 0)), (tube([(1.2, 0, .6), (2.8, 0, .4)], .04, 6), (0, -.3, 0))), wood, cart)
    add(join(*[(tube([(.5 * math.cos(TAU * i / 24), 0, .5 * math.sin(TAU * i / 24)) for i in range(25)], .04, 6), (0, sg * .72, .5)) for sg in (-1, 1)]), wood, cart, (0, 0, 0))
    return e


TONES = (("e6e8e6", "aeb6bb", "2f4f6e"), ("dfe3e6", "8f9ba3", "26445c"), ("eceae4", "b9b4a8", "3a5868"), ("d6dcdf", "6f7d86", "1f3a50"))   # cladding, band, glass ribbon


def shrine(at):
    """A land-god shrine by the road, as Taiwan's paddies have one every few fields: a red-painted room on a stone plinth under its
    own swallowtail roof, its doorway lit by the oil lamp inside, two red lanterns at the eaves, an incense urn before the step."""
    e = empty(None, at); red, stone, gold = solid("shrinered", "9c2418", .45, coat=.4), solid("shrinestone", "9a958a", .8, bump=(5, .4)), solid("shrinegold", "c79a3a", .3, metal=1.)
    add(box(3.6, 3.2, .6, .06), stone, e); add(box(2.6, 2.2, 2.2, .05), red, e, (0, .2, .6)); add(swallow(3.4, 3.6, 1.1, .5), tiles("shrinetiles"), e, (0, .2, 2.8))
    add(box(1., .1, 1.4, .02), solid("shrinedoor", "ffb45a", .5, glow=6.), e, (0, -.92, .7)); add(box(1.5, .14, .2, .03), gold, e, (0, -.98, 2.25))
    lantern = solid("lantern", "e8341e", .5, glow=4., soft=.3)
    for sx in (-1, 1):
        add(ball(.22, (1, 1, 1.25), 24), lantern, e, (sx * 1.25, -1.1, 2.4), smooth=True); add(rod(.012, .3, .004, 6), gold, e, (sx * 1.25, -1.1, 2.62))
    add(lathe([(0, 0), (.2, 0), (.28, .25), (.3, .42), (0, .42)], 24), gold, e, (0, -1.9, .6), smooth=True); add(rod(.05, .1, .01, 12), solid("ember", "ff7a2a", .5, glow=20.), e, (0, -1.9, 1.02))
    return e


def fab(name, w, d, h, rnd, tone=TONES[0]):
    """A chip fab standing on z = 0, its long side facing -y: the windowless cleanroom block in ribbed cladding, a band of dark glass
    round it and a darker cornice; a glass office across its front, its floors and ceiling lights seen through the glass; blue glass
    stair towers at the corners; loading docks down one side; exhaust stacks with red warning lights, scrubbers and air handlers on
    the roof; behind, a utility building with cooling towers and solar panels on its roof, a farm of chemical tanks, and a pipe
    bridge. Returns (root, the office lights, the stack tops); the lights' red channel switches them on."""
    e = empty(); shell, band, plinth = clad(f"{name}clad", tone[0]), clad(f"{name}band", tone[1], .3), solid("plinth", "8d9092", .8, bump=(3, .1))
    add(box(w + 70, d + 120, .5, .2), solid("pad", "a3a39e", .85, bump=(2, .08)), e, (0, 10, 0))
    add(box(w, d, h, .35), shell, e, (0, 0, .5)); add(box(w + .7, d + .7, 3.4, .3), band, e, (0, 0, .5 + h - 3.2))   # its top a little above the block's, never level with it
    add(box(w + .5, d + .5, 1.3, .15), plinth, e, (0, 0, .5)); add(box(w + .3, d + .3, 1.8, .05), glass(f"{name}ribbon", tone[2], .05), e, (0, 0, .5 + h * .58))   # the dark glass band
    ow, od, oh = w * .44, 18., h + 7.; g = empty(e, (-w * .2, -d / 2 - 9., .5)); n = int(oh / 4)
    add(join(*[(box(ow - .8, od - .8, .35, .05), (0, 0, 4 * k)) for k in range(n + 1)]), solid("slab", "b8b6b0", .7), g)
    add(box(ow - 3, od - 5, oh - .5, .1), solid("core", "34383c", .7), g, (0, 2, 0))
    lights = add(join(*[(box(1.2, .25, .06, .01), (-ow / 2 + 2 + i * 2.4, -od / 2 + 1.5 + j * 2.6, 4 * k + 3.6)) for k in range(n) for i in range(int((ow - 4) / 2.4)) for j in range(3)]), lit(f"{name}lamps", "fff1d6", 9.), g)
    pane = glass(f"{name}glass", "bcd3d2", .02)
    for x, y, a, b_ in ((0, -od / 2, ow, .06), (0, od / 2, ow, .06), (-ow / 2, 0, .06, od), (ow / 2, 0, .06, od)):
        add(box(a, b_, oh, 0), pane, g, (x, y, 0))
    add(join(*[(box(.12, .25, oh, .02), (-ow / 2 + i * 1.8, -od / 2 - .1, 0)) for i in range(int(ow / 1.8) + 1)] + [(box(ow, .3, .5, .02), (0, -od / 2 - .1, 4 * k + 3.8)) for k in range(n)]),
        solid("mullion", "5c6368", .35, metal=1.), g)
    add(box(ow + .6, od + .6, .9, .08), band, g, (0, 0, oh)); add(box(ow * .6, 6, .4, .05), band, g, (0, -od / 2 - 3, 4.2))   # a canopy over the entrance
    blue, stair = glass(f"{name}blue", "7fa6c8", .04), lit(f"{name}stair", "dfeaff", 1.2)
    for sx in (-1, 1):   # glass stair towers at the front corners, lit inside
        tw = empty(e, (sx * (w / 2 - 6), -d / 2 - 3.5, .5)); add(box(7, 7, h + 4, 0), blue, tw); add(box(5.6, 5.6, h + 3.6, .1), stair, tw).color = (.35, 1, 1, 1)
        add(join(*[(box(5.8, 5.8, .35, .04), (0, 0, 3.6 * k)) for k in range(1, int(h / 3.6) + 1)]), solid("landing", "3a3f44", .6), tw)   # the stair landings, dark bands up the lit tower
        add(box(7.4, 7.4, .6, .1), band, tw, (0, 0, h + 4))
    door, dock = solid("rolldoor", "c2c6c8", .45, metal=1., bump=(1, .2)), solid("docklamp", "ffe3b0", .3, glow=12.)
    for k in range(int(d / 14)):   # loading docks down the east side, each with its lamp
        y = -d / 2 + 8 + k * 14; add(box(.3, 5, 5, .03), door, e, (w / 2 + .1, y, .5)); add(box(.4, 1, .2, .03), dock, e, (w / 2 + .3, y, 6.2)); add(box(4, 6, .3, .05), plinth, e, (w / 2 + 2, y, .5))
    duct, steel, beacon = solid("duct", "c5cacd", .3, metal=1.), solid("stack", "d9dad7", .45), solid("beacon", "ff2a1e", .3, glow=40.); roof, tops = .7 + h, []
    for k in range(int(w / 22)):   # exhaust stacks in a row along the back, scrubbers at their feet, a red light on top
        x = -w / 2 + 14 + k * 22; add(box(6, 4, 3.2, .3), duct, e, (x, d * .3, roof)); add(rod(1.1, 13, .15, 24), steel, e, (x, d * .3, roof + 3.2))
        add(rod(1.22, .7, .1, 24), solid("stackring", "7a7f83", .4), e, (x, d * .3, roof + 15.5)); add(ball(.18, u=12), beacon, e, (x + 1.15, d * .3, roof + 16.4)); tops.append(Vector((x, d * .3, roof + 16.2)))
    fan = rod(1.1, .4, .05, 24)
    for k in range(int(w / 16)):   # air handlers with their fans
        add(join((box(9, 5, 2.4, .25), (0, 0, 0)), (fan, (-2.2, 0, 2.4)), (fan, (2.2, 0, 2.4))), solid("ahu", "9aa2a7", .45), e, (-w / 2 + 9 + k * 16, -d * .1, roof))
    add(join(*[(rod(.45, w * .9, .05, 16), Matrix.Translation((-w * .45, -d * .32 + j * 1.2, roof + 1.6)) @ Matrix.Rotation(math.pi / 2, 4, "Y")) for j in range(3)]), duct, e)
    cub = empty(e, (w * .3, d / 2 + 34, .5)); cw = w * .36; add(box(cw, 34, 14, .3), clad(f"{name}cub", "d5d8d6"), cub)   # the utility building and its cooling towers
    for k in range(int(cw / 11)):
        add(join((box(9, 9, 4, .3), (0, 0, 0)), (rod(3.6, 2.2, .3, 32), (0, 0, 4))), solid("tower", "b8bdbf", .5), cub, (-cw / 2 + 6 + k * 11, 6, 14))
    add(join(*[(box(3.6, 1.6, .06, .01), Matrix.Translation((-cw / 2 + 3 + i * 4, -12 + j * 2.4, 15.2)) @ Matrix.Rotation(.35, 4, "X")) for i in range(int(cw / 4) - 1) for j in range(3)]), glass("solar", "1d2c4a", .08), cub)   # solar panels
    tank, rail = solid("tank", "eceeec", .3, coat=.3), solid("tankrail", "e0b23a", .5, metal=1.)
    for k in range(8):   # chemical tanks: domed cylinders in two rows, a yellow handrail round each top
        x, y = -w / 2 + 12 + (k % 4) * 9, d / 2 + 22 + (k // 4) * 9; r = 3.2
        add(lathe([(0, 0), (r, 0), (r, 11), (r * .8, 12.2), (r * .4, 12.8), (0, 12.9)], 40), tank, e, (x, y, .5), smooth=True)
        add(tube([(r * .82 * math.cos(TAU * i / 32), r * .82 * math.sin(TAU * i / 32), 0) for i in range(33)], .04, 6), rail, e, (x, y, 13.5))
    add(join((box(8, 46, 4, .2), (0, 0, 0)), *[(rod(.55, 46, .05, 16), Matrix.Translation((sx, 23, 4.8)) @ Matrix.Rotation(math.pi / 2, 4, "X")) for sx in (-2.4, 0, 2.4)]), duct, e, (w * .3, d / 2 + 8, 10))
    return e, lights, tops


def steam():
    """A puff of steam: a soft ball of noisy vapour whose density follows the object's red channel, faintly lit from below by the
    site's own lamps."""
    m, nd, l = nodes("steam"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled")
    tc, ln, mr, nz, mu, oi, sc, m2 = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeObjectInfo", "ShaderNodeSeparateColor", "ShaderNodeMath"))
    ln.operation = "LENGTH"; l.new(tc.outputs["Object"], ln.inputs[0]); l.new(ln.outputs["Value"], mr.inputs["Value"]); mr.inputs["From Min"].default_value = 1.; mr.inputs["From Max"].default_value = .2
    nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 5; l.new(tc.outputs["Object"], nz.inputs["Vector"]); mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(nz.outputs["Fac"], mu.inputs[1])
    l.new(oi.outputs["Color"], sc.inputs[0]); m2.operation = "MULTIPLY"; l.new(mu.outputs[0], m2.inputs[0]); l.new(sc.outputs[0], m2.inputs[1]); l.new(m2.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = rgb("f4efe8"); vol.inputs["Emission Color"].default_value = rgb("f2dcc0"); m3 = nd.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = .2
    l.new(m2.outputs[0], m3.inputs[0]); l.new(m3.outputs[0], vol.inputs["Emission Strength"])
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"])
    return m


def worlds(clip, P, rnd, C):
    W = LAND
    dome, skyglow, night = sky(W); haze(W, 9000, .00003, "c9d2e0"); sun = []
    hz = bpy.data.materials[f"haze{W.x:.0f}"].node_tree.nodes["Principled Volume"]; hz.inputs["Anisotropy"].default_value = .25   # the haze glows toward the sun, the hills behind it stay green-blue

    # Hsinchu: flooded paddies to the hills, bunds between them, a raised farm road, a brick farmhouse among palms and trees
    wat = add(box(5200, 4400, .22, 0), water("paddywater"), None, W + Vector((0, -300, -.2))); wat.cycles.is_caustics_caster = True   # the water, 20 cm deep
    mud = add(box(5200, 4400, .1, 0), ground("mud", "5a4a34", "6a573c", 1.5, .9), None, W + Vector((0, -300, -.3))); mud.cycles.is_caustics_receiver = True
    mist("mist", W + Vector((0, 160, .02)), 900, 900, 7., .005)
    add(join(*[(box(.7, 4000, .3, .14), (x, -496, 0)) for x in range(-2600, 2601, 22)] + [(box(5200, .7, .3, .14), (0, y, 0)) for y in range(-2492, 1500, 16)]), ground("bund", "3f4c28", "56603a", .9, .9), None, W)
    edge = [(x + rnd.normal(0, .12), y + rnd.normal(0, .18)) for y in range(-2492, 1500, 16) if -80 < y < 130 for x in np.arange(-80, 80, .45)]
    edge += [(x + rnd.normal(0, .18), y + rnd.normal(0, .12)) for x in range(-2600, 2601, 22) if -80 < x < 80 for y in np.arange(-80, 130, .45)]
    crowd("bundgrass", [(tuft(4), leaves("bundgrass", "4f6a2c", "7a8a3c", .7))], len(edge))([W + Vector((x, y, .2)) for x, y in edge], [(0, 0, rnd.uniform(0, TAU)) for _ in edge], rnd.uniform(1.1, 1.8, len(edge)))
    hv, n_ = [], (110, 36)
    for j in range(n_[1]):
        for i in range(n_[0]):
            x, y = -3600 + 7200 * i / (n_[0] - 1), 1500 + 2900 * j / (n_[1] - 1); k = seg(y, 1500, 2300)
            hv.append((x, y, -3 + k * (70 + 300 * (.5 + .5 * noise.noise(Vector((x / 600, y / 600, .3))))) + 55 * k * noise.noise(Vector((x / 150, y / 150, 2.)))
                       + 260 * seg(y, 2800, 4400) * (.6 + .4 * noise.noise(Vector((x / 900, 4., 0))))
                       + 90 * k * (1 - abs(noise.noise(Vector((x / 260, y / 260, 7.))))) ** 3))   # ridges and gullies
    hf = [(j * n_[0] + i, j * n_[0] + i + 1, (j + 1) * n_[0] + i + 1, (j + 1) * n_[0] + i) for j in range(n_[1] - 1) for i in range(n_[0] - 1)]
    hm = leaves("hills", "1a2c14", "2c4220", .95, 0., 0.); hm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.   # forest: no sheen of the sky off it at a grazing angle
    add(mesh(hv, hf), hm, None, W, smooth=True, sharp=80).modifiers.new("soft", "SUBSURF").render_levels = 1
    add(box(5200, 5, .4, .3), ground("farmroad", "9c8a68", "8a7a5c", 2., .95), None, W + Vector((0, -24, 0)))
    farmhouse(W + Vector(HOUSE + (0,)), rnd)
    shrine(W + Vector(SHRINE + (0,)))

    # young rice in rows across the near paddies, clear of the bunds, the road and the yard
    gx, gy = np.meshgrid(np.arange(-80, 80, .34), np.arange(-70, 120, .3)); gx, gy = gx.ravel() + rnd.normal(0, .03, gx.size), gy.ravel() + rnd.normal(0, .03, gy.size)
    keep = ((gx + 2600) % 22 > .55) & ((gx + 2600) % 22 < 21.45) & ((gy + 2492) % 16 > .55) & ((gy + 2492) % 16 < 15.45) & ~((gy > -27) & (gy < -21))
    keep &= ~((gx > HOUSE[0] - 17) & (gx < HOUSE[0] + 17) & (gy > HOUSE[1] - 20) & (gy < HOUSE[1] + 16))
    gx, gy = gx[keep], gy[keep]; m_ = len(gx)
    crowd("rice", [(tuft(1), leaves("rice", "6e9a3c", "8bab45", .55))], m_)(np.c_[gx + W.x, gy + W.y, np.full(m_, W.z - .19)], np.c_[np.zeros(m_), np.zeros(m_), rnd.uniform(0, TAU, m_)], rnd.uniform(.75, 1.25, m_))

    broad, bark = foliage("broad"), solid("bark", "4a3a2c", .85, bump=(5, .3))
    spots = [(HOUSE[0] + rnd.uniform(-22, 22), HOUSE[1] + rnd.uniform(18, 30)) for _ in range(9)] + [(x + rnd.normal(0, 3), rnd.uniform(-34, -31)) for x in range(-600, 600, 13) if rnd.random() < .5 and not -70 < x < 50]
    spots += [(x + rnd.normal(0, 6), y + rnd.normal(0, 4)) for x, y in ((-300, 150), (-180, 340), (260, 120), (420, 300), (-520, 420), (150, 460)) for _ in range(int(rnd.integers(4, 9)))]
    kinds = [tree(k + 3, 7.) for k in range(4)]   # four trees, so the groves do not repeat
    for k, (tr, cr) in enumerate(kinds):
        s_ = spots[k::4]; crowd(f"trees{k}", [(tr, bark), (cr, broad)], len(s_))([W + Vector((x, y, .3)) for x, y in s_], [(0, 0, rnd.uniform(0, TAU)) for _ in s_], rnd.uniform(.8, 1.4, len(s_)))
    frond, ring = leaves("frond", "4c7a2a", "6f9334", .6), solid("palmtrunk", "8c8170", .8, bump=(12, .4))
    pals = [(HOUSE[0] + 18 + rnd.uniform(-3, 6), HOUSE[1] - 14 + 3.2 * i + rnd.normal(0, .4)) for i in range(9)] + [(HOUSE[0] - 20 + rnd.normal(0, 1), HOUSE[1] - 12 + 3 * i) for i in range(6)]
    pals += [(x + rnd.normal(0, 1.5), -19 + rnd.normal(0, .5)) for x in range(20, 140, 6) if rnd.random() < .6]
    for k in range(2):
        tr, cr = palm(k + 9); s_ = pals[k::2]
        crowd(f"palms{k}", [(tr, ring), (cr, frond)], len(s_))([W + Vector((x, y, .3)) for x, y in s_], [(0, 0, rnd.uniform(0, TAU)) for _ in s_], rnd.uniform(.85, 1.15, len(s_)))
    culms, tops_, rb = [], [], random.Random(5)
    for i in range(26):   # a bamboo clump behind the house, its narrow leaves on cards at the tops
        a, r = rnd.uniform(0, TAU), rnd.uniform(0, 2.4); h = rnd.uniform(8, 12); lean = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(.5, 2.5)
        base = Vector((r * math.cos(a), r * math.sin(a), 0)); culms.append((tube([base, base + lean * .3 + Vector((0, 0, h * .5)), base + lean + Vector((0, 0, h))], .05, 8, .6), (0, 0, 0)))
        tops_ += [(base + lean * rb.uniform(.6, 1.2) + Vector((rb.gauss(0, .8), rb.gauss(0, .8), h * rb.uniform(.6, 1.05))), lean.normalized()) for _ in range(14)]
    at = W + Vector((HOUSE[0] - 4, HOUSE[1] + 24, .3)); add(join(*culms), solid("culm", "7d8a4a", .4, bump=(20, .2)), None, at); add(cards(tops_, rb, 2.2), foliage("blade"), None, at)
    white, horn, shank = solid("egret", "f2f0e8", .6), solid("bill", "e2b23a", .35), solid("legs", "1e1d1b", .5)
    fe = white.node_tree.nodes["Principled BSDF"]; fe.inputs["Subsurface Weight"].default_value = .25; fe.inputs["Subsurface Scale"].default_value = .02; fe.inputs["Sheen Weight"].default_value = .5   # feathers: light scatters in them
    stand = [(-18.5, -45.5), (-12.5, -38.5), (-6.5, -37), (-12, -40), (-4, -31), (-20, -15), (3, -10), (-9, 0), (8, 6), (-25, 10), (14, 20), (-2, 28), (20, 36), (-14, 44)]
    crowd("egrets", list(zip(egret(), (white, horn, shank))), len(stand))([W + Vector((x, y, -.2)) for x, y in stand], [(0, 0, rnd.uniform(0, TAU)) for _ in stand], rnd.uniform(.9, 1.1, len(stand)))
    flock = crowd("flock", list(zip(egret(True), (white, horn, shank))), 5)
    motes = crowd("motes", [(ball(.012, u=8), solid("mote", "ffe6bc", .5, glow=.6))], 400); drift = rnd.uniform(0, 1, (400, 4))   # pollen and seed down, drifting
    poles, wires = [], []
    for x in range(-440, 441, 44):   # wooden power poles along the road, their wires sagging between them
        poles += [(rod(.13, 9, .03, 10), (x, -27.5, .3)), (box(2.4, .14, .14, .02), (x, -27.5, 8.7))] + [(rod(.06, .2, .01, 8), (x + dy, -27.5, 8.84)) for dy in (-1, 0, 1)]
        if x < 440:
            wires += [(tube([(x, -27.5 + dy, 9.04), (x + 22, -27.5 + dy, 8.3), (x + 44, -27.5 + dy, 9.04)], .012, 4), (0, 0, 0)) for dy in (-1, 0, 1)]
    add(join(*poles), solid("pole", "5b4a3a", .8, bump=(10, .3)), None, W); add(join(*wires), solid("wire", "1d1d1d", .5), None, W)
    (kit, still), rc = carkit(), random.Random(11)

    # the first fab, 1987: standing in the paddies, its lights off until it opens; a car park in front of it
    first, first_lit, _ = fab("first", 170, 100, 24, rnd); first.location = W + Vector(FIRST + (0,))
    lot = [W + Vector((FIRST[0] - 75 + 3 * i, FIRST[1] - 80 - 6.5 * j, .5)) for i in range(36) for j in range(2) if rnd.random() < .7 and not 18 < i < 22]
    park_cars("lot", still, lot, math.pi / 2, rc, (0, 1))
    lp = [(FIRST[0] - 80 + 16 * i, FIRST[1] - y, .5) for i in range(11) for y in (73, 96)]   # the car park's lamps, and a row of trees and a gatehouse along the road
    crowd("lotlamps", [(join((rod(.1, 8, .03, 8), (0, 0, 0)), (box(1.2, .35, .18, .04), (.5, 0, 8))), solid("lotpost", "6b7075", .4, metal=1.)), (box(.8, .26, .06, .02), solid("lotlamp", "ffd9a0", .3, glow=18.))], len(lp))(
        [W + Vector(p_) for p_ in lp], [(0, 0, 0)] * len(lp), np.ones(len(lp)))
    drive = empty(None, W); add(box(8, 140, .3, .05), ground("driveway", "2a2c2e", "34373a", 3., .6), drive, (FIRST[0] - 15, FIRST[1] - 178, 0))   # the driveway in from the farm road, lamps either side
    add(join(*[(box(.15, 3, .02, 0), (FIRST[0] - 15, FIRST[1] - 240 + 6 * k, .31)) for k in range(22)]), solid("drivelane", "d8d4c8", .6), drive)
    dl = [(FIRST[0] - 15 + sx * 5.5, FIRST[1] - 236 + 19 * k) for k in range(7) for sx in (-1, 1)]
    add(join(*[(join((rod(.09, 7, .02, 8), (0, 0, 0)), (box(1.1, .3, .15, .03), (-sx * .5, 0, 7))), (x, y, .3)) for (x, y), sx in zip(dl, [-1, 1] * 7)]), solid("drivepost", "6b7075", .4, metal=1.), drive)
    add(join(*[(box(.7, .24, .06, .02), (x - sx * .9, y, 7.2)) for (x, y), sx in zip(dl, [-1, 1] * 7)]), solid("drivelamp", "ffd9a0", .3, glow=18.), drive)
    lotlights = [spot(700, "ffd7a0", 110, .3, W + Vector((x - sx * .9, y, 7.)), W + Vector((x - sx * .9, y, 0))) for (x, y), sx in zip(dl, [-1, 1] * 7)]
    lotlights += [spot(900, "ffd7a0", 110, .3, W + Vector((x + .5, y, 7.8)), W + Vector((x + .5, y, 0))) for x, y, _ in lp]   # each lamp's pool of light on the cars
    hedge = [(x + rnd.normal(0, .6), FIRST[1] - 104 + rnd.normal(0, .4)) for x in range(-20, 170, 8) if not 52 < x < 68]
    tr, cr = kinds[1]; crowd("lottrees", [(tr, bark), (cr, broad)], len(hedge))([W + Vector((x, y, .3)) for x, y in hedge], [(0, 0, rnd.uniform(0, TAU)) for _ in hedge], rnd.uniform(.75, 1., len(hedge)))
    gate = empty(None, W + Vector((FIRST[0] - 15, FIRST[1] - 108, .3))); add(box(4, 3.4, 3, .06), solid("gatehouse", "e4e2dc", .6), gate); add(box(4.6, 4, .25, .05), solid("gateroof", "5a6066", .4), gate, (0, 0, 3))
    add(box(3.2, .06, 1.1, .01), lit("gatewin", "ffe0b0", 3.), gate, (0, -1.72, 1.2)); add(box(7, .12, .12, .02), solid("barrier", "e8e4dc", .4), gate, (5.6, -2, 1.05)).color = (1, 1, 1, 1)
    add(join(*[(rod(.08, 10, .02, 8), (FIRST[0] - 20 + 3 * k, FIRST[1] - 95, .5)) for k in range(3)]), solid("flagpole", "c9ccce", .3, metal=1.), None, W)
    sign = add(letters("TSMC", 4.5, .35, .04), lit("sign", "f4f1ea", 2.), first, (-34, -68.4, 32.4))

    # today's science park by night: fab after fab, their offices lit, red lights on their stacks, steam lit by the site lamps;
    # lawns and trees along the roads, full car parks, traffic both ways
    park, lights_, stacks = [], [], []
    for k, (x, y, w, d, h) in enumerate(PARK):
        o, li, tops = fab(f"fab{k}", w, d, h, rnd, TONES[k % len(TONES)]); o.location = W + Vector((x, y, 0)); park.append(o); lights_.append(li); stacks += [o.location + t for t in tops[::3]]
        fl = [area(160000, "ffe7cc", w * .7, 3, W + Vector((x, y - d / 2 - 30, 2)), W + Vector((x, y - d / 2, h * .6))), area(70000, "dfe8ff", d * .6, 3, W + Vector((x + w / 2 + 25, y, 2)), W + Vector((x + w / 2, y, h * .5)))]   # floodlights on the facades
        for f_ in fl:
            f_.data.spread = math.radians(35)
        park += fl
    add(box(1700, 1100, .45, .1), ground("lawn", "2c4220", "3f5a2a", .6, .9), None, W + Vector((0, 860, 0)))
    for y in (420, 560, 830, 1110, 1380):
        street(W + Vector((0, y, .45)), 1700, 12)
    for x in (-760, -520, -180, 180, 560):
        street(W + Vector((x, 950, .46)), 820, 10, False)
    lamps = [(x, y + s_ * 9, .45) for y in (420, 560, 830, 1110, 1380) for x in range(-840, 841, 36) for s_ in (-1, 1)]
    streetlights = [spot(3500, "ffd2a0", 120, .25, W + Vector((x + .6, y, 8.9)), W + Vector((x + .6, y, 0))) for x, y, _ in lamps[::2]]   # every other lamp's light on the road
    park += streetlights
    crowd("lamps", [(join((rod(.12, 9, .03, 8), (0, 0, 0)), (box(1.4, .4, .2, .05), (.6, 0, 9))), solid("lamppost", "6b7075", .4, metal=1.)), (box(.9, .3, .08, .02), solid("lamphead", "ffd9a0", .3, glow=14.))], len(lamps))(
        [W + Vector(p_) for p_ in lamps], [(0, 0, 0)] * len(lamps), np.ones(len(lamps)))
    rows = [(x + rnd.normal(0, 1.), y + s_ * 15) for y in (560, 830, 1110, 1380) for x in range(-830, 831, 14) for s_ in (-1, 1) if rnd.random() < .7 and all(abs(x - c) > 12 for c in (-760, -520, -180, 180, 560))]
    clumps = []
    for _ in range(900):   # trees in clumps across the lawns, clear of the fabs and the roads
        cx, cy = rnd.uniform(-840, 840), rnd.uniform(330, 1400)
        if any(abs(cx - x) < w / 2 + 45 and abs(cy - y) < d / 2 + 70 for x, y, w, d, h in PARK) or any(abs(cy - ry) < 22 for ry in (420, 560, 830, 1110, 1380)) or any(abs(cx - rx) < 18 for rx in (-760, -520, -180, 180, 560)):
            continue
        clumps += [(cx + rnd.normal(0, 7), cy + rnd.normal(0, 7)) for _ in range(int(rnd.integers(3, 9)))]
    tr, cr = kinds[2]; crowd("lawntrees", [(tr, bark), (cr, broad)], len(clumps))([W + Vector((x, y, .45)) for x, y in clumps], [(0, 0, rnd.uniform(0, TAU)) for _ in clumps], rnd.uniform(.9, 1.6, len(clumps)))
    tr, cr = kinds[0]; crowd("streettrees", [(tr, bark), (cr, broad)], len(rows))([W + Vector((x, y, .45)) for x, y in rows], [(0, 0, rnd.uniform(0, TAU)) for _ in rows], rnd.uniform(.9, 1.2, len(rows)))
    parked = [W + Vector((x + 3 * i, y - d / 2 - 40 - 6.5 * j, .5)) for x, y, w, d, h in PARK for i in range(int(w * .3 / 3)) for j in range(3) if rnd.random() < .8]
    park_cars("parked", still, parked, math.pi / 2, rc)
    lanes = [(y + o_, s_) for y in (420, 560, 830, 1110) for o_, s_ in ((-2.6, 1), (2.6, -1))]
    traffic = [fleet(f"traffic{j}", kit, 40, rc, (0, 1)) for j in range(len(lanes))]
    vapour = steam(); plumes = [(s_, k, add(ball(1., u=24), vapour, None, s_)) for s_ in stacks for k in range(3)]

    # the cleanroom: a long white bay under a ceiling of filter panels, tools either side of a glossy aisle, pods on rails overhead,
    # and at its far end, behind glass, the yellow light of the lithography bay
    W = CLEAN; L0, L1, LY, HW, H = -12., 100., 72., 15., 5.2
    fl, nd, l = nodes("cleanfloor"); p = nd["Principled BSDF"]; tc, bk, dots, mr, mx = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeMapRange"), nd.new("ShaderNodeMix")
    for b_, s_, mo, c1, c2, c3 in ((bk, .6, .006, "c7cbcc", "bfc3c4", "7d8284"), (dots, .025, .006, "c3c7c8", "c3c7c8", "50555a")):   # raised tiles, each perforated
        b_.offset = 0.; b_.inputs["Scale"].default_value = 1.; b_.inputs["Brick Width"].default_value = s_; b_.inputs["Row Height"].default_value = s_; b_.inputs["Mortar Size"].default_value = mo
        b_.inputs["Color1"].default_value = rgb(c1); b_.inputs["Color2"].default_value = rgb(c2); b_.inputs["Mortar"].default_value = rgb(c3); l.new(tc.outputs["Object"], b_.inputs["Vector"])
    mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = .5; l.new(bk.outputs["Color"], mx.inputs[6]); l.new(dots.outputs["Color"], mx.inputs[7]); l.new(mx.outputs[2], p.inputs["Base Color"])
    l.new(bk.outputs["Fac"], mr.inputs["Value"]); mr.inputs["To Min"].default_value = .12; mr.inputs["To Max"].default_value = .3; l.new(mr.outputs[0], p.inputs["Roughness"]); p.inputs["Metallic"].default_value = 1.
    add(box(2 * HW, L1 - L0, .1, 0), fl, None, W + Vector((0, (L0 + L1) / 2, -.1)))
    for c, a, b_, glow in (("f2f5ff", L0, LY, 1.5), ("ffc24a", LY, L1, 1.6)):   # the ceiling: filter panels in dark frames, white, then yellow
        cl, nd, l = nodes(f"ceiling{c}"); p = nd["Principled BSDF"]; bk, tc = nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexCoord")
        bk.offset = 0.; bk.inputs["Scale"].default_value = 1.; bk.inputs["Brick Width"].default_value = 1.2; bk.inputs["Row Height"].default_value = 1.2; bk.inputs["Mortar Size"].default_value = .045
        bk.inputs["Color1"].default_value = rgb(c); bk.inputs["Color2"].default_value = rgb(c); bk.inputs["Mortar"].default_value = rgb("6a7076"); l.new(tc.outputs["Object"], bk.inputs["Vector"])
        p.inputs["Base Color"].default_value = rgb("3a3d40"); l.new(bk.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
        add(box(2 * HW, b_ - a, .1, 0), cl, None, W + Vector((0, (a + b_) / 2, H)))
    panel = clad("cleanwall", "eceeec", .45)
    for x in (-HW, HW):
        add(box(.2, L1 - L0, H, 0), panel, None, W + Vector((x, (L0 + L1) / 2, 0)))
    for y in (L0, L1):
        add(box(2 * HW, .2, H, 0), panel, None, W + Vector((0, y, 0)))
    add(box(2 * HW, .06, H, 0), glass("bayglass", "f3f0e2", .02), None, W + Vector((0, LY, 0)))
    add(join(*[(box(.12, .14, H, .02), (-HW + i * 2.5, 0, 0)) for i in range(13)]), solid("baymullion", "c9ccce", .3, metal=1.), None, W + Vector((0, LY, 0)))
    for k in range(4):
        area(240, "eef2ff", 24, 16, W + Vector((0, L0 + 10 + k * 18, H - .3)), W + Vector((0, L0 + 10 + k * 18, 0)))
    area(260, "ffc860", 26, 24, W + Vector((0, (LY + L1) / 2, H - .3)), W + Vector((0, (LY + L1) / 2, 0)))
    add(join(*[(box(.12, L1 - L0, .005, 0), (s_ * 2.6, (L0 + L1) / 2, 0)) for s_ in (-1, 1)]), solid("aisleline", "e3bd2d", .5), None, W)
    skins = [solid("tool", "eeeeea", .3, coat=.4), solid("toolgrey", "a8b0b6", .32, coat=.3), solid("toolsteel", "c4c9cd", .22, metal=1.)]
    view, inner, screen, port = glass("toolglass", "dfe8ee", .02), solid("toolinner", "3f8fe0", .4, glow=2.4), solid("screen", "bcd6ff", .2, glow=3.), solid("port", "b9bcbc", .3, metal=1.)
    lamps_ = [solid(f"lamp{c}", c, .3, glow=g) for c, g in (("3cff7a", 14.), ("ffb02e", 4.), ("ff3b2b", 2.))]
    holds = []
    for side in (-1, 1):
        for x0 in (2.8, 8.6):
            y = L0 + 3
            while y < L1 - 6:
                ln, dp, ht = rnd.choice((2.6, 3.4, 4.6, 5.8)), rnd.uniform(2.4, 3.4), rnd.uniform(2.1, 2.8); at = W + Vector((side * (x0 + dp / 2), y + ln / 2, 0)); face = -side * dp / 2
                add(box(dp, ln, ht, .08), skins[int(rnd.integers(3))], None, at)
                if rnd.random() < .7:   # a window into the tool, lit blue inside
                    add(box(.05, ln * .5, ht * .3, .01), view, None, at + Vector((face - side * .02, -ln * .05, ht * .42)))
                    add(box(.05, ln * .45, ht * .26, .01), inner, None, at + Vector((face + side * .12, -ln * .05, ht * .44)))
                add(box(.04, .5, .32, .01), screen, None, at + Vector((face - side * .02, ln * .35, 1.35)))
                add(box(.5, ln * .9, .06, .01), port, None, at + Vector((face - side * .25, 0, 1.0)))
                if rnd.random() < .75:
                    holds.append((at + Vector((face - side * .25, -ln * .2, 1.06)), 0. if side > 0 else math.pi))
                lx = at + Vector((side * dp * .3, -ln / 2 + .3, ht)); add(rod(.035, .1, .005, 12), port, None, lx)
                for j, m in enumerate(lamps_):
                    add(rod(.045, .09, .01, 16), m, None, lx + Vector((0, 0, .12 + .1 * j)))
                y += ln + rnd.uniform(.5, 1.1)
    foup, front, discs = solid("foup", "e9e8e2", .3, coat=.6), glass("foupwindow", "eef0f0", .05), solid("discs", "8fb4b0", .15, metal=1.)
    shell, window = join((box(.34, .38, .34, .05), (.04, 0, 0))), join((box(.01, .36, .3, .005), (-.2, 0, .02)))   # a FOUP: its shell, a clear front onto its wafers
    wafers = join(*[(rod(.15, .004, .001, 24), (0, 0, .05 + .022 * i)) for i in range(10)])
    crowd("foups", [(shell, foup), (window, front), (wafers, discs)], len(holds))([p_ for p_, _ in holds], [(0, 0, r_) for _, r_ in holds], np.ones(len(holds)))
    rail = solid("rail", "4a5055", .35, metal=1.)
    for x in (-1.7, 1.7, -5.5, 5.5):
        add(box(.14, L1 - L0, .16, .01), rail, None, W + Vector((x, (L0 + L1) / 2, H - .7)))
    rider = join((box(.6, .7, .32, .06), (0, 0, .36)), (box(.04, .04, .36, .005), (0, 0, 0)))
    pods = [crowd(f"pods{x}", [(rider, solid("oht", "d8dad8", .35, coat=.4)), (join((shell, (0, 0, -.4))), foup), (join((wafers, (0, 0, -.4))), discs)], 9) for x in (-1.7, 1.7, -5.5, 5.5)]

    def places(t):   # the state of every place at time t
        if not sun:   # the places' sun shines through the dome; nothing else from outside it does
            ws = bpy.data.objects["wsun"]; sun.append(ws); blk = bpy.data.collections.new("wsunblock")
            for o in bpy.data.collections["litworld"].objects:
                if o is not dome:
                    blk.objects.link(o)
            ws.light_linking.blocker_collection = blk
        dusk = .72 if P.flash(t) else .55 * io(seg(t, C["landout"] + .5, C["fabin"] - .5))   # the park by night; the paddies at sunset; the first fab opening at dusk
        night.default_value = dusk; skyglow.default_value = 1.1 * (1 - .7 * dusk ** 1.5); sun[0].data.energy = WSUN[2] * (1 - dusk) ** 2.2; sun[0].data.color = Vector(rgb("ff9a55")[:3]).lerp(Vector(rgb("ff6a3a")[:3]), min(1, dusk * 1.8))
        show(first, P.flash(t) or t > C["landout"] + 1)
        show(drive, t > C["landout"] + 1 and not P.flash(t))
        for o in lotlights:
            o.hide_render = not t > C["landout"] + 1 or P.flash(t)
        on = 1. if P.flash(t) else io(seg(t, C["fabin"] + 1.1, C["fabin"] + 1.7))   # the first fab opens: its lights come on
        first_lit.color = (on, 1, 1, 1); sign.color = (.2 + .8 * on, 1, 1, 1)
        for o in park:
            show(o, P.flash(t))
        motes([LAND + Vector((-45 + 75 * a + .6 * math.sin(.4 * t + 9 * d), -52 + ((60 * b + .5 * t) % 75), .4 + 6 * c + .3 * math.sin(.7 * t + 5 * a))) for a, b, c, d in drift], np.zeros((400, 3)), .6 + .8 * drift[:, 3])
        flock([LAND + Vector((-60 + 5.5 * t + 9 * k, 40 + 14 * k, 13 + 3 * k)) for k in range(5)], [(0, .1 * math.sin(t + k), 0) for k in range(5)], np.ones(5))
        for j, ((y, s_), groups) in enumerate(zip(lanes, traffic)):   # forty cars a lane, east and west
            for put, mine in groups:
                put([LAND + Vector((((k * 43.7 + s_ * 13.5 * t + 61 * j) % 1700) - 850, y, .5)) for k in mine], [(0, 0, 0 if s_ > 0 else math.pi)] * len(mine), np.ones(len(mine))); show(put.obj, P.flash(t))
        for s_, k, o in plumes:   # steam: puffs rising off the stacks, swelling and thinning as they go
            q = (t * .16 + k / 3) % 1.; show(o, P.flash(t)); o.location = s_ + Vector((14 * q * q, 4 * q, 2 + 34 * q)); o.scale = (3 + 13 * q,) * 3; o.color = (.12 * (1 - q) ** 1.5, 1, 1, 1)
        for x, put in zip((-1.7, 1.7, -5.5, 5.5), pods):   # pods running along the rails, each rail its own way
            ys = [L0 + 2 + (k * 11.3 + (1 if x > 0 else -1) * 2.4 * t + 3 * x) % (L1 - L0 - 4) for k in range(9)]
            put([CLEAN + Vector((x, y, H - 1.18)) for y in ys], [(0, 0, 0)] * 9, np.ones(9))
    return places


def keys(clip, T, cam):
    """Each new card is on screen for a second and a half or more before the camera dives; each dive lands on the word that names the place."""
    v, wd, into, entry = cam.v, cam.wd, cam.into, cam.entry
    return [wd(0., "park", (-295, 435, 76), (60, 820, 18), 27.), entry(T["hookout"], "park", "in"), into(T["hookout"], "park"),
            v(T["hookout"] + 1.5, -.22, .55, .95, "out"), v(T["landin"] - .9, -.48, .66, .6), into(T["landin"], "land"),
            entry(T["landin"], "land", "in"), wd(T["landin"] + 1.2, "land", (-15.5, -53, 2.6), (-28, 60, 7), 26., "out"), wd(T["landout"] - .6, "land", (-14.5, -50, 2.5), (-28, 60, 7), 26.),
            entry(T["landout"], "land", "in"), into(T["landout"], "land"),
            v(T["landout"] + .8, -.05, .74, 1.1, "out"), v(T["m3"] - .3, .30, .70, .62), v(T["m3"] + 1.2, .32, .52, .66), v(T["m4"] + .6, -.32, .22, .64),
            v(T["m5"] + .5, .08, -.06, .9), v(T["fabin"] - .75, -.54, -.04, .5), into(T["fabin"], "fab"),
            entry(T["fabin"], "fab", "in"), wd(T["fabin"] + 1.6, "fab", (57.3, 97, 3.1), (50, 200, 14), 26., "out"), wd(T["fabout"] - .7, "fab", (57.6, 102, 3.), (50, 200, 14), 26.),
            entry(T["fabout"], "fab", "in"), into(T["fabout"], "fab"),
            v(T["fabout"] + .8, .2, -.3, .9, "out"), v(T["tags"] - .2, .1, -.3, 1.15), v(T["designs"] + 1.4, -.15, -.3, 1.3), v(T["m7"] + .4, -.18, -.48, .82),
            v(T["m8"] - .1, .3, -.58, .9), v(T["cleanin"] - .75, .58, -.6, .5), into(T["cleanin"], "clean"),
            entry(T["cleanin"], "clean", "in"), wd(T["cleanin"] + 1.4, "clean", (-1., 3, 1.85), (0, 40, 1.3), 24., "out"), wd(T["cleanout"] - .6, "clean", (-.9, 5, 1.85), (0, 40, 1.3), 24.),
            entry(T["cleanout"], "clean", "in"), into(T["cleanout"], "clean"),
            v(T["cleanout"] + .8, .3, -.55, .95, "out"), v(T["pays"] - .4, -.12, -.5, .9), v(T["intelchips"] + .9, -.05, -.45, 1.0), v(T["m10"] + .4, .2, -.8, .86), v(T["apple"] + .9, .1, -.6, .96),
            v(clip.wd("m10", 10) + 1.5, 0, -.1, 1.3, tilt=26), v(clip.card + 1, 0, -.12, 1.22)]


def snaps(clip, T):
    """Each photo's renders: (shown from, rendered at); a place that moves gets one for the way in and one for the way out."""
    return {"park": [(0., T["hookout"])], "land": [(0., T["landin"]), (T["landin"] + .5, T["landout"])], "fab": [(0., T["fabin"]), (T["fabin"] + .5, T["fabout"])],
            "clean": [(0., T["cleanin"]), (T["cleanin"] + .5, T["cleanout"])]}
