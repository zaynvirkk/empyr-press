"""Berkshire on a relief map at night: a dying mill on the east coast, an insurer on the plains, a candy shop in the
far west. The money is gold coins and lit routes; the float is a lake of light at the insurer's door that keeps growing, and at
the end the whole map is lit."""
from stage import *

EXPOSURE, GRADE = .95, "AgX - Punchy"
rng = np.random.default_rng(7)
MILL, HOME, SEES, LAKE, PLAIN = (44., 8.), (0., 2.5), (-44., -8.), (0., -6.), 1.65
INS = [(22., 20.), (-16., 24.), (24., -24.)]
BIZ = [(-30., 30.), (12., 34.), (34., -6.), (-8., -30.), (30., 30.), (-34., -26.), (16., -13.), (-20., 8.), (40., -30.), (-4., 42.), (48., 24.), (-38., 14.)]
BASINS = [(LAKE, 6.)] + [(c, 3.6) for c in INS]


def coast(x, y):
    """How far inside the land a point is (negative: sea), with a sea east and west."""
    return np.minimum(58 - x + 3 * np.sin(y * .13) + 2 * np.sin(y * .37 + 1), x + 58 + 3 * np.sin(y * .11 + 2) + 2 * np.sin(y * .29)) + .8 * np.sin(x * .6 + np.sin(y * .5)) * np.cos(y * .5)


def height(x, y):
    d, r = coast(x, y), 0
    for f, a, p in ((.055, 1., .3), (.11, .55, 1.7), (.23, .28, 4.1), (.47, .13, 2.2), (.95, .06, 5.5)):
        u = np.sin(x * f + 1.7 * np.sin(y * f * .8 + p)) * np.cos(y * f * 1.1 + 1.3 * np.sin(x * f * .7 - p)); r = r + a * (1 - np.abs(u) * 1.5)
    up = (1 - np.exp(-np.clip(d, 0, None) / 5)) * (1.4 + 2.6 * np.clip(r, -.2, None)) + 7.5 * np.exp(-((x + 24 + 3 * np.sin(y * .1)) / 5) ** 2) * (1 + .35 * np.sin(y * .3))
    d2 = lambda c: (x - c[0]) ** 2 + (y - c[1]) ** 2
    for c, w in [(MILL, 10), (HOME, 16), (SEES, 8)] + [(c, 4.5) for c in BIZ]:  # flat ground where things stand
        f = np.exp(-(d2(c) / (w * w)) ** 2); up = up * (1 - f) + PLAIN * f
    for c, R in BASINS:  # a shallow bowl for each lake of light, inside its own flat
        f = np.exp(-(d2(c) / (2.9 * R * R)) ** 2); up = up * (1 - f) + (PLAIN - np.exp(-(d2(c) / (R * R)) ** 2)) * f
    return np.where(d > 0, up, np.maximum(-2.5, d * .6))


zh = lambda x, y: float(height(np.array(x), np.array(y)))


def route(*pts, step=.2):
    """A smooth line through the points: its samples, their distance along it, and the way it points."""
    P, D = np.array(pts, float), []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        D += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / step)), endpoint=False)]
    D = np.array(D + [P[-1]]); g = np.gradient(D, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
    return D, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(D, axis=0).T))]), g


def along(R, u):
    """Points at fractions u of the way along a route."""
    D, L, _ = R; s = np.clip(u, 0, 1) * L[-1]
    return np.stack([np.interp(s, L, D[:, 0]), np.interp(s, L, D[:, 1])], -1)


def build(clip):
    T, t0 = clip.wd, clip.t0; c = lambda i, n: T(i, n); root = empty()
    sc = bpy.context.scene; glare(1.2, 8)

    # ---- land with its contour lines, the sea, the night
    n = 520; X, Y = np.meshgrid(np.linspace(-100, 100, n), np.linspace(-90, 120, n)); Z = height(X, Y); me = bpy.data.meshes.new("land"); me.vertices.add(n * n); me.vertices.foreach_set("co", np.stack([X, Y, Z], 2).ravel()); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4)
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4)); me.polygons.foreach_set("use_smooth", [True] * len(q)); me.update(calc_edges=True)
    m, nd, l = nodes("land"); p = nd["Principled BSDF"]; geo, sep, mul, fr, lt, mx, tx, bp = (nd.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeTexNoise", "ShaderNodeBump")); mul.operation, mul.inputs[1].default_value, fr.operation, lt.operation, lt.inputs[1].default_value = "MULTIPLY", 1.1, "FRACT", "LESS_THAN", .09; mx.data_type = "RGBA"; mx.inputs[6].default_value, mx.inputs[7].default_value = rgb("46546a"), rgb("a9bad2")
    l.new(geo.outputs["Position"], sep.inputs[0]); l.new(sep.outputs[2], mul.inputs[0]); l.new(mul.outputs[0], fr.inputs[0]); l.new(fr.outputs[0], lt.inputs[0]); hi = nd.new("ShaderNodeMath"); hi.operation, hi.inputs[1].default_value = "GREATER_THAN", .45; l.new(sep.outputs[2], hi.inputs[0]); an = nd.new("ShaderNodeMath"); an.operation = "MULTIPLY"; l.new(lt.outputs[0], an.inputs[0]); l.new(hi.outputs[0], an.inputs[1]); l.new(an.outputs[0], mx.inputs["Factor"]); l.new(mx.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .7; tx.inputs["Scale"].default_value = .9; tx.inputs["Detail"].default_value = 8; l.new(geo.outputs["Position"], tx.inputs["Vector"]); l.new(tx.outputs["Fac"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .5; l.new(bp.outputs[0], p.inputs["Normal"]); add(me, m, root)
    add(mesh([(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [(0, 1, 2, 3)]), solid("sea", "08111f", .07, bump=(5, .12)), root)
    moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); sc.collection.objects.link(moon); moon.data.angle = .03; moon.data.color = (.55, .70, 1.); moon.data.energy = 3.0; moon.rotation_euler = Vector((.35, -.45, -1.)).to_track_quat("-Z", "Y").to_euler(); world("0a1222", 1.0)
    gold, lit, warm, brick, cream, stone, red, dark = solid("gold", "e0a83c", .25, 1, glow=2.2), solid("lit", "ffb45a", glow=7.), solid("warm", "ffd9a0", glow=5.), solid("brick", "6e2e22", .8, bump=(4, .4)), solid("cream", "e6dccb", .55), solid("stone", "2a2c33", .6), solid("red", "c8281a", .6), solid("dark", "16181c", .45)
    ring_m, dash_m = solid("ring", "ffe2b0", glow=9.), solid("dash", "ffe2b0", glow=9.)
    lake_m, nd, l = nodes("lake"); p = nd["Principled BSDF"]; tc, tx, ramp = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB")  # molten gold with slow ripples
    tx.inputs["Scale"].default_value, tx.inputs["Detail"].default_value = .35, 6; ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = rgb("6a2400"), rgb("ff9a1a"); ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .38, .62
    l.new(tc.outputs["Object"], tx.inputs["Vector"]); l.new(tx.outputs["Fac"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], p.inputs["Base Color"]); l.new(ramp.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .9; p.inputs["Roughness"].default_value = .12; p.inputs["Coat Weight"].default_value = 1.
    for k in (lit, warm, ring_m, dash_m, lake_m):
        k.cycles.emission_sampling = "NONE"

    # ---- towns: little houses everywhere, their windows lit when the town is ours
    cen = []
    while len(cen) < 64:
        x, y = rng.uniform(-54, 54), rng.uniform(-48, 70)
        if coast(np.array(x), np.array(y)) > 5 and zh(x, y) < 4.5 and min(np.hypot(x - a, y - b) for a, b in [MILL, HOME, SEES, LAKE] + INS + BIZ) > 6 and all(np.hypot(x - a, y - b) > 7 for a, b in cen):
            cen.append((x, y))
    cen = np.array(cen); hx, town = [], []
    for k, (x, y) in enumerate(cen):
        for _ in range(int(rng.integers(8, 20))):
            a, r = rng.uniform(0, TAU), 2.2 * np.sqrt(rng.uniform()); hx.append((x + r * np.cos(a), y + r * np.sin(a))); town.append(k)
    hx, town = np.array(hx), np.array(town); hz = np.array([zh(*p) for p in hx]); NH = len(hx); turn_h = np.c_[np.zeros((NH, 2)), rng.uniform(0, TAU, NH)]
    houses = crowd("houses", [(box(.34, .34, .26, .02), solid("wall", "b9a88c", .8)), (join((lathe([(.27, 0), (0, .2)], 4), Matrix.Translation((0, 0, .26)) @ Matrix.Rotation(math.pi / 4, 4, "Z"))), solid("roof", "5b2a1c", .7))], NH)
    houses(np.c_[hx, hz], turn_h, np.ones(NH)); wins = crowd("windows", [(join((box(.12, .03, .11, 0), (0, -.17, .07)), (box(.12, .03, .11, 0), (.09, .17, .07)), (ball(.09, u=12), (0, 0, .58))), lit)], NH)
    pools = [lamp(0, "ffa450", .8, (x, y, zh(x, y) + 1.6)) for x, y in cen]
    dist = np.hypot(*(cen - HOME).T); rank = rng.uniform(size=len(cen))
    near_biz = [[j for j, b in enumerate(BIZ) if np.hypot(*(q - b)) < 12] for q in cen]

    # ---- the mill, the insurer, the candy shop, the businesses, the other insurers
    zm = zh(*MILL); mill = empty(root, (*MILL, zm)); add(box(4.2, 1.7, 1.4, .03), brick, mill, smooth=True)
    for k in range(5):
        x0 = -2.1 + k * .84; add(mesh([(x0, -.85, 1.4), (x0 + .84, -.85, 1.4), (x0 + .84, -.85, 2.0), (x0, .85, 1.4), (x0 + .84, .85, 1.4), (x0 + .84, .85, 2.0)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), solid("slate", "3a3836", .7), mill)
    add(rod(.2, 3.6, .02), brick, mill, (1.6, .45, 0), smooth=True)
    windows = [add(box(.26, .05, .34, .01), lit, mill, (-1.75 + (k % 8) * .5, -.86, .32 + .58 * (k // 8))) for k in range(16)]
    dying = rng.permutation(16); mill_lamp = lamp(0, "ffb060", .6, (0, -2.0, 1.4), mill)

    def temple(at, s=1.):
        o = empty(root, (*at, zh(*at))); o.scale = (s,) * 3; add(box(5.2, 3.4, .4, .05), cream, o, smooth=True)
        [add(rod(.2, 2.0, .03), cream, o, (-2.0 + .8 * k, -1.25, .4), smooth=True) for k in range(6)]; add(box(4.6, .3, 2.0, .03), solid("inner", "8f8576", .6), o, (0, 1.2, .4)); add(box(5.4, 3.6, .3, .04), cream, o, (0, 0, 2.4), smooth=True)
        add(mesh([(-2.7, -1.8, 2.7), (2.7, -1.8, 2.7), (0, -1.8, 3.6), (-2.7, 1.8, 2.7), (2.7, 1.8, 2.7), (0, 1.8, 3.6)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), cream, o)
        add(box(1.4, .06, 1.4, .01), warm, o, (0, 1.04, .6)); lp = lamp(0, "ffc070", .5, (0, -.4, 1.6), o)
        return o, lp
    home, home_lamp = temple(HOME); others = [temple(at, .6) for at in INS]
    zs = zh(*SEES); shop = empty(root, (*SEES, zs)); add(box(2.4, 1.6, 1.3, .03), cream, shop, smooth=True); add(join((lathe([(1.9, 0), (0, .9)], 4), Matrix.Rotation(math.pi / 4, 4, "Z"))), red, shop, (0, 0, 1.3))
    [add(box(.34, .7, .05, .01), red if k % 2 else cream, shop, (-1.02 + .34 * k, -1.1, .95), (.45, 0, 0)) for k in range(7)]; add(box(1.6, .05, .5, .01), lit, shop, (0, -.81, .2))
    gift = empty(shop, (1.9, -.6, 0)); add(box(.9, .9, .62, .03), cream, gift, smooth=True); add(box(.95, .16, .64, .01), red, gift); add(box(.16, .95, .64, .01), red, gift); shop_lamp = lamp(0, "ffb060", .5, (0, -2.2, 1.6), shop)
    towers = []
    for k, (x, y) in enumerate(BIZ):
        o = empty(root, (x, y, zh(x, y))); h = 1.6 + 1.8 * rng.uniform(); w = rng.uniform(1.0, 1.6); add(box(w, w, h, .04), stone, o, smooth=True)
        for r in range(int(h / .45)):
            add(box(w * .8, .04, .14, 0), lit, o, (0, -w / 2 - .01, .3 + r * .45))
        towers.append((o, lamp(0, "ffb060", .6, (0, -w - 1, h * .7), o)))
    ring = lambda: mesh(*(lambda N: ([(a * math.cos(TAU * k / N), a * math.sin(TAU * k / N), 0) for a in (.9, 1.) for k in range(N)], [(k, (k + 1) % N, N + (k + 1) % N, N + k) for k in range(N)]))(96))
    disc = lambda: mesh([(0, 0, 0)] + [(math.cos(TAU * k / 96), math.sin(TAU * k / 96), 0) for k in range(96)], [(0, k + 1, (k + 1) % 96 + 1) for k in range(96)])
    lakes = [add(disc(), lake_m, root, (cx, cy, PLAIN - .62)) for (cx, cy), _ in BASINS]; lake_lamp = lamp(0, "ffb23e", 3, (LAKE[0], LAKE[1], PLAIN + 2.2))
    mark_at = [(MILL, 3.0), (HOME, 4.0), (SEES, 2.6)] + [(b, 1.6) for b in BIZ] + [(i_, 2.4) for i_ in INS]
    marks = [add(ring(), ring_m, root, (x, y, zh(x, y) + .1)) for (x, y), _ in mark_at]

    # ---- when things happen
    rise_b = [c("m7", 5) - .1] + [c("m7", 8) - .2 + .14 * k for k in range(len(BIZ) - 1)]
    rise_i = [c("m8", 1) - .25 + .22 * k for k in range(3)]
    mark_t = [c("h", 2), c("m3", 5), c("m6", 1)] + rise_b + rise_i

    # ---- the routes, drawn as lit dashes as far as each has got
    R1 = route((MILL[0] - 2, MILL[1] - 2), (32, 12), (18, 2), (3, 0.5))
    R2 = route((HOME[0] - 3, HOME[1] - 2), (-12, -2), (-24, -5), (-34, -9), (SEES[0] + 2, SEES[1] - 1.5))
    RB = [route(HOME, ((HOME[0] + b[0]) / 2 + .15 * (b[1] - HOME[1]), (HOME[1] + b[1]) / 2 - .15 * (b[0] - HOME[0])), b) for b in BIZ]
    RI = [route(i_, ((LAKE[0] + i_[0]) / 2 + .12 * (i_[1] - LAKE[1]), (LAKE[1] + i_[1]) / 2), LAKE) for i_ in INS]
    routes = [(R1, c("m3", 2), c("m3", 5) + .4), (R2, c("m6", 1) - .2, c("m6", 2) + .4)] + [(R, a, a + .6) for R, a in zip(RB, rise_b)] + [(R, a + .2, a + .9) for R, a in zip(RI, rise_i)]
    dash_pts = []
    for R, a, b in routes:
        s = np.arange(.5, R[1][-1] - .5, 1.1); pts = np.stack([np.interp(s, R[1], R[0][:, 0]), np.interp(s, R[1], R[0][:, 1])], -1); g = np.stack([np.interp(s, R[1], R[2][:, 0]), np.interp(s, R[1], R[2][:, 1])], -1)
        dash_pts.append((np.c_[pts, [zh(*q) + .09 for q in pts]], np.arctan2(g[:, 1], g[:, 0]), s / R[1][-1], a, b))
    dashes = crowd("dashes", [(box(.7, .18, .05, .02), dash_m)], sum(len(d[0]) for d in dash_pts))
    D_xyz, D_turn = np.concatenate([d[0] for d in dash_pts]), np.c_[np.zeros((sum(len(d[0]) for d in dash_pts), 2)), np.concatenate([d[1] for d in dash_pts])]

    # ---- the money: coins in flight, each with a start, an end, a launch time and how long it flies
    flights = []  # (src xyz, dst xyz, launch, duration, arc, size, stay-until or None, path or None)

    def fly(src, dst, a, b, n, dur, arc, size=1., stay=None, path=None):
        src, dst = np.broadcast_to(np.asarray(src, float), (n, 3)), np.broadcast_to(np.asarray(dst, float), (n, 3)); go = a + (b - a) * np.sort(rng.uniform(size=n)) if n > 1 else np.array([a])
        flights.append((src, dst, go, np.full(n, dur), arc, size, stay, path)); return go
    p3 = lambda xy, dz=.3: np.r_[xy, zh(*xy) + dz]
    rnd = lambda xy, r, n: np.array([p3((xy[0] + r * math.sqrt(u) * math.cos(TAU * v), xy[1] + r * math.sqrt(u) * math.sin(TAU * v)), .2) for u, v in rng.uniform(size=(n, 2))])
    on_lake = lambda n, r=2.4: np.c_[rnd(LAKE, r, n)[:, :2], np.full(n, PLAIN - .5)]
    houses_near = lambda d, n: (lambda j: np.c_[hx[j], hz[j] + .3])(rng.choice(np.flatnonzero(dist[town] < d), n))
    pile_at = (MILL[0] - 3.4, MILL[1] - 2.4)
    pile = np.array([p3((pile_at[0] + .35 * (k % 3) - .3, pile_at[1] + .3 * ((k // 3) % 2)), .05 + .07 * (k // 6)) for k in range(24)])
    fly(p3(pile_at, .5), p3((MILL[0] - .5, MILL[1] - .9), 1.2), c("m2", 1) - .7, c("m2", 2) + .2, 10, .55, 1.6)                 # pouring money in, then stopping
    go_r1 = c("m3", 2) + np.sort(rng.uniform(size=24)) * 1.0
    fly(p3((MILL[0] - .4, MILL[1] - .8), 1.0), pile, c("m2", 9) - .1, c("m2", 11) + .3, 24, .6, 1.4, stay=go_r1)              # taking its cash
    flights.append((pile, np.broadcast_to(p3(HOME, 1.0), (24, 3)), go_r1, np.full(24, 2.4), 2.0, 2.2, None, (R1, False)))                     # the cash goes west
    fly(houses_near(30, 110), on_lake(110), c("m4", 2) - .2, c("m4", 3) + .5, 110, 1.0, 3.0, 2.0)                                 # customers pay today
    fly(on_lake(16), houses_near(30, 16), c("m4", 5), t0("m5") - .1, 16, 1.4, 3.0, 2.0)                                    # claims, years later
    fly(on_lake(30), np.array([p3((LAKE[0] + 11 * math.cos(a), LAKE[1] + 11 * math.sin(a)), .3) for a in rng.uniform(0, TAU, 30)]), c("m5", 14) - .1, c("m5", 15) + .5, 30, .8, 2.6, 1.6)
    flights.append((np.broadcast_to(p3(HOME, 1.), (25, 3)), np.broadcast_to(p3(SEES, 1.), (25, 3)), c("m6", 4) - .2 + np.sort(rng.uniform(size=25)) * .8, np.full(25, 1.8), 2.0, 3.0, None, (R2, False)))
    back = c("m6", 14) + np.sort(rng.uniform(size=130)) * (t0("m8") - c("m6", 14)); flights.append((np.broadcast_to(p3(SEES, 1.), (130, 3)), np.broadcast_to(p3(HOME, 1.), (130, 3)), back, np.full(130, 1.8), 2.0, 3.0, None, (R2, True)))
    for b, a in zip(BIZ, rise_b):
        fly(p3(HOME, 1.), p3(b, 1.), a, a + 1.6, 14, 1.1, 5., 3.0)
    for i_, a in zip(INS, rise_i):
        fly(rnd(i_, 1.4, 40), on_lake(40), c("m8", 5) - .2, t0("m9") - .3, 40, 1.4, 5., 3.0)
    fly(houses_near(80, 200), on_lake(200, 4), t0("m9") + .1, t0("m10") - .3, 200, 1.1, 3.5, 2.2)
    fly(houses_near(80, 240), on_lake(240, 4), t0("z") + .1, clip.card + 2, 240, 1.3, 4., 3.0)
    ends = BIZ + INS + [SEES]; outs = np.array([p3(ends[k % len(ends)], 1.) for k in range(240)])
    fly(on_lake(240, 4), outs, c("z", 6), clip.card + 2, 240, 1.3, 4., 3.0)
    NC = sum(len(f[2]) for f in flights); coins = crowd("coins", [(lathe([(0, 0), (.2, 0), (.22, .02), (.22, .05), (.2, .07), (0, .07)], 24), gold)], NC); tilt = rng.uniform(-.6, .6, (NC, 3))

    def money(t):
        xyz, size_, spin = [], [], []
        for src, dst, go, dur, arc, s, stay, path in flights:
            k = (t - go) / dur; f = io(np.clip(k, 0, 1)); fl = (k > 0) & (k < 1)
            if path is None:
                p = src + (dst - src) * f[:, None]
            else:
                R, rev = path; xy = along(R, 1 - f if rev else f); p = np.c_[xy, [zh(*q) + .6 for q in xy]]
            p = p + np.c_[np.zeros((len(go), 2)), arc * np.sin(np.pi * np.clip(k, 0, 1))]
            vis = fl | ((k >= 1) & (t < stay) if stay is not None else False)
            if stay is not None:
                p = np.where((k >= 1)[:, None], dst, p)
            xyz.append(p); size_.append(vis * s); spin.append(fl)
        sp = np.concatenate(spin)[:, None]; return np.concatenate(xyz), tilt * (1 + 6 * t * sp) + sp * np.c_[np.full(NC, 1.2), np.zeros((NC, 2))], np.concatenate(size_)

    # ---- the camera: one unbroken flight, easing from one place to the next
    o3 = lambda xy, dx, dy, z: (xy[0] + dx, xy[1] + dy, z)
    keys = [(0, o3(MILL, -3.4, -8.6, 5.4), o3(MILL, -.2, .4, 2.6), 30), (c("h", 7) - .1, o3(MILL, -2.8, -7.6, 5.0), o3(MILL, -.2, .4, 2.4), 30),
            (c("h", 13) - .2, (4, -74, 64), (0, 10, 0), 24), (t0("m1") - .3, (2, -72, 62), (0, 10, 0), 24),
            (t0("m1") + 1.4, o3(MILL, 3.0, -7.4, 3.8), o3(MILL, -.6, .4, 2.2), 34), (t0("m2") - .2, o3(MILL, 2.4, -6.4, 3.4), o3(MILL, -.6, .4, 2.1), 34),
            (t0("m2") + .8, o3(MILL, -6.0, -8.0, 4.6), o3(MILL, -1.8, -.8, 2.0), 32), (t0("m3") - .2, o3(MILL, -5.6, -7.4, 4.3), o3(MILL, -1.8, -.8, 2.0), 32),
            (t0("m3") + 1.6, (34, -36, 30), (26, 6, 0), 30), (t0("m4") - .2, (12, -34, 26), (6, 2, 0), 30),
            (t0("m4") + .9, (0, -36, 24), (0, 2, 0), 30), (t0("m5") - .2, (-1, -34, 22), (0, 1, 0), 30),
            (t0("m5") + .9, (6, -18, 6.4), (0, -2.6, 1.4), 32), (t0("m6") - .2, (5, -16.6, 5.8), (0, -2.6, 1.4), 32),
            (t0("m6") + 1.0, (-42, -19.5, 7.5), (-43.4, -7.6, 1.6), 30), (c("m6", 9), (-40, -22, 9.5), (-41, -7, 1.4), 30), (t0("m7") - .2, (-16, -44, 32), (-20, -2, 0), 30),
            (t0("m7") + .9, (2, -64, 60), (0, 6, 0), 26), (t0("m8") - .2, (4, -62, 58), (0, 6, 0), 26),
            (t0("m8") + .9, (18, -54, 44), (4, 2, 0), 28), (t0("m9") - .2, (16, -50, 40), (3, 1, 0), 28),
            (t0("m9") + 1.1, (4.5, -17.5, 5.2), (0, -5, 1.6), 30), (t0("m10") - .2, (3.8, -16.5, 4.9), (0, -5, 1.6), 30),
            (t0("m10") + 1.8, (4, -74, 64), (0, 10, 0), 24), (t0("z") - .2, (2, -72, 62), (0, 10, 0), 24)]
    keys += [(t0("z") + 1.4 + k * .5, (20 * math.sin(-.3 + .07 * k), -20 * math.cos(-.3 + .07 * k) + LAKE[1], 13 - .2 * k), (0, -3, .6), 28) for k in range(16)]

    def camera(t):
        i = max(j for j, k in enumerate(keys) if k[0] <= t) if t >= keys[0][0] else 0
        if i == len(keys) - 1:
            a = b = keys[i]; k = 0
        else:
            a, b = keys[i], keys[i + 1]; k = io(seg(t, a[0], b[0])) if i < 25 else seg(t, a[0], b[0])
        loc, at = mix(a[1], b[1], k), mix(a[2], b[2], k); loc = (loc[0], loc[1], max(loc[2], zh(loc[0], loc[1]) + 2.4)); shoot(loc, at, lerp(a[3], b[3], k), cl(math.dist(loc, at) / 3.5, 3, 40), at)

    def pose(t):
        camera(t)
        # the towns
        on = np.zeros(len(cen), bool); sweep = lambda a, span: t >= a + span * dist / 75
        on |= sweep(c("h", 8), 1.2) & (t < t0("m1") - .1); on |= (dist < 30) & (t >= c("m4", 1) + .5 * rank); on |= sweep(t0("m10") + .6, 2.2)
        for k in range(len(cen)):
            on[k] |= any(t >= rise_b[j] + .4 for j in near_biz[k])
        wins(np.c_[hx, hz], turn_h, on[town].astype(float)); [setattr(o.data, "energy", 320. * on[k]) for k, o in enumerate(pools)]
        # the mill: it is dying, and then it is losing money fast
        left = 9 - int(np.clip((t - c("m1", 11) + .1) / .12, 0, 7)); [show(w_, dying[k] < left) for k, w_ in enumerate(windows)]; mill_lamp.data.energy = 30 * left
        home_lamp.data.energy = 600 * seg(t, c("m3", 5) - .1, c("m3", 5) + .4); shop_lamp.data.energy = 300 * seg(t, c("m6", 1), c("m6", 1) + .4)
        for (o, lp), a in zip(towers, rise_b):
            k = out(seg(t, a, a + .5)); show(o, k > .01); o.scale = (1, 1, max(k, .01)); lp.data.energy = 200 * k
        for (o, lp), a in zip(others, rise_i):
            k = out(seg(t, a, a + .6)); show(o, k > .01); o.scale = (.6, .6, .6 * max(k, .01)); lp.data.energy = 220 * k
        for o, ((x, y), s), a in zip(marks, mark_at, mark_t):
            k = out(seg(t, a - .05, a + .35)); o.scale = (s * k,) * 3; show(o, k > .01)
        lw = [.0 if t < c("m5", 4) else .30 + .28 * io(seg(t, c("m5", 4), c("m5", 9) + .3)) + .14 * io(seg(t, c("m8", 3) - .2, c("m8", 4) + .4)) + .13 * io(seg(t, c("m9", 3), c("m9", 6)))]
        lw += [.0 if t < a + .6 else .4 + .38 * io(seg(t, c("m8", 3) - .2, c("m8", 4) + .5)) + .07 * io(seg(t, c("m9", 3), c("m9", 6))) for a in rise_i]
        for o, ((_, R), w) in zip(lakes, zip(BASINS, lw)):
            o.scale = (R * w,) * 3; show(o, w > .01)
        lake_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .9 + 1.0 * seg(t, c("m9", 5) - .2, c("m9", 6)); lake_lamp.data.energy = 900 * (lw[0] > 0) * (1 + seg(t, c("m9", 5) - .2, c("m9", 6)))
        dashes(D_xyz, D_turn, np.concatenate([(u <= seg(t, a, b)) * (t >= a) for _, _, u, a, b in dash_pts]).astype(float))
        coins(*money(t))
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    return pose
