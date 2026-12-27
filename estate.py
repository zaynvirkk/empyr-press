"""The buildings and money of the Berkshire story, at any size: the textile mill with its saw-tooth roof and chimney, the insurer's
stone office, the chocolate shop with its striped awning, the towers of the businesses bought after, and stacks of bank notes.
Each maker builds under a new empty standing on z = 0 and returns it with the parts a look animates."""
from stage import *


def masonry(name, c1, c2, mortar, bw, bh, scale=1.):
    """Bricks or stone courses on any object, laid in its own coordinates: brick width bw and course height bh in metres."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; bk, tc, sx, cb, ad = nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeSeparateXYZ"), nd.new("ShaderNodeCombineXYZ"), nd.new("ShaderNodeMath")
    bk.inputs["Scale"].default_value = 1. / scale; bk.inputs["Mortar Size"].default_value = .12 * bh * scale; bk.inputs["Brick Width"].default_value = bw; bk.inputs["Row Height"].default_value = bh
    bk.inputs["Color1"].default_value = rgb(c1); bk.inputs["Color2"].default_value = rgb(c2); bk.inputs["Mortar"].default_value = rgb(mortar)
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[0], ad.inputs[0]); l.new(sx.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], bk.inputs["Vector"])
    l.new(bk.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .8
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .002; l.new(bk.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
    return m


def windows(name, lit, scale=1., w=.9, h=1.4, glow=4.):
    """Rows of windows over a facade: dark glass where unlit, lit ones glowing; the object's red channel dims them all (1 = on)."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; bk, tc, sx, cb, ad, oi, sc, mu = (nd.new(k) for k in ("ShaderNodeTexBrick", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeMath", "ShaderNodeObjectInfo", "ShaderNodeSeparateColor", "ShaderNodeMath"))
    bk.inputs["Scale"].default_value = 1. / scale; bk.inputs["Mortar Size"].default_value = .3 * scale; bk.inputs["Brick Width"].default_value = w; bk.inputs["Row Height"].default_value = h; bk.offset = 0.
    bk.inputs["Color1"].default_value = rgb(lit); bk.inputs["Color2"].default_value = rgb("1a1e24"); bk.inputs["Mortar"].default_value = rgb("101215"); bk.inputs["Bias"].default_value = -.6
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[0], ad.inputs[0]); l.new(sx.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], bk.inputs["Vector"])
    p.inputs["Base Color"].default_value = rgb("15181c"); p.inputs["Roughness"].default_value = .15; l.new(bk.outputs["Color"], p.inputs["Emission Color"])
    l.new(oi.outputs["Color"], sc.inputs[0]); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = glow; l.new(sc.outputs[0], mu.inputs[0]); l.new(mu.outputs[0], p.inputs["Emission Strength"])
    return m


def lit(name, color, glow=3.):
    """Warm window glass whose glow follows the object's red channel (1 = lit, 0 = dark)."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; oi, sc, mu = nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath")
    p.inputs["Base Color"].default_value = rgb("202428"); p.inputs["Roughness"].default_value = .15; p.inputs["Emission Color"].default_value = rgb(color)
    l.new(oi.outputs["Color"], sc.inputs[0]); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = glow; l.new(sc.outputs[0], mu.inputs[0]); l.new(mu.outputs[0], p.inputs["Emission Strength"])
    return m


def prism(w, d, h):
    """A roof ridge along x: a triangle w across the eaves (in y), h high, d long."""
    return mesh([(-d / 2, -w / 2, 0), (d / 2, -w / 2, 0), (d / 2, w / 2, 0), (-d / 2, w / 2, 0), (-d / 2, 0, h), (d / 2, 0, h)], [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)])


def mill(s=1., grain=None):
    """The textile mill: a long brick hall, a saw-tooth roof, rows of tall lit windows and a chimney (grain: the brick scale, s by
    default, 1 for a full-size mill). Returns (root, windows)."""
    root = empty(); brick = masonry("millbrick", "8a3b26", "7a3322", "b8a894", .22, .075, grain or s); slate = solid("slate", "3b3f45", .6)
    sill, frame = solid("sill", "d8cfbd", .7, bump=(200, .1)), solid("millframe", "2b2724", .5)
    L, D, H = 2.4 * s, 1.0 * s, .7 * s
    add(box(L + .04 * s, D + .04 * s, .06 * s, .005 * s), solid("plinth", "5e5852", .8, bump=(120, .2)), root); add(box(L, D, H, .01 * s), brick, root)
    add(box(L + .03 * s, D + .03 * s, .04 * s, .005 * s), sill, root, (0, 0, H - .04 * s))
    win, glass = [], lit("millglass", "ffcf8a")
    for side in (-1, 1):
        for k in range(9):
            x, y = -L / 2 + .2 * s + k * .25 * s, side * (D / 2 + .005 * s)
            o = add(box(.12 * s, .02 * s, .34 * s, 0), glass, root, (x, y, .2 * s)); o.color = (1, 1, 1, 1); win.append(o)
            add(box(.15 * s, .05 * s, .02 * s, .002 * s), sill, root, (x, side * D / 2, .18 * s)); add(box(.15 * s, .035 * s, .035 * s, .002 * s), sill, root, (x, side * D / 2, .54 * s))
            add(box(.008 * s, .026 * s, .34 * s, 0), frame, root, (x, y, .2 * s))
            for z in (.31, .43):
                add(box(.12 * s, .026 * s, .008 * s, 0), frame, root, (x, y, z * s))
    for k in range(6):   # the saw-tooth roof: steep glazed faces to the north
        r = add(mesh([(-D / 2, 0, 0), (D / 2, 0, 0), (D / 2, .4 * s, 0), (-D / 2, .4 * s, 0), (-D / 2, .4 * s, .28 * s), (D / 2, .4 * s, .28 * s)], [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)]), slate, root, (-L / 2 + k * .4 * s, 0, H), (0, 0, math.pi / 2))
        r.location.x += .4 * s
    ch = add(rod(.09 * s, 2.0 * s, .005 * s, 24), brick, root, (L / 2 - .25 * s, D * .3, 0)); add(rod(.11 * s, .08 * s, .005 * s, 24), brick, root, (L / 2 - .25 * s, D * .3, 2.0 * s))
    add(rod(.1 * s, .04 * s, .005 * s, 24), sill, root, (L / 2 - .25 * s, D * .3, 1.5 * s))
    return root, win


def insurer(s=1., grain=None):
    """The insurer's office: pale stone on a stepped base, six columns, a pediment, a bronze door (grain as for the mill)."""
    root = empty(); stone = masonry(f"stone{grain or s:g}", "d9d1c1", "cfc6b4", "bfb5a2", .6, .2, grain or s); col = solid("column", "e3dccd", .5)
    add(box(1.7 * s, 1.2 * s, .12 * s, .01 * s), col, root); add(box(1.6 * s, 1.1 * s, .12 * s, .01 * s), col, root, (0, 0, .12 * s))
    add(box(1.4 * s, .8 * s, .95 * s, .01 * s), stone, root, (0, .1 * s, .24 * s))
    for k in range(6):
        x = -.6 * s + k * .24 * s; add(rod(.055 * s, .8 * s, .006 * s, 20), col, root, (x, -.4 * s, .24 * s))
        add(box(.14 * s, .14 * s, .035 * s, .004 * s), col, root, (x, -.4 * s, .24 * s)); add(box(.14 * s, .14 * s, .035 * s, .004 * s), col, root, (x, -.4 * s, 1.005 * s))
    add(box(1.0 * s, .2 * s, .06 * s, .004 * s), col, root, (0, -.68 * s, 0)); add(box(1.0 * s, .1 * s, .06 * s, .004 * s), col, root, (0, -.63 * s, .06 * s))
    for side in (-1, 1):   # tall windows down each side
        for k in range(3):
            add(box(.02 * s, .14 * s, .42 * s, 0), solid("insglass", "1d2228", .12), root, (side * .705 * s, -.15 * s + k * .27 * s, .42 * s))
    add(box(1.55 * s, 1.0 * s, .1 * s, .01 * s), col, root, (0, 0, 1.04 * s)); add(prism(1.55 * s, 1.0 * s, .22 * s), col, root, (0, 0, 1.14 * s), (0, 0, math.pi / 2))
    add(box(.24 * s, .03 * s, .5 * s, 0), solid("bronze", "6b4a2b", .35, metal=1.), root, (0, -.31 * s, .24 * s))
    return root


def shop(s=1., day=False):
    """The chocolate shop: a cream two-storey front with a red and white striped awning and lit windows (day: dark glass)."""
    from PIL import Image, ImageDraw
    if not (ROOT / "awning.png").exists():
        im = Image.new("RGB", (512, 128), (246, 241, 232)); d = ImageDraw.Draw(im)
        for x in range(0, 512, 64):
            d.rectangle((x, 0, x + 31, 128), fill=(196, 22, 40))
        im.save(ROOT / "awning.png")
    root = empty(); cream = solid("cream", "efe6d6", .6, bump=(60, .02)); trim = solid("shoptrim", "2a2522", .4, coat=.4)
    add(box(1.0 * s, .7 * s, 1.1 * s, .01 * s), cream, root); add(box(1.06 * s, .76 * s, .06 * s, .01 * s), trim, root, (0, 0, 1.1 * s))
    add(box(.7 * s, .02 * s, .4 * s, 0), (solid("daypane", "222a31", .06) if day else solid("shopglass", "ffd9a8", .2, glow=2.5)), root, (0, -.36 * s, .14 * s))
    aw = add(mesh([(-.45 * s, 0, 0), (.45 * s, 0, 0), (.45 * s, -.3 * s, -.18 * s), (-.45 * s, -.3 * s, -.18 * s)], [(0, 1, 2, 3)], [(0, 1), (1, 1), (1, 0), (0, 0)]), printed("awning.png", .7), root, (0, -.36 * s, .72 * s))
    for k in range(2):
        add(box(.22 * s, .02 * s, .26 * s, 0), (solid("daypane", "222a31", .06) if day else solid("upglass", "ffd9a8", .2, glow=1.5)), root, (-.22 * s + k * .44 * s, -.36 * s, .78 * s))
    return root


TOWER_LOOKS = (("ffd49a", "glass"), ("ffe4c0", "brick"), ("fff0d8", "stone"), ("ffd49a", "glass"), ("ffe4c0", "steel"), ("fff0d8", "glass"), ("ffd49a", "stone"), ("ffe4c0", "brick"))


def tower(k, s=1., h=3., grain=None):
    """One of the businesses bought after: a tower in its own skin (grain: the brick scale, s by default, 1 for a full-size tower,
    whose windows are then a storey high). Returns (root, windows object)."""
    lit, kind = TOWER_LOOKS[k % len(TOWER_LOOKS)]; root = empty(); w, d = (.9 + .2 * (k % 3)) * s, (.8 + .15 * (k % 2)) * s; g, wg = grain or s, 4. * grain if grain else s
    skin = {"glass": windows(f"tg{k}", lit, wg, .7, .9, 1.2), "brick": masonry(f"tb{k}", "7d4030", "6d3729", "a99883", .22, .075, g), "stone": masonry(f"ts{k}", "cfc4ae", "c4b9a2", "b3a891", .7, .35, g),
            "steel": solid(f"tst{k}", "6c737b", .35, metal=1.)}[kind]
    body = add(box(w, d, h * s, .01 * s), skin, root)
    if kind == "glass":   # the curtain wall's mullions
        fin = solid(f"tfin{k}", "8b939c", .35, metal=1.)
        for side in (-1, 1):
            for j in range(int(w / (.16 * s)) + 1):
                add(box(.012 * s, .03 * s, h * s, 0), fin, root, (-w / 2 + j * w / int(w / (.16 * s)), side * d / 2, 0))
            for j in range(int(d / (.16 * s)) + 1):
                add(box(.03 * s, .012 * s, h * s, 0), fin, root, (side * w / 2, -d / 2 + j * d / int(d / (.16 * s)), 0))
    if kind != "glass":   # a band of lit windows up each face
        for side in (-1, 1):
            add(box(w * .82, .01 * s, h * s * .9, 0), windows(f"tw{k}{side}", lit, wg, .5, .8, 1.2), root, (0, side * (d / 2 + .004 * s), h * s * .05))
    add(box(w * .7, d * .7, .12 * s, .01 * s), solid(f"tcap{k}", "3a3d42", .5), root, (0, 0, h * s))
    return root, body


def stacks(name, n):
    """n bricks of bank notes (a paper band round each) as one crowd: put(xyz, turn, size)."""
    from goods import note
    nm = note(); top = sheet(.154, .064, False); top.transform(Matrix.Translation((0, 0, .0201)))
    return crowd(name, [(box(.156, .066, .02, .0015), solid("noteedge", "dfe3d0", .8, bump=(900, .3))), (top, nm), (box(.03, .068, .0205, .0005), solid("band", "c9b48a", .6))], n)
