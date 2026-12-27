"""Berkshire as black monoliths standing in fog on a wet plain at night. Each company is a slab; what he owns lights a gold seam
down its face and throws a beam of light up into the fog. The mill's red seam fades as it dies, the float is a pool of gold
light at the insurer's foot, money runs along the ground as lines of light, and at the end the plain is a field of beams."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = .3, "AgX - Punchy"
rng = np.random.default_rng(51)
MILL, INS, POOL, SEES = (130., 120.), (0., 0.), (0., -30.), (-150., -20.)
BIZ = [(-80., 110.), (70., 170.), (150., -40.), (-40., -120.), (-170., 90.), (90., -130.), (-190., -110.), (190., 60.)]
INS2 = [(70., 60.), (-90., 40.), (40., -70.)]


def build(clip):
    P = Buffett(clip); glare(1.3, 7); world("0d1420", 1.2)
    add(mesh([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)]), solid("wet", "08090b", .07, coat=1., bump=(.05, .15)))
    fog, nd, l = nodes("fog"); o_ = nd["Material Output"]; nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .006; vol.inputs["Color"].default_value = rgb("c9c2b8"); vol.inputs["Anisotropy"].default_value = .3; l.new(vol.outputs[0], o_.inputs["Volume"])
    add(box(1400, 1400, 420, 0), fog, None, (0, 0, -10))
    moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); bpy.context.scene.collection.objects.link(moon); moon.data.energy, moon.data.color, moon.data.angle = 2.5, (.62, .72, 1.), .02; moon.rotation_euler = Vector((-.2, -1, -.35)).to_track_quat("-Z", "Y").to_euler()
    slab, seam_m = solid("slab", "0b0b0c", .28, coat=.4), None
    sm, nd, l = nodes("seam"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("111111"); p.inputs["Emission Strength"].default_value = 30.; l.new(nd.new("ShaderNodeObjectInfo").outputs["Color"], p.inputs["Emission Color"]); seam_m = sm; sm.cycles.emission_sampling = "NONE"
    G, Rd = rgb("ffa63a"), rgb("ff3a1e"); live = {}

    def stone(at, h, name=None, w=None):
        w = w or h * .32; d = w * .28; turn = rng.uniform(-.25, .25)
        o = add(box(w, d, h, .05), slab, None, (at[0], at[1], 0), (0, 0, turn))
        if name:
            s = add(box(w * .05, .3, h * .86, 0), seam_m, o, (0, -d / 2 - .1, h * .05)); s.color = (0, 0, 0, 1)
            beam = spot(0, "ffc27a", 5, w * .2, (at[0], at[1], h + .5), (at[0], at[1], h + 100)); live[name] = (s, beam, h)
        return o
    for i in range(170):
        at = (rng.uniform(-330, 330), rng.uniform(-200, 420))
        if min(math.hypot(at[0] - a, at[1] - b) for a, b in [MILL, INS, POOL, SEES] + BIZ + INS2) > 26 and not (abs(at[0]) < 60 and at[1] < -40):
            stone(at, rng.uniform(10, 34) * (1 + .6 * math.exp(-(at[0] ** 2 + at[1] ** 2) / 4e4)), f"t{i}" if rng.uniform() < .5 else None)
    stone(MILL, 18, "mill"); stone(INS, 64, "ins", 20); stone(SEES, 16, "sees")
    for k, at in enumerate(BIZ):
        stone(at, rng.uniform(40, 70), f"b{k}")
    for j, at in enumerate(INS2):
        stone(at, 44, f"i{j}", 14)
    pool_m = solid("pool", "ff9a1a", .1, glow=4.); pool_m.cycles.emission_sampling = "NONE"; pool = add(rod(1, .06, .02, 96), pool_m, None, (*POOL, .02))

    def line(a, b, name):
        cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .35, 2; sp = cu.splines.new("POLY"); n = 40; sp.points.add(n - 1)
        for i in range(n):
            u = i / (n - 1); sp.points[i].co = (lerp(a[0], b[0], u) + 6 * math.sin(u * 7 + a[0]) * math.sin(math.pi * u), lerp(a[1], b[1], u), .3, 1)
        o = bpy.data.objects.new("l", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(solid("linem", "ffb35a", glow=12.)); cu.bevel_factor_end = 0
        return cu
    L = {"cash": line(MILL, INS, "cash"), "sees": line(INS, SEES, "sees"), "back": line(SEES, POOL, "back")} | {f"b{k}": line(POOL, c, "b") for k, c in enumerate(BIZ)} | {f"i{j}": line(c, POOL, "i") for j, c in enumerate(INS2)}
    shots = [("h", (70, -360, 70), (0, 80, 90), 30), ("m1", (165, 50, 14), (MILL[0], MILL[1], 14), 35), ("m2", (110, 30, 14), (60, 60, 10), 35),
             ("m3", (40, -140, 16), (INS[0], INS[1], 50), 32), ("m4", (-40, -120, 22), (INS[0], INS[1], 24), 32), ("m5", (30, -110, 14), (POOL[0], POOL[1], 16), 32),
             ("m6", (-125, -90, 14), (SEES[0], SEES[1], 12), 35), ("m7", (120, -300, 60), (0, 40, 30), 30), ("m8", (-120, -300, 50), (0, 40, 30), 30),
             ("m9", (40, -150, 24), (POOL[0], POOL[1], 40), 30), ("m10", (80, -420, 70), (0, 80, 60), 28), ("z", (0, -520, 120), (0, 100, 60), 28)]

    def pose(t):
        bought, dying = P.mill(t); s = P.sees(t); town = P.town(t)
        k = {"mill": bought * (1 - .85 * dying) if not P.flash(t) else 0., "ins": P.ins(t), "sees": s[0]} | {f"b{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"i{j}": P.ins2(t, j) for j in range(P.INS2)}
        for name, (seam, beam, h) in live.items():
            g = k.get(name, town * float(seam.parent.location.length < 120 + 300 * town))
            c = Rd if name == "mill" else G; seam.color = (c[0] * g, c[1] * g, c[2] * g, 1); beam.data.energy = 1.2e8 * g * (h / 40) ** 2 * (0 if name == "mill" else 1)
        r = 3 + 22 * P.float(t); pool.scale = (r, r, 1)
        L["cash"].bevel_factor_end = P.cash(t)[1]; L["sees"].bevel_factor_end = P.on(t, P.c("m6", 2), 1.4); L["back"].bevel_factor_end = s[1]
        for i in range(P.BIZ):
            L[f"b{i}"].bevel_factor_end = P.on(t, P.c("m7", 2) + i * .35 - .4, 1.)
        for j in range(P.INS2):
            L[f"i{j}"].bevel_factor_end = P.on(t, P.c("m8", j * 2) + .3, 1.)
        loc, at, lens = glide(t, clip, shots, 2., .07); shoot(loc, at, lens, 30)
    return pose
