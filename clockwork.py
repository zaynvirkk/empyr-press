"""Berkshire as a watch movement seen up close in daylight. The dying mill is a rusted wheel that slows and stops; the insurer is the
mainspring barrel; the float is the blued spring inside it winding tighter; every business he buys is a new brass wheel dropped into
the train and set turning, until the whole movement runs and the balance beats."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.35, "AgX - Medium High Contrast"
POS = {'barrel': ((1.0, -1.0), 5.0), 'pin': ((-4.42, 3.55), 2.2), 'mill': ((-9.17, 6.29), 3.4), 'sees': ((-5.37, -5.46), 2.9), 'b0': ((2.3, 6.37), 2.6), 'b1': ((6.01, 8.51), 1.8),
       'b2': ((9.75, 7.15), 2.3), 'b3': ((10.75, 3.4), 1.7), 'b4': ((9.46, -0.15), 2.2), 'b5': ((10.13, -3.97), 1.8), 'b6': ((4.64, -7.3), 2.4), 'b7': ((-7.0, -9.95), 2.0),
       'i0': ((-0.24, 10.77), 2.6), 'i1': ((-10.61, -3.55), 2.8), 'i2': ((14.68, 1.97), 2.6), 'bal': ((6.31, -11.89), 2.6)}
TOP = .8  # the plate's face


def gear(R, n, th, spokes=5):
    """A wheel: a toothed rim, spokes and a hub, lying on z = 0."""
    d = min(.24, 2.6 * R / n); ri = R - max(.3, R * .17); p = TAU / n; A = []
    for i in range(n):
        a = i * p; A += [(R - d, a), (R, a + .17 * p), (R, a + .43 * p), (R - d, a + .6 * p)]
    k = len(A); o_ = [(r * math.cos(a), r * math.sin(a)) for r, a in A]; in_ = [(ri * math.cos(a), ri * math.sin(a)) for _, a in A]
    v = [(x, y, th) for x, y in o_] + [(x, y, th) for x, y in in_] + [(x, y, 0) for x, y in o_] + [(x, y, 0) for x, y in in_]; f = []
    for i in range(k):
        j = (i + 1) % k; f += [(i, j, k + j, k + i), (2 * k + i, 3 * k + i, 3 * k + j, 2 * k + j), (i, 2 * k + i, 2 * k + j, j), (k + i, k + j, 3 * k + j, 3 * k + i)]
    parts = [(mesh(v, f), (0, 0, 0)), (rod(max(.32, R * .24), th * 1.5, .05), (0, 0, 0)), (rod(.13, th * 3.2, .03, 16), (0, 0, 0))]
    parts += [(box(ri, max(.18, R * .085), th * .72, .03), Matrix.Rotation(TAU * s / spokes, 4, "Z") @ Matrix.Translation((ri / 2, 0, 0))) for s in range(spokes if R > 1.4 else 0)]
    return join(*parts)


def ring(R, w, th, n=96):
    return lathe([(R - w, 0), (R, 0), (R, th), (R - w, th), (R - w, 0)], n)


def build(clip):
    P = Buffett(clip); world("b9c0c8", .35)
    area(2.6e5, "fff3e2", 34, 34, (-32, -34, 52), (0, 0, 0)); area(7e4, "e2ebff", 40, 8, (40, -6, 22), (0, 0, 0)); area(9e4, "ffffff", 46, 6, (0, 44, 26), (0, 0, 0))
    area(4e4, "ffffff", 60, 4, (-44, 10, 14), (0, 0, 0))  # long strips that run along the polished edges

    m, nd, l = nodes("plate"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("a3a8ae"); p.inputs["Metallic"].default_value = 1.; p.inputs["Roughness"].default_value = .34
    tc, vo, mul, sn, bp = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeTexVoronoi"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeBump")  # perlage: overlapping rings of graining
    vo.inputs["Scale"].default_value = 1.3; vo.inputs["Randomness"].default_value = .25; l.new(tc.outputs["Object"], vo.inputs["Vector"]); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 60.; l.new(vo.outputs["Distance"], mul.inputs[0])
    sn.operation = "SINE"; l.new(mul.outputs[0], sn.inputs[0]); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .02; l.new(sn.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
    add(rod(19, TOP, .12, 160), m, None, (0, 0, 0), smooth=True)
    add(mesh([(-300, -300, -.01), (300, -300, -.01), (300, 300, -.01), (-300, 300, -.01)], [(0, 1, 2, 3)]), solid("mat", "2c3a40", .95, bump=(4, .2)))
    add(ring(19.6, .9, 1.4, 200), solid("case", "d8dbe0", .12, metal=1.), None, (0, 0, -.2), smooth=True)

    brass = solid("brass", "e0aa52", .2, metal=1., bump=(30, .04)); gilt = solid("gilt", "e9bd6a", .26, metal=1.); rust = solid("rust", "5a2c16", .93, bump=(14, 1.)); steel = solid("steel", "d6d9de", .08, metal=1.)
    blue, ruby = solid("blued", "2347a8", .16, metal=1.), solid("ruby", "b0001c", .04, coat=1.)
    m, nd, l = nodes("stripes"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("e9bd6a"); p.inputs["Metallic"].default_value = 1.; p.inputs["Roughness"].default_value = .22
    wv, bp = nd.new("ShaderNodeTexWave"), nd.new("ShaderNodeBump"); wv.inputs["Scale"].default_value = .35; wv.inputs["Distortion"].default_value = 0.; bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .03
    l.new(nd.new("ShaderNodeTexCoord").outputs["Object"], wv.inputs["Vector"]); l.new(wv.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"]); cotes = m  # Geneva stripes on the bridges

    def jewel(x, y, z):
        add(ring(.42, .2, .12, 32), gilt, None, (x, y, z)); add(ball(.25, (1, 1, .55), 24), ruby, None, (x, y, z + .1), smooth=True)

    def screw(x, y, z):
        add(rod(.5, .3, .08), blue, None, (x, y, z), smooth=True); add(box(.9, .1, .08, 0), steel, None, (x, y, z + .26), (0, 0, random.random() * 3))

    W = {}  # name: (pivot, wheel, its seat height)
    for name, ((x, y), R) in POS.items():
        if name in ("barrel", "bal"):
            continue
        n = max(24, int(R * 22)); piv = empty(None, (x, y, TOP + .15)); g = add(gear(R, n, .38 if R > 2 else .5), rust if name == "mill" else brass, piv, smooth=True, sharp=40)
        jewel(x, y, TOP); W[name] = (piv, g)
    bx, by = POS["barrel"][0]; bar = empty(None, (bx, by, TOP + .1))
    add(gear(5.15, 120, .34, 0), brass, bar, smooth=True, sharp=40); add(lathe([(0, .3), (4.9, .3), (4.9, 1.9), (4.62, 1.9), (4.62, .42), (0, .42)], 128), brass, bar, smooth=True, sharp=40)
    add(rod(1.0, 2.0, .06), steel, bar, smooth=True); add(rod(.3, 2.3, .04, 16), steel, bar, smooth=True)
    cu = bpy.data.curves.new("spring", "CURVE"); cu.dimensions, cu.extrude, cu.bevel_depth, cu.fill_mode = "2D", .62, .045, "NONE"; sp = cu.splines.new("POLY"); sp.points.add(899)
    spring = bpy.data.objects.new("spring", cu); bpy.context.scene.collection.objects.link(spring); cu.materials.append(blue); spring.location = (bx, by, TOP + 1.12)
    bal = empty(None, (*POS["bal"][0], TOP + 1.3)); add(ring(2.5, .32, .42), gilt, bal, smooth=True)
    for s in range(3):
        add(box(2.3, .24, .2, .03), gilt, bal, (math.cos(TAU * s / 3) * 1.15, math.sin(TAU * s / 3) * 1.15, .1), (0, 0, TAU * s / 3))
    for s in range(14):
        add(ball(.16, u=12), gilt, bal, (math.cos(TAU * s / 14) * 2.62, math.sin(TAU * s / 14) * 2.62, .21), smooth=True)
    bc = bpy.data.curves.new("hair", "CURVE"); bc.dimensions, bc.extrude, bc.bevel_depth, bc.fill_mode = "2D", .12, .02, "NONE"; hs = bc.splines.new("POLY"); hs.points.add(299)
    for i, q in enumerate(hs.points):
        a = i / 299 * 9 * TAU; r = .35 + 1.5 * i / 299; q.co = (r * math.cos(a), r * math.sin(a), 0, 1)
    hair = bpy.data.objects.new("hair", bc); bpy.context.scene.collection.objects.link(hair); bc.materials.append(blue); hair.location = (*POS["bal"][0], TOP + 1.05)

    def bridge(pts, w, z, end_screws=True):
        parts = [(rod(w, .7, .1, 48), (x, y, 0)) for x, y in pts]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1); parts.append((box(L, w * 1.6, .7, .1), Matrix.Translation(((x1 + x2) / 2, (y1 + y2) / 2, 0)) @ Matrix.Rotation(math.atan2(y2 - y1, x2 - x1), 4, "Z")))
        add(join(*parts), cotes, None, (0, 0, z), smooth=True, sharp=40)
        for x, y in pts:
            jewel(x, y, z + .7)
        if end_screws:
            for (x, y), (x2, y2) in ((pts[0], pts[1]), (pts[-1], pts[-2])):
                d = Vector((x - x2, y - y2)).normalized(); screw(x + d.x * w * .9, y + d.y * w * .9, z + .7)
    bridge([(8.6, -15.2), POS["bal"][0]], 1.0, TOP + 2.0)
    for a in range(10):
        screw(17.6 * math.cos(TAU * a / 10 + .2), 17.6 * math.sin(TAU * a / 10 + .2), TOP)

    shots = [("h", (5, -21, 21), (1.5, 1.5, 0), 34), ("m1", (-6.5, -1.2, 5.2), (POS["mill"][0][0], POS["mill"][0][1], 1.4), 60), ("m2", (-.5, -4.5, 8.5), (-6.4, 4.8, 1.2), 45),
             ("m3", (7, -10.5, 9.5), (1, -1, 1.2), 48), ("m4", (2.5, -6.5, 12.5), (1, -1, .9), 48), ("m5", (-3.5, -9, 9.5), (1, -1, 1.2), 44),
             ("m6", (-1.4, -13.5, 6.5), (-5.4, -5.5, 1.2), 55), ("m7", (17, -11, 17), (6.5, 3.5, 0), 34), ("m8", (-15, -14, 19), (0, 2.5, 0), 32),
             ("m9", (3.5, -12.5, 14), (1, -1, .8), 40), ("m10", (3, -25, 25), (1.5, 1, 0), 32), ("z", (0, -29, 29), (1.5, .5, 0), 32)]
    order = ["pin"] + [f"b{k}" for k in range(P.BIZ)]

    def pose(t):
        bought, dying = P.mill(t); s, back = P.sees(t)
        k = {"mill": bought, "pin": P.cash(t)[0], "sees": s} | {f"b{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"i{j}": P.ins2(t, j) for j in range(P.INS2)}
        for name, (piv, g) in W.items():
            here = k[name]; R = POS[name][1]; run = (1 - dying) * .35 if name == "mill" else here
            piv.location.z = TOP + .15 + 7 * (1 - out(here)); g.hide_render = here < .01
            piv.rotation_euler.z = (1 if (name in order and order.index(name) % 2) else -1) * (t * 1.6 / R) * (run if name != "mill" else 1) - (dying * 2. if name == "mill" else 0)
        b = P.ins(t); bar.location.z = TOP + .1 + 7 * (1 - out(b)); bar.rotation_euler.z = -t * .12
        for c in bar.children:
            c.hide_render = b < .01
        w = P.float(t); spring.hide_render = b < .01; spring.location.z = bar.location.z + 1.02; pw = lerp(.4, 2.8, w)
        for i, q in enumerate(sp.points):
            u = i / 899; a = u * 11 * TAU - t * .12; r = 1.05 + 3.5 * u ** pw; q.co = (r * math.cos(a), r * math.sin(a), 0, 1)
        live = P.town(t); bal.rotation_euler.z = math.sin(t * TAU * 2.5) * (.4 + 2. * live); hair.rotation_euler.z = bal.rotation_euler.z * .5
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 1.4 if lens > 40 else 4.)
    return pose
