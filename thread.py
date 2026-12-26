"""Berkshire as string art on a plywood gallery wall. Each move appears in lettering on the wood as it is told; brass nails go in
and red and black thread winds from nail to nail into its diagram: the mill, the cash taken out, the ring of nails round FLOAT,
a branch for every business, under warm gallery spots."""
from plot import Buffett
from stage import *
from wallkit import FC, KEY, MOVES, TEXT, plan, reveal, sheet_on, shots, steps, writing

EXPOSURE, GRADE = -.2, "AgX - Medium High Contrast"
NAILS = 600


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(17); world("d8d2c8", .22)
    for x in (-2.6, -.9, .9, 2.6):   # the gallery's track spots, each a warm pool on the wood
        spot(260, "ffe1b8", 38, .05, (x * .9, -1.6, 3.9), (x, 0, 1.75))
    area(40, "eef2f6", 4, 2, (0, -3.5, 1.8), (0, 0, 1.8)).visible_glossy = False
    ply, nd, l = nodes("ply"); p = nd["Principled BSDF"]; wv, nz, rp, tc, mp = nd.new("ShaderNodeTexWave"), nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB"), nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (.35, 1, 1); l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], wv.inputs[0]); l.new(mp.outputs[0], nz.inputs[0])
    wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 2.5; wv.inputs["Distortion"].default_value = 2.; wv.inputs["Detail"].default_value = 2; nz.inputs["Scale"].default_value = 6.
    mx = nd.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; l.new(wv.outputs["Fac"], mx.inputs[0]); l.new(nz.outputs["Fac"], mx.inputs[1]); l.new(mx.outputs[0], rp.inputs["Fac"])
    rp.color_ramp.elements[0].color = rgb("e3cda9"); rp.color_ramp.elements[1].color = rgb("d6b88e"); l.new(rp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .55
    for k in range(8):   # plywood sheets with their seams
        add(box(1.218, .03, 2.438, .002), ply, None, (-4.27 + k * 1.22, .015, .5))
    add(box(12, .2, 6, 0), solid("wall", "efece6", .8), None, (0, .13, -1)); add(box(12, 6, .1, 0), solid("concrete", "8f8b85", .25, coat=.3, bump=(20, .04)), None, (0, -3, -.1))

    ink, red = (36, 34, 32), (176, 22, 30)
    words = {}
    for key, (x0, ztop) in TEXT.items():
        lines = MOVES[key]; f = writing(f"thread_{key}.png", lines, face="text.ttf", size=72, ink=ink, key=KEY.get(key), accent=red, row=120)
        w_ = 1.05; h = w_ * 120 * len(lines) / 1100; words[key] = (sheet_on(reveal(f"t{key}", f, len(lines), .6), w_, h, (x0 + w_ / 2, ztop - h / 2), -.0005), len(lines))
    f = writing("thread_float.png", ("FLOAT",), face="black.ttf", size=150, ink=red, row=220, width=600); words["m5"] = (sheet_on(reveal("tfloat", f, 1, .6), .5, .18, (FC[0] + .01, FC[1]), -.0005), 1)

    mats = {}
    for r_, c in ((True, "b3121c"), (False, "232325")):
        m, nd, l = nodes(f"thread{r_}"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb(c); p.inputs["Roughness"].default_value = .75; p.inputs["Sheen Weight"].default_value = .4
        at_, oi, sc, lt, trn, mx2 = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
        at_.attribute_name = "u"; l.new(oi.outputs["Color"], sc.inputs[0]); lt.operation = "LESS_THAN"; l.new(at_.outputs["Fac"], lt.inputs[0]); l.new(sc.outputs[0], lt.inputs[1])
        l.new(lt.outputs[0], mx2.inputs[0]); l.new(trn.outputs[0], mx2.inputs[1]); l.new(p.outputs[0], mx2.inputs[2]); l.new(mx2.outputs[0], nd["Material Output"].inputs["Surface"]); mats[r_] = m
    brass = solid("brass", "c9a25a", .3, metal=1.)
    nail = join((rod(.0028, .034, .0008, 10), Matrix.Translation((0, 0, 0))), (rod(.0075, .0025, .0008, 16), Matrix.Translation((0, 0, .034))))
    nail.transform(Matrix.Rotation(math.pi / 2, 4, "X")); nails = crowd("nails", [(nail, brass)], NAILS); holes = []
    threads = []

    def S(beat, a, d, pts, w=.016, r=False, head=0.):
        pts = [Vector((x, -.022, z)) for x, z in pts]; fine = [pts[0]]
        for i in range(len(pts) - 1):   # straight runs from nail to nail
            fine += [pts[i].lerp(pts[i + 1], k / 6) for k in range(1, 7)]
        me = tube(fine, .0034 if w < .015 else .0046, 6); o = add(me, mats[r]); L = [0.]
        for i in range(1, len(fine)):
            L.append(L[-1] + (fine[i] - fine[i - 1]).length)
        vs = [Vector(v.co) for v in me.vertices]; ts = [L[min(range(len(fine)), key=lambda j: (fine[j] - v).length_squared)] / L[-1] * .99 for v in vs]
        me.attributes.new("u", "FLOAT", "POINT").data.foreach_set("value", ts); o.color = (0, 0, 0, 1); threads.append((beat, a, d, o))
        for k, q in enumerate(pts):   # the nails go in, one after another, just ahead of the thread
            holes.append((beat, a + d * k / max(1, len(pts)), (q.x, 0, q.z)))
    plan(S)
    cam = shots(0., 1.5)

    def pose(t):
        for key, (o, n) in words.items():
            o.color = (steps(t, clip, key, n), 0, 0, 1)
        for beat, a, d, o in threads:
            o.color = ((1. if t < clip.t0("m1") else seg(t, clip.t0(beat) + a, clip.t0(beat) + a + d)), 0, 0, 1)
        xyz = []
        for beat, a, (x, _, z) in holes[:NAILS]:
            k = 1. if t < clip.t0("m1") else seg(t, clip.t0(beat) + a - .25, clip.t0(beat) + a)
            xyz.append((x, .012 - .03 * (1 - k), z) if k > 0 else (0, 50, 0))
        xyz += [(0, 50, 0)] * (NAILS - len(xyz)); nails(xyz, np.zeros((NAILS, 3)), np.ones(NAILS))
        loc, at, lens = glide(t, clip, cam, 1.8, .07); shoot(loc, at, lens, 2.4 if lens < 28 else 1.8)
    return pose
