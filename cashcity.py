"""Berkshire as a city built out of money on black marble: every building is a stack of coins. The town starts as dull pewter;
what he buys turns gold. The mill is a leaning copper stack shedding coins, the insurer a temple whose columns are coin stacks,
the float a spreading floor of loose gold coins at its door, See's a red-and-cream stack, and the businesses gold towers that
rise coin by coin."""
from stage import *

EXPOSURE, GRADE = .4, "AgX - Punchy"
rng = np.random.default_rng(5)
T = .14  # one coin's thickness
MILL, INS, SEES, POOL = (15., 6.), (0., 8.), (-15., -1.), (0., 1.)
BIZ = [(-8., 18.), (9., 19.), (17., -6.), (-5., -9.), (-18., 10.), (5., -14.), (-22., -10.), (22., 16.)]
INS2 = [(13., 26.), (-14., 26.), (24., 4.)]


def build(clip):
    t0, t1, c = clip.t0, clip.t1, clip.wd
    glare(1.5, 6); world("3a332a", 1.)
    area(20000, "ffe1bd", 30, 30, (40, -30, 50), (0, 5, 0)); area(24000, "a9bdff", 40, 20, (-30, 70, 30), (0, 5, 5)); area(5000, "ffffff", 60, 60, (0, 0, 80), (0, 5, 0))
    marble, nd, l = nodes("marble"); p = nd["Principled BSDF"]; tx, ramp = nd.new("ShaderNodeTexWave"), nd.new("ShaderNodeValToRGB")
    tx.inputs["Scale"].default_value, tx.inputs["Distortion"].default_value, tx.inputs["Detail"].default_value = .05, 14, 6; ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = rgb("050506"), rgb("23222a"); ramp.color_ramp.elements[0].position = .55
    l.new(tx.outputs["Fac"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .08; p.inputs["Coat Weight"].default_value = .6
    add(mesh([(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [(0, 1, 2, 3)]), marble)
    coin = rod(1., T, .025, 48)
    M = {"gold": solid("gold", "e3a83a", .2, 1.), "pewter": solid("pewter", "8f8e94", .3, 1.), "copper": solid("copper", "9c5434", .45, 1.), "red": solid("red", "c8281a", .3, .2, coat=1.), "cream": solid("cream", "e6dccb", .3, coat=1.)}
    stacks = []  # (kind, base xy, coins, owner, lean, turn)

    def stack(at, n, kind, owner=None, lean=0., r=1.):
        stacks.append((kind, at, n, owner, lean, r))

    # ---- the town before him: pewter stacks, taller toward the middle
    for i in range(-6, 7):
        for j in range(-4, 8):
            x, y = i * 5.6 + rng.uniform(-1, 1), j * 5.6 + rng.uniform(-1, 1)
            if min(math.hypot(x - a, y - b) for a, b in [MILL, INS, SEES, POOL] + BIZ + INS2) < 5.5 or math.hypot(x - POOL[0], y - POOL[1] + 2) < 10:
                continue
            if y < -2 and abs(x) > 6 or y < -6:  # keep the near side open for the camera
                continue
            mid = math.exp(-(x * x + (y - 6) ** 2) / 500); stack((x, y), int(rng.integers(5, 16) + 90 * mid * rng.uniform(.3, 1)), "pewter", "town", 0, rng.uniform(1.3, 2.1))
    stack(MILL, 46, "copper", "mill", .09, 1.3)
    for k in range(6):  # the insurer: six coin columns and a gold lintel
        stack((INS[0] - 5 + k * 2, INS[1] - 1.5), 60, "gold", "ins", 0, .8)
    for k in range(6):
        stack((INS[0] - 5 + k * 2, INS[1] + 1.5), 60, "gold", "ins", 0, .8)
    lintel = add(box(13, 5, 1.2, .1, top=(12, 4)), M["gold"], None, (INS[0], INS[1], 60 * T)); roof = add(box(13.5, 5.4, 1.8, .1, top=(13.5, .3)), M["gold"], None, (INS[0], INS[1], 60 * T + 1.2))
    sees = [(SEES[0] + dx, SEES[1] + dy) for dx, dy in ((0, 0), (2.2, .4), (-.6, 2.1))]
    for k, at in enumerate(sees):
        stack(at, [44, 30, 22][k], "candy", "sees")
    for k, at in enumerate(BIZ):
        stack(at, int(rng.integers(150, 260)), "gold", f"biz{k}", 0, 1.4)
    for j, at in enumerate(INS2):
        for dx in (-2, 0, 2):
            stack((at[0] + dx, at[1]), 70, "gold", f"ins{j}", 0, .8)

    # every coin of every stack, laid out once; pose() only decides which are there and what they are made of
    pos, turn, own, kind, idx = [], [], [], [], []
    for kd, at, n, owner, lean, r in stacks:
        for q in range(n):
            z = q * T; dx = math.sin(lean) * z + rng.normal(0, .03); pos.append((at[0] + dx, at[1] + rng.normal(0, .03), z)); turn.append((lean * (q / max(n, 1)) * .3, 0, rng.uniform(0, TAU)))
            own.append(owner); kind.append("candy-r" if kd == "candy" and q % 4 < 2 else "candy-c" if kd == "candy" else kd); idx.append(q / n)
    pos, turn, idx, own, kind = np.array(pos), np.array(turn), np.array(idx), np.array(own), np.array(kind)
    put = {k: crowd(k, [(coin, M[m])], len(pos)) for k, m in (("gold", "gold"), ("pewter", "pewter"), ("copper", "copper"), ("candy-r", "red"), ("candy-c", "cream"))}
    size = {k: np.where(kind == k, r_, 0.) for k, r_ in (("gold", 1.), ("pewter", 1.), ("copper", 1.), ("candy-r", 1.), ("candy-c", 1.))}
    scale = np.array([r for kd, at, n, owner, lean, r in stacks for _ in range(n)])

    NP = 2600; a, rr = rng.uniform(0, TAU, NP), np.sqrt(rng.uniform(0, 1, NP)); pool_xy = np.c_[POOL[0] + rr * 11 * np.cos(a), POOL[1] - 1 + rr * 7 * np.sin(a)]
    pool_z = np.abs(rng.normal(0, .12, NP)) + .02; pool_turn = np.c_[rng.normal(0, .25, NP), rng.normal(0, .25, NP), rng.uniform(0, TAU, NP)]; pool_rank = rr + rng.uniform(0, .15, NP)
    pool = crowd("pool", [(coin, M["gold"])], NP)
    NS = 60; shed_xy = np.c_[MILL[0] + rng.normal(2.5, 1.6, NS), MILL[1] + rng.normal(-1, 1.6, NS)]; shed = crowd("shed", [(coin, M["copper"])], NS)
    shed_turn = np.c_[rng.normal(0, .3, NS), rng.normal(0, .3, NS), rng.uniform(0, TAU, NS)]
    sun = lamp(0, "ffb060", 3, (INS[0], INS[1] - 4, 4))

    def pose(t):
        flash = t < t0("m1")
        on = lambda a, d=1.: 1. if flash else seg(t, a, a + d)
        bought = {"mill": 0., "ins": on(c("m3", 4)), "sees": on(c("m6", 1))} | {f"biz{k}": on(c("m7", 2) + k * .35) for k in range(len(BIZ))} | {f"ins{j}": on(c("m8", j * 2)) for j in range(len(INS2))}
        rise = {f"biz{k}": on(c("m7", 2) + k * .35, 1.4) for k in range(len(BIZ))} | {f"ins{j}": on(c("m8", j * 2), 1.2) for j in range(len(INS2))} | {"ins": on(c("m3", 3), 1.6), "sees": on(c("m6", 1) - .4, 1.)}
        there = np.array([idx[i] < (rise.get(o, 1.) if o != "town" else 1.) for i, o in enumerate(own)], float)
        gold = np.array([bought.get(o, 0.) >= .5 if o not in ("town", "mill") else (flash and o == "town" and pos[i][0] ** 2 + pos[i][1] ** 2 < 300) for i, o in enumerate(own)], float)
        for k, f in put.items():
            if k == "gold":
                s_ = np.maximum(size["gold"], (size["pewter"] * gold)) * there
            elif k == "pewter":
                s_ = size["pewter"] * (1 - gold) * there
            else:
                s_ = size[k] * there
            f(pos, turn, s_ * scale)
        shed_k = 1. if flash else seg(t, c("m1", 6), t1("m2"))
        shed(np.c_[shed_xy, np.full(NS, .05)], shed_turn, (np.linspace(0, 1, NS) < shed_k) * 1.)
        lvl = 1. if flash else .12 * seg(t, c("m4", 3), t1("m4")) + .3 * seg(t, c("m5", 2), t1("m5")) + .58 * seg(t, t0("m8"), c("m9", 10))
        pool(np.c_[pool_xy, pool_z], pool_turn, (pool_rank < lvl * 1.15) * 1.)
        lintel.scale = roof.scale = (1, 1, max(.001, rise["ins"] >= 1))
        sun.data.energy = 4000 * (1. if flash else seg(t, c("m3", 4), c("m3", 5)))

        shots = [(0., (46, -58, 24), (0, 8, 3), 40), (t0("m1"), (24, -6, 4), MILL + (3,), 60), (t0("m2"), (19, -2, 1.5), MILL + (1,), 70),
                 (t0("m3"), (6, -10, 6), INS + (5,), 50), (t0("m4"), (-8, -12, 4), INS + (4,), 45), (t0("m5"), (5, -10, 2.2), POOL + (.5,), 55),
                 (t0("m6"), (-20, -12, 4), SEES + (2.5,), 60), (t0("m7"), (14, -30, 12), (0, 10, 8), 35), (t0("m8"), (-30, -26, 16), (0, 12, 6), 35),
                 (t0("m9"), (8, -14, 3), POOL + (1,), 45), (t0("m10"), (-10, -40, 7), (0, 12, 12), 28), (t0("z"), (36, -36, 22), (0, 8, 6), 30)]
        i = max(k for k, s in enumerate(shots) if t >= s[0]); a = shots[i]; b = shots[min(i + 1, len(shots) - 1)]; pr = shots[max(i - 1, 0)]
        k = io(seg(t, a[0], a[0] + 1.8)) if i else 1.
        loc, at, lens = mix(pr[1], a[1], k), mix(pr[2], a[2], k), lerp(pr[3], a[3], k)
        drift = seg(t, a[0], b[0] if b[0] > a[0] else clip.card) * .06; loc = (loc[0] * (1 - drift * .4), loc[1] * (1 - drift), loc[2])
        shoot(loc, at, lens, 4.)
    return pose
