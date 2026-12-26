"""Berkshire as a black circuit board seen up close: each company is a chip, the money is current lighting the gold traces between
them, and the float is a capacitor at the insurer's side that charges up. At the end the whole board is live."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = 0., "AgX - Punchy"
rng = np.random.default_rng(31)
MILL, INS, CAP, SEES = (62., 58.), (0., 10.), (0., -26.), (-64., -18.)
BIZ = [(-40., 52.), (36., 92.), (66., -38.), (-22., -70.), (-74., 30.), (40., -78.), (-80., -66.), (82., 20.)]
INS2 = [(30., 46.), (-40., 82.), (24., -52.)]


def route(a, b, off=0.):
    """A board trace from a to b: straight, one 45-degree bend, straight."""
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    if abs(dx) > abs(dy):
        y0 += off; y1 += off; m = (x0 + sx * (abs(dx) - abs(dy)) / 2, y0); n = (m[0] + sx * abs(dy), y1)
    else:
        x0 += off; x1 += off; m = (x0, y0 + sy * (abs(dy) - abs(dx)) / 2); n = (x1, m[1] + sy * abs(dx))
    return [(x0, y0), m, n, (x1, y1)]


def strip(pts, w, z=.06):
    v, f = [], []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d = Vector((bx - ax, by - ay, 0)); L = d.length
        if L < 1e-6:
            continue
        d /= L; nrm = Vector((-d.y, d.x, 0)) * w / 2; a, b = Vector((ax, ay, z)) - d * w / 2, Vector((bx, by, z)) + d * w / 2; i = len(v)
        v += [a - nrm, b - nrm, b + nrm, a + nrm]; f.append((i, i + 1, i + 2, i + 3))
    return mesh(v, f)


def build(clip):
    P = Buffett(clip); glare(1.1, 6); world("050607", .3)
    area(6e5, "e8eeff", 200, 200, (-80, -140, 220), (0, 0, 0)); area(5e5, "ffd2a0", 160, 40, (240, -60, 40), (0, 0, 0))
    board, nd, l = nodes("board"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("0b0e0c"); p.inputs["Roughness"].default_value = .32; p.inputs["Coat Weight"].default_value = .5
    tx, bp = nd.new("ShaderNodeTexWave"), nd.new("ShaderNodeBump"); tx.inputs["Scale"].default_value = 1.2; tx.inputs["Distortion"].default_value = 2; bp.inputs["Strength"].default_value = .06; l.new(tx.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
    add(box(260, 300, 1.6, .3), board, None, (0, 0, -1.6))
    tm, nd, l = nodes("trace"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("b8893c"); p.inputs["Metallic"].default_value = 1.; p.inputs["Roughness"].default_value = .3; p.inputs["Emission Strength"].default_value = 2.4
    l.new(nd.new("ShaderNodeObjectInfo").outputs["Color"], p.inputs["Emission Color"]); tm.cycles.emission_sampling = "NONE"
    chip_m, pin_m, ink, silk = solid("chip", "141417", .45, coat=.2), solid("pin", "c9c9ce", .25, 1.), solid("ink", "7d7d84", .6), solid("silk", "d6d3c8", .7)
    W = rgb("ffa33a"); live = {}

    def trace(pts, name, w=1.1):
        o = add(strip(pts, w), tm); o.color = (0, 0, 0, 1); live.setdefault(name, []).append(o)

    def chip(at, w, d, label=None, name=None, h=2.2, pins=True):
        o = add(box(w, d, h, .25), chip_m, None, (at[0], at[1], 0)); live.setdefault(name, [])
        if pins:
            k = max(2, int(w / 2.6))
            for side in (-1, 1):
                for i in range(k):
                    x = at[0] - w / 2 + (i + .5) * w / k
                    add(box(.7, 2.2, .5, .08), pin_m, None, (x, at[1] + side * (d / 2 + .9), 0)); trace([(x, at[1] + side * (d / 2 + 1.6)), (x, at[1] + side * (d / 2 + 4.5))], name or "town", .7)
        if label:
            add(letters(label, min(w, d) * .22, .05, .01), ink, None, (at[0], at[1] - d * .12, h), (-math.pi / 2, 0, 0))
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):  # the printed outline round it
            m = 1.18; add(strip([(at[0] + a[0] * w / 2 * m - 1.4 * a[0] * 0, at[1] + a[1] * (d / 2 + 6)), (at[0] + b[0] * w / 2 * m, at[1] + b[1] * (d / 2 + 6))], .35, .03), silk)

    chip(MILL, 16, 12, "MILL", "mill"); chip(INS, 34, 34, "INSURE", "ins", 3.); chip(SEES, 20, 12, "SEE'S", "sees")
    for k, at in enumerate(BIZ):
        chip(at, rng.choice([14, 18, 22]), rng.choice([10, 14]), None, f"b{k}")
    for j, at in enumerate(INS2):
        chip(at, 20, 20, "INSURE", f"i{j}", 2.6)
    can = add(rod(10, 22, .8, 64), solid("can", "b9bcc4", .3, 1.), None, (*CAP, 0)); add(rod(10.2, 2.2, .3, 64), solid("sleeve", "16181c", .4), None, (*CAP, 6))
    fill_m = solid("charge", "ff8a10", glow=3.); fill_m.cycles.emission_sampling = "NONE"; band = add(rod(10.15, 1., .1, 64), fill_m, None, (*CAP, 1))
    add(strip([(CAP[0] - 6, CAP[1]), (CAP[0] + 6, CAP[1])], .8, 22.05), solid("groove", "50535a", .5)); add(strip([(CAP[0], CAP[1] - 6), (CAP[0], CAP[1] + 6)], .8, 22.05), solid("groove2", "50535a", .5))

    # ---- the rest of the board: small parts and their traces, dark until the end
    parts = []
    while len(parts) < 70:
        at = (rng.uniform(-120, 120), rng.uniform(-140, 140))
        if min(math.hypot(at[0] - a, at[1] - b) for a, b in [MILL, INS, CAP, SEES] + BIZ + INS2 + parts) > 16:
            parts.append(at)
    for at in parts:
        if rng.uniform() < .5:
            add(box(5, 2.4, 1.6, .3), solid("res", "2b2a28", .5), None, (at[0], at[1], 0)); add(box(1.2, 2.5, 1.7, .2), pin_m, None, (at[0] - 2.6, at[1], 0)); add(box(1.2, 2.5, 1.7, .2), pin_m, None, (at[0] + 2.6, at[1], 0))
        else:
            chip(at, rng.choice([8, 10, 12]), rng.choice([6, 8]), None, "town", 1.6)
    for at in parts:
        b = parts[int(rng.integers(len(parts)))]
        if 10 < math.hypot(b[0] - at[0], b[1] - at[1]) < 90:
            for o in (-1.6, 0, 1.6):
                trace(route(at, b, o), "town", .8)

    # ---- the money's traces, each a bus of three
    def bus(a, b, name):
        for o in (-2.2, 0, 2.2):
            trace(route(a, b, o), name)
    bus(MILL, INS, "cash"); bus(INS, CAP, "float"); bus(CAP, SEES, "sees"); bus(SEES, (INS[0] - 8, INS[1] - 8), "back")
    for k, at in enumerate(BIZ):
        bus(CAP, at, f"tb{k}")
    for j, at in enumerate(INS2):
        bus(at, CAP, f"ti{j}")

    shots = [("h", (70, -150, 70), (0, -10, 0), 40), ("m1", (88, 18, 34), (MILL[0], MILL[1], 2), 50), ("m2", (60, 2, 30), (32, 36, 1), 45),
             ("m3", (24, -40, 36), (INS[0], INS[1], 3), 50), ("m4", (-30, -36, 30), (INS[0], INS[1] - 6, 2), 45), ("m5", (22, -70, 26), (CAP[0], CAP[1], 10), 50),
             ("m6", (-46, -60, 30), (SEES[0], SEES[1], 2), 50), ("m7", (60, -120, 50), (0, 0, 0), 35), ("m8", (-70, -110, 46), (0, 10, 0), 35),
             ("m9", (26, -72, 30), (CAP[0], CAP[1], 10), 45), ("m10", (110, -150, 90), (0, -5, 0), 32), ("z", (0, -210, 160), (0, 0, 0), 32)]

    def pose(t):
        bought, dying = P.mill(t); s = P.sees(t)
        k = {"mill": bought * (1 - .8 * dying), "cash": P.cash(t)[1], "ins": P.ins(t), "float": P.invest(t), "sees": s[0], "back": s[1], "town": P.town(t) * .6}
        k |= {f"b{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"tb{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"i{j}": P.ins2(t, j) for j in range(P.INS2)} | {f"ti{j}": P.ins2(t, j) for j in range(P.INS2)}
        for name, objs in live.items():
            g = k.get(name, 0.)
            for o in objs:
                o.color = (W[0] * g, W[1] * g, W[2] * g, 1)
        band.scale.z = max(.01, 19 * P.float(t))
        loc, at, lens = glide(t, clip, shots, 2., .08); shoot(loc, at, lens, .6)
    return pose
