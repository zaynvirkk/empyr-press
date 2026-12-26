"""Berkshire as a money machine on a white studio floor, cut open like an explainer model. Cash pours into a dying mill until he
stops it and pipes its cash out instead; the insurer is a glass tank; customers' premiums fall in from above while claims only
trickle out below, so the notes pile up inside (the float); glass tubes carry them to each business he buys, and See's sends its
profits back up into the tank."""
from goods import note, shelf
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.6, "AgX - High Contrast"
TX, TW, TD, TH = 0., 5., 3.2, 8.4    # the tank: centre x, width, depth, height above its plinth
PL = 1.1                              # plinth height
MILL = -10.
PED = [(9., -2.)] + [(9. + 4.2 * (k % 2), 2.2 + 3.6 * (k // 2) + 1.8 * (k % 2)) for k in range(8)]


def glass(name="glass", rough=.02):
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; p.inputs["Transmission Weight"].default_value = 1.; p.inputs["Roughness"].default_value = rough; p.inputs["IOR"].default_value = 1.45
    lp, mx, tr = nd.new("ShaderNodeLightPath"), nd.new("ShaderNodeMixShader"), nd.new("ShaderNodeBsdfTransparent")  # shadows pass through, so what is inside stays lit
    l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); l.new(p.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nd["Material Output"].inputs["Surface"])
    return m


def path(pts):
    """A polyline: returns at(u) -> (point, heading) for u in 0..1 along its length."""
    P = [Vector(p) for p in pts]; L = [0.] + list(np.cumsum([(b - a).length for a, b in zip(P, P[1:])])); T = L[-1]

    def at(u):
        d = cl(u) * T; i = min(len(P) - 2, max(k for k in range(len(P) - 1) if L[k] <= d)); k = (d - L[i]) / max(1e-6, L[i + 1] - L[i])
        return P[i].lerp(P[i + 1], k), (P[i + 1] - P[i]).normalized()
    return at, T


def build(clip):
    P = Buffett(clip); world("f3eee6", .55); rnd = np.random.default_rng(7)
    area(1.6e5, "fff6ea", 30, 30, (-22, -26, 34), (0, 2, 3)); area(5e4, "eef3ff", 34, 14, (30, -14, 16), (2, 4, 3)); area(7e4, "ffffff", 40, 40, (0, 6, 40), (0, 6, 0))
    prof = [(y, 0.) for y in np.linspace(-80, 0, 20)] + [(9 * math.sin(a), 9 - 9 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)[1:]] + [(9., z) for z in np.linspace(12, 90, 8)]
    v = [(x, y + 30, z) for x in (-90, 90) for y, z in prof]; n = len(prof)
    add(mesh(v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]), solid("cyc", "e4ddd1", .8), smooth=True)  # the white sweep
    bill = note(); bil = sheet(.9, .4, up=False); glassm, steel, copper = glass(), solid("steel", "c9ccd1", .18, metal=1.), solid("copper", "d98c5f", .22, metal=1.)

    # the mill: a cast-iron loom with a roll of cloth, a hopper the money pours into
    iron, cloth, wood = solid("iron", "37463d", .45, coat=.3), solid("cloth", "efe6d2", .85, bump=(40, .15)), solid("wood", "8a5a33", .6, bump=(8, .2))
    mill = empty(None, (MILL, 0, 0))
    for sx in (-1.9, 1.9):
        add(box(.32, 3.2, 3.6, .05), iron, mill, (sx, 0, 0))
    roll = add(rod(.95, 3.6, .05), cloth, mill, (-1.8, -.5, 2.3), (0, math.pi / 2, 0), smooth=True)
    for y, z in ((.9, 2.9), (-.9, 1.1)):
        add(rod(.28, 3.9, .03), wood, mill, (-1.95, y, z), (0, math.pi / 2, 0), smooth=True)
    add(box(3.5, 2.6, .12, .02), cloth, mill, (0, .1, 2.02), (math.radians(-8), 0, 0))
    hop = add(lathe([(.5, 0), (.6, .05), (1.5, 1.6), (1.4, 1.6), (.45, .05)], 48), steel, mill, (0, .4, 3.6), smooth=True)

    # the tank, its plinth, the funnels and pipes
    add(box(TW + 1.4, TD + 1.4, PL, .06), steel, None, (TX, 0, 0)); tank = empty(None, (TX, 0, PL))
    for (w, d, x, y) in ((TW, .12, 0, -TD / 2), (TW, .12, 0, TD / 2), (.12, TD, -TW / 2, 0), (.12, TD, TW / 2, 0)):
        add(box(w, d, TH, .01), glassm, tank, (x, y, 0))
    for x in (-TW / 2, TW / 2):
        for y in (-TD / 2, TD / 2):
            add(box(.22, .22, TH, .03), steel, tank, (x, y, 0))
    rim = add(box(TW + .3, TD + .3, .25, .04, corner=None), steel, tank, (0, 0, TH)); rim.scale = (1, 1, 1)
    cash = crowd("pile", [(bil, bill)], 9000); z = np.sort(rnd.uniform(0, 1, 9000)); pile = np.c_[rnd.uniform(-TW / 2 + .5, TW / 2 - .5, 9000), rnd.uniform(-TD / 2 + .35, TD / 2 - .35, 9000), z]
    tilt = np.c_[rnd.normal(0, .35, 9000), rnd.normal(0, .35, 9000), rnd.uniform(0, TAU, 9000)]

    tubes = {"cash": [(MILL + 2.2, 0, 2.2), (TX - TW / 2 - .6, 0, 2.2), (TX - TW / 2 - .6, 0, PL + 1.0), (TX - TW / 2 + .4, 0, PL + 1.0)],
             "claim": [(TX + TW / 2 - .4, -.6, PL + .5), (TX + TW / 2 + 1.6, -.6, PL + .5), (TX + TW / 2 + 1.6, -.6, .5)],
             "inv": [(TX + TW / 2 - .3, .2, PL + 5.2), (PED[0][0] - .2, .2, PL + 5.2), (PED[0][0] - .2, PED[-1][1] + 1.5, PL + 5.2)],
             "back": [(PED[0][0], PED[0][1] - .6, 2.4), (PED[0][0], PED[0][1] - .6, PL + TH + 2.6), (TX + 1.4, PED[0][1] - .6, PL + TH + 2.6), (TX + 1.4, -.6, PL + TH + 1.4)]}
    tubes |= {f"b{k}": [(PED[0][0] - .2, py, PL + 5.2), (px, py, PL + 5.2), (px, py, 2.6)] for k, (px, py) in enumerate(PED[1:])}
    tubes |= {f"in{j}": [(TX - 1.5 + j * 1.2, .3 * (j - 1), 30), (TX - 1.5 + j * 1.2, .3 * (j - 1), PL + TH + 2.)] for j in range(4)}
    tubes["pour"] = [(MILL, .4, 30), (MILL, .4, 4.2)]
    TU, FLOW = {}, {}
    for name, pts in tubes.items():
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .34, 6; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for q, p_ in zip(sp.points, pts):
            q.co = (*p_, 1)
        o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(glassm); o.hide_render = name.startswith("in") or name == "pour"
        TU[name] = (cu, o); FLOW[name] = (path(pts), crowd(f"f_{name}", [(bil, bill)], 60))
    for j in range(4):
        add(lathe([(.35, 0), (.42, .05), (1.4, 1.5), (1.3, 1.5), (.3, .05)], 48), steel, None, (TX - 1.5 + j * 1.2, .3 * (j - 1), PL + TH + 1.9), smooth=True).name = f"funnel{j}"
    funnels = [o for o in bpy.data.objects if o.name.startswith("funnel")]
    tray = add(box(2.4, 1.8, .4, .06), steel, None, (TX + TW / 2 + 1.6, -.6, 0)); dish = crowd("claims", [(bil, bill)], 40)
    DX = (np.c_[TX + TW / 2 + 1.6 + rnd.uniform(-.8, .8, 40), -.6 + rnd.uniform(-.5, .5, 40), .42 + np.arange(40) * .01], np.c_[np.zeros(40), np.zeros(40), rnd.uniform(0, TAU, 40)])

    # what he buys: each on a white pedestal
    goods = shelf(steel)
    peds = []
    for k, (px, py) in enumerate(PED):
        root = empty(None, (px, py, 0)); add(box(2.6, 2.2, 1.6, .06), solid("ped", "f4f1ea", .5), root)
        g = empty(root, (0, 0, 1.6))
        for me_, m_, loc in goods[k]:
            add(me_, m_, g, loc, smooth=True); g.scale = (1.5, 1.5, 1.5)
        peds.append((root, g))
    label = add(letters("FLOAT", .62, .04), solid("ink", "2a2a2a", .5), None, (TX, -TD / 2 - .71, .22))

    def flow(name, on, rate=.25, n=60, size=1., spin=True):
        (at, T), put = FLOW[name]; xyz, rot = [], []
        for i in range(n):
            u = (i / n + t_[0] * rate * 6 / T) % 1; p_, d = at(u); xyz.append(tuple(p_)); rot.append((math.sin(i * 1.7 + t_[0] * 3) * .8 if spin else 0, math.cos(i * 2.3 + t_[0] * 2) * .5 if spin else 0, math.atan2(d.y, d.x) + i))
        put(xyz, rot, [size * (1. if on else 0.)] * n)
    t_ = [0.]
    shots = [("h", (12.5, -19, 11), (3, 3.5, 4.2), 32), ("m1", (-4, -11.5, 6.5), (MILL, 0, 2.6), 38), ("m2", (-2.5, -13, 5), (-5, 0, 2.4), 34), ("m3", (5.5, -14, 7.5), (TX, 0, 4.8), 34),
             ("m4", (-7, -13, 12), (TX, 0, 8), 30), ("m5", (4.5, -12.5, 6.5), (TX, 0, 4), 38), ("m6", (14, -9.5, 6.5), (PED[0][0], PED[0][1], 2.6), 38), ("m7", (20, -12, 13), (10, 9, 3), 30),
             ("m8", (-11, -19, 15), (TX, 1, 9), 30), ("m9", (6.5, -17, 9), (TX, 0, 7), 32), ("m10", (13, -21, 12.5), (3, 4, 4.5), 32), ("z", (15, -24, 14), (3, 5, 4.5), 32)]

    def pose(t):
        t_[0] = t; bought, dying = P.mill(t); s, back = P.sees(t); b = P.ins(t); cust = P.customers(t); w = P.float(t); more = sum(P.ins2(t, j) for j in range(P.INS2)) / P.INS2
        roll.rotation_euler.x = -t * .8 * (1 - dying); r = lerp(1, .45, dying); roll.scale = (r, r, 1)
        flow("pour", P.on(t, P.c("m1", 1)) > 0 and not P.cash(t)[0] and not P.flash(t), .5, 60, 1.)
        TU["pour"][1].hide_render = True
        grow = 1 + .55 * more; tank.scale = (1, 1, max(.001, out(b)) * grow); tank.hide_render = b < .01
        for c in tank.children:
            c.hide_render = b < .01
        label.hide_render = b < .01
        lvl = (TH * grow - .4) * w * out(b); vis = (pile[:, 2] * TH * 1.55 < lvl).astype(np.float32); cash(np.c_[pile[:, :2], PL + .05 + pile[:, 2] * TH * 1.55], tilt, vis)
        k = {"cash": P.cash(t)[0], "claim": P.on(t, P.c("m4", 6), 1.), "inv": P.invest(t), "back": back} | {f"b{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"in{j}": (cust if j == 0 else P.ins2(t, j - 1)) for j in range(4)}
        for name, on in k.items():
            cu, o = TU[name]
            if not name.startswith("in"):
                cu.bevel_factor_end = on; o.hide_render = on < .01
            flow(name, on > .98, .35 if name.startswith("in") else .25, 60, .9 if name.startswith("in") else .55, name.startswith("in"))
        for j, f in enumerate(funnels):
            f.hide_render = (cust if j == 0 else P.ins2(t, j - 1)) < .01
        tray.hide_render = k["claim"] < .01; dish(*DX, np.ones(40) * (k["claim"] > .01))
        for i, (root, g) in enumerate(peds):
            on = s if i == 0 else P.biz(t, i - 1); root.hide_render = on < .01; g.location.z = 1.6 + 4 * (1 - out(on)); g.rotation_euler.z = .4 * (1 - out(on))
            for c in root.children_recursive:
                c.hide_render = on < .01
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 2.8)
    return pose
