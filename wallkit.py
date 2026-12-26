"""What the plan-on-a-wall looks share: writing that appears line by line as if written, strokes that draw themselves, and the
move texts. Each written thing is a picture on a flat sheet; its object colour's red channel says how much has been written."""
from stage import *

MOVES = {"m1": ("1965", "Berkshire Hathaway", "a textile mill,", "losing money"), "m2": ("Stop feeding", "the mill.", "Take its cash."),
         "m3": ("1967", "National Indemnity", "insurance", "$8.6 million"), "m4": ("Premiums in", "today. Claims", "paid years later."), "m5": ("FLOAT",),
         "m6": ("1972", "See's Candies", "$25 million"), "m7": ("Its profits buy", "the next business.", "And the next."), "m8": ("More insurers.", "More float."),
         "m9": ("Never had", "to borrow."), "m10": ("2024", "float $171 billion", "worth over", "$1 trillion")}
ORDER = list(MOVES)
KEY = {"m3": 3, "m6": 2, "m10": 1}           # the line that holds the deal's figure

TEXT = {"m1": (-2.95, 2.72), "m2": (-1.75, 2.72), "m3": (-1.75, 2.02), "m4": (-.5, 2.72), "m6": (.75, 2.72), "m7": (.75, 2.1), "m8": (1.95, 2.72), "m9": (1.95, 2.25), "m10": (1.95, 1.72)}
FC, FR = (-.1, 1.5), .42                # the FLOAT circle; the plan spans x -3.2..3.2, z .9..2.9


def plan(S):
    """The diagram every wall draws, move by move: S(beat, start after the beat, seconds, points (x, z), width, red, arrowhead)."""
    # m1: a sketch of the mill: walls, saw-tooth roof, a chimney, under the words
    mx_, mz = -2.5, 1.55
    S("m1", 2.5, 2.4, [(mx_ - .38, mz - .28), (mx_ - .38, mz + .05), (mx_ - .25, mz + .18), (mx_ - .25, mz + .05), (mx_ - .1, mz + .18), (mx_ - .1, mz + .05), (mx_ + .05, mz + .18), (mx_ + .05, mz + .05), (mx_ + .2, mz + .05), (mx_ + .2, mz + .42), (mx_ + .3, mz + .42), (mx_ + .3, mz - .28), (mx_ - .38, mz - .28)])
    for k in range(4):
        S("m1", 4.6 + k * .15, .3, [(mx_ - .3 + k * .13, mz - .12), (mx_ - .3 + k * .13, mz - .03)], .012)
    S("m1", 6.5, 1.0, [(mx_ - .45, mz - .42), (mx_ + .1, mz + .48)], .02, True)          # struck out as it dies
    S("m2", 2.2, 1.4, [(mx_ + .35, mz - .05), (-1.85, 1.62), (-1.78, 1.78)], .02, False, .07)
    S("m3", 3.4, 1.2, [(-1.8, 2.06), (-.6, 2.06), (-.6, 1.36), (-1.8, 1.36), (-1.8, 2.06)], .014)
    for k, a in enumerate(np.linspace(1.75, 3.3, 5)):   # m4: premiums pour into the circle from all round
        c = Vector((FC[0], 0, FC[1])); d = Vector((math.cos(a), 0, math.sin(a)))
        if a < 2.2 or a > 2.8:
            S("m4", 2.6 + k * .25, .5, [(c.x + d.x * (FR + .38), c.z + d.z * (FR + .38)), (c.x + d.x * (FR + .06), c.z + d.z * (FR + .06))], .014, False, .05)
    S("m4", 3.9, .8, [(FC[0] + .3, FC[1] - .34), (FC[0] + .6, FC[1] - .62)], .008, False, .04)     # claims: a thin trickle out, years later
    S("m5", 1.0, 1.8, [(FC[0] + FR * math.cos(a), FC[1] + FR * math.sin(a)) for a in np.linspace(1.6, 1.6 + TAU * 1.03, 40)], .02, True)
    S("m5", 3.2, .9, [(FC[0] + .48, FC[1] + .1), (.68, 1.95)], .016, False, .06)                    # invest it
    S("m6", 2.0, .9, [(FC[0] + .45, FC[1] + .3), (.7, 2.4)], .016, False, .06)
    tree = [(.6 + k * .2, 1.02 + .08 * (k % 2)) for k in range(8)]
    S("m7", 1.6, .7, [(1.3, 1.62), (1.3, 1.38)], .014)
    for k, (bx, bz) in enumerate(tree):
        S("m7", 2.0 + k * .28, .35, [(1.3, 1.38), (bx, bz + .12)], .01)
        S("m7", 2.2 + k * .28, .35, [(bx + .055 * math.cos(a), bz + .055 * math.sin(a)) for a in np.linspace(1.6, 1.6 + TAU, 14)], .01)
    S("m8", 2.0, 1.1, [(1.95, 2.42), (1.2, 2.0), (FC[0] + .4, FC[1] + .22)], .016, False, .06)
    for k in range(2):
        S("m9", 2.2 + k * .3, .5, [(1.98, 2.04 - k * .035), (2.95, 2.04 - k * .035)], .012, True)
    S("m10", 3.6, 1.4, [(1.9, 1.76), (3.15, 1.76), (3.15, 1.06), (1.9, 1.06), (1.9, 1.76)], .016, True)


def shots(y=0., near=1.45):
    """The camera along the wall: the hook rakes across the whole plan, each move close at an angle with its writing below the
    counter and captions at the top of the frame, the end pulls back across it."""
    def sh(key, lens=26):
        x, z = (TEXT[key][0] + .52, TEXT[key][1] - .12) if key in TEXT else (FC[0], FC[1] + .22); s = 1 if x < 0 else -1
        return (key, (x + .45 * s, y - near, z + .12), (x, y, z), lens)
    return [("h", (1.5, y - 1.45, 1.95), (-1.3, y, 1.72), 22)] + [sh(k) for k in ORDER[:9]] + [
            ("m10", (-2.6, y - 2.3, 2.05), (.6, y, 1.8), 22), ("z", (-2.9, y - 2.6, 2.1), (.6, y, 1.8), 21)]


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(ROOT / name), size)


def writing(file, lines, face="hand.ttf", size=110, ink=(20, 20, 24), key=None, accent=(190, 28, 28), row=150, width=1100, chalk=False):
    """A picture of handwritten lines on nothing, one row per line, so the reveal can follow the rows."""
    from PIL import Image, ImageDraw, ImageFilter
    if not (ROOT / file).exists():
        h = row * len(lines); im = Image.new("RGBA", (width, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, s in enumerate(lines):
            c = accent if (i == key or (i == 0 and s[:2] in ("19", "20"))) else ink; d.text((20, i * row + row / 2), s, font=font(face, size if i or len(lines) == 1 else int(size * 1.08)), fill=c + (255,), anchor="lm")
        if chalk:   # dry chalk: the stroke breaks up where the board's grain shows through
            rnd = random.Random(file); a = im.getchannel("A"); g = Image.effect_noise((width, h), 90).point(lambda v: 255 if v > 92 else 0)
            a = Image.composite(a, Image.new("L", (width, h), 0), g).filter(ImageFilter.GaussianBlur(.7)); im.putalpha(a)
        im.save(ROOT / file)
    return file


def reveal(name, file, lines, rough=.6, glow=0.):
    """A material for a written picture: rows appear one after another, each left to right, as the object's red channel goes 0..1."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; im = nd.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(ROOT / file)); im.extension = "CLIP"
    tc, sx, oi, sc = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeSeparateXYZ"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor")
    l.new(tc.outputs["UV"], im.inputs[0]); l.new(tc.outputs["UV"], sx.inputs[0]); l.new(oi.outputs["Color"], sc.inputs[0])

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
    U, V = sx.outputs[0], sx.outputs[1]; R = M("MULTIPLY", sc.outputs[0], float(lines)); li = M("FLOOR", M("MULTIPLY", M("SUBTRACT", 1., V), float(lines))); fl = M("FLOOR", R)
    shown = M("MAXIMUM", M("LESS_THAN", li, fl), M("MULTIPLY", M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", li, fl)), .5), M("LESS_THAN", U, M("FRACT", R))))
    l.new(im.outputs["Color"], p.inputs["Base Color"]); l.new(M("MULTIPLY", im.outputs["Alpha"], shown), p.inputs["Alpha"]); p.inputs["Roughness"].default_value = rough
    if glow:
        l.new(im.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    return m


def sheet_on(m, w, h, at, y, tilt=0.):
    """A flat picture facing the camera (-y), its centre at (x, z) = at."""
    o = add(mesh([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), m, None, (at[0], y, at[1]), (0, tilt, 0))
    o.color = (0, 0, 0, 1)
    return o


def drawn(name, color, rough=.6, dry=0., glow=0.):
    """A material for strokes that draw themselves: shown where the mesh's u is below the object's red channel."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb(color); p.inputs["Roughness"].default_value = rough
    at_, oi, sc, lt = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath")
    at_.attribute_name = "u"; l.new(oi.outputs["Color"], sc.inputs[0]); lt.operation = "LESS_THAN"; l.new(at_.outputs["Fac"], lt.inputs[0]); l.new(sc.outputs[0], lt.inputs[1]); a = lt.outputs[0]
    if dry:
        nz, gt, mu = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeMath"); nz.inputs["Scale"].default_value = 260.; nz.inputs["Detail"].default_value = 4
        gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = dry; l.new(nz.outputs["Fac"], gt.inputs[0]); mu.operation = "MULTIPLY"; l.new(a, mu.inputs[0]); l.new(gt.outputs[0], mu.inputs[1]); a = mu.outputs[0]
    l.new(a, p.inputs["Alpha"])
    if glow:
        p.inputs["Emission Color"].default_value = rgb(color); p.inputs["Emission Strength"].default_value = glow
    return m


def ribbon(pts, w, y, m, head=0.):
    """A flat stroke through points (x, z) at depth y, drawn by u along its length; head: an arrowhead of that size at the end."""
    P = [Vector((x, 0, z)) for x, z in pts]; fine = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        fine += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [k / 10 for k in range(10)]]
    fine.append(P[-1]); L = [0.]
    for i in range(1, len(fine)):
        L.append(L[-1] + (fine[i] - fine[i - 1]).length)
    v, uu = [], []
    for i, p in enumerate(fine):
        t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized(); n = Vector((-t.z, 0, t.x)); ww = w * (.7 + .3 * math.sin(math.pi * min(1, L[i] / L[-1] * 1.2)))
        v += [p + n * ww / 2 + Vector((0, y, 0)), p - n * ww / 2 + Vector((0, y, 0))]; uu += [L[i] / L[-1] * .97] * 2
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(fine) - 1)]
    if head:
        e, t = fine[-1], (fine[-1] - fine[-3]).normalized(); n = Vector((-t.z, 0, t.x)); base = len(v)
        for s in (1, -1):
            q = e - t * head + n * head * .6 * s; d = (q - e).normalized(); nn = Vector((-d.z, 0, d.x)) * w * .45
            v += [e + nn + Vector((0, y, 0)), e - nn + Vector((0, y, 0)), q - nn + Vector((0, y, 0)), q + nn + Vector((0, y, 0))]; uu += [.985] * 4; f.append(tuple(range(len(v) - 4, len(v))))
    me = mesh(v, f); me.attributes.new("u", "FLOAT", "POINT").data.foreach_set("value", uu); o = add(me, m); o.color = (0, 0, 0, 1)
    return o


def steps(t, clip, beat, n, a=.3, per=.9):
    """How much of n lines is written, 0..1: from a seconds into the beat, per seconds a line; all of it during the hook."""
    return .999 if t < clip.t0("m1") else max(0., min(n - .001, (t - clip.t0(beat) - a) / per)) / n
