"""What the places are made of, shared by every place in the library (places.py): materials (glass, cladding, foliage, roof
tiles, paddy water, mist, steam), the sky dome each place stands under, and shapes made from their parameters (trees, palms, rice,
egrets, cars, a farmhouse, a shrine, a chip fab)."""
from dive import ground
from estate import lit, masonry
from stage import *
from mathutils import Euler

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


SUNSET = (("ff8a3d", 0.), ("ffad6a", .035), ("f0b48c", .09), ("a6b2c4", .25), ("5f84b8", .55), ("3a5f9e", 1.))   # the horizon gold to deep blue overhead
DAYSKY = (("dfe6ee", 0.), ("c7d6e6", .06), ("9fbcdc", .25), ("6d9bd0", .6), ("4f84c4", 1.))   # a clear day: pale at the horizon, blue overhead
NIGHTSKY = (("3a3a4a", 0.), ("1a2238", .1), ("070b18", 1.))


def sky(W, sun, r=7000., day=SUNSET, night=NIGHTSKY, glow="ffb46a"):
    """The places' sky, a dome round them. By day (sunset): gold at the horizon to deep blue overhead, a glow round the sun and
    the sun's own disc, bright enough to bloom. By night: violet-free dusk blue, a little city light at the horizon. Returns (dome,
    the night switch: 0 sunset, 1 night). It blocks the board's daylight from the places; only the places' own sun is let through it."""
    m, nd, l = nodes(f"sky{W.x:.0f}"); nd.remove(nd["Principled BSDF"]); em = nd.new("ShaderNodeEmission")
    tc, nm, sx, mr, rp, rn, dt, gm, pw, mx, dk, ds, dm, nt, nx = (nd.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB",
        "ShaderNodeValToRGB", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeValue", "ShaderNodeMix"))
    nm.operation = "NORMALIZE"; l.new(tc.outputs["Object"], nm.inputs[0]); l.new(nm.outputs[0], sx.inputs[0]); l.new(sx.outputs[2], mr.inputs["Value"]); mr.inputs["From Min"].default_value = -.02; mr.inputs["From Max"].default_value = .7
    for ramp, stops in ((rp, day), (rn, night)):
        e = ramp.color_ramp.elements; e[0].color = rgb(stops[0][0]); e[1].position = 1.; e[1].color = rgb(stops[-1][0])
        for c, at in stops[1:-1]:
            e.new(at).color = rgb(c)
        l.new(mr.outputs[0], ramp.inputs["Fac"])
    dt.operation = "DOT_PRODUCT"; l.new(nm.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = Vector(sun).normalized()
    gm.inputs["From Min"].default_value = .93; gm.inputs["From Max"].default_value = 1.; l.new(dt.outputs["Value"], gm.inputs["Value"]); pw.operation = "POWER"; pw.inputs[1].default_value = 4.; l.new(gm.outputs[0], pw.inputs[0])
    mx.data_type, mx.blend_type = "RGBA", "ADD"; l.new(pw.outputs[0], mx.inputs["Factor"]); l.new(rp.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = rgb(glow)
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


