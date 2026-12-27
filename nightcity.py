"""Berkshire over a real-looking city at night, seen from a drone. Every tower has lit windows; what he owns turns its windows gold
and puts a red light on its roof. The mill is an old factory by the river going dark, the insurer a stone building on a square,
the float a pool of gold light filling that square, the money streams of light between buildings, and at the end the skyline
is gold."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = .2, "AgX - Punchy"
rng = np.random.default_rng(61)
B, S = 60., 20.
MILL, INS, SQ, SEES = (6, 4), (0, 0), (0, -1), (-5, -2)
BIZ = [(-2, 3), (2, 4), (3, -2), (-1, -3), (-3, 1), (1, 2), (-4, -4), (4, 1)]
INS2 = [(2, 1), (-2, -1), (1, -4)]
XY = lambda c: (c[0] * (B + S), c[1] * (B + S))


def build(clip):
    P = Buffett(clip); glare(1.2, 7); world("101c33", 1.)
    moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); bpy.context.scene.collection.objects.link(moon); moon.data.energy, moon.data.color = .5, (.6, .72, 1.); moon.rotation_euler = Vector((.3, .8, -.6)).to_track_quat("-Z", "Y").to_euler()
    haze, nd, l = nodes("haze"); o_ = nd["Material Output"]; nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .0018; vol.inputs["Color"].default_value = rgb("8fa2c4"); l.new(vol.outputs[0], o_.inputs["Volume"])
    add(box(3000, 3000, 700, 0), haze, None, (0, 0, -5))
    add(mesh([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)]), solid("asphalt", "0d0e10", .55))
    rx = XY(MILL)[0] + 70; add(mesh([(rx, -3000, .3), (3000, -3000, .3), (3000, 3000, .3), (rx, 3000, .3)], [(0, 1, 2, 3)]), solid("river", "05080d", .05))

    tw, nd, l = nodes("tower"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("15171b"); p.inputs["Roughness"].default_value = .3; p.inputs["Metallic"].default_value = .4
    N = nd.new; geo, sep, comb, br, info, sepc, thr, lit, win, up, absn, flat, mixc, em, mul2 = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"), N("ShaderNodeTexBrick"), N("ShaderNodeObjectInfo"), N("ShaderNodeSeparateColor"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMix"), N("ShaderNodeMath"), N("ShaderNodeMath")
    l.new(geo.outputs["Position"], sep.inputs[0]); add_ = N("ShaderNodeMath"); add_.operation = "ADD"; l.new(sep.outputs[0], add_.inputs[0]); l.new(sep.outputs[1], add_.inputs[1]); l.new(add_.outputs[0], comb.inputs[0]); l.new(sep.outputs[2], comb.inputs[1]); l.new(comb.outputs[0], br.inputs["Vector"])
    br.inputs["Scale"].default_value = 1.; br.inputs["Brick Width"].default_value = 1.5; br.inputs["Row Height"].default_value = 2.8; br.inputs["Mortar Size"].default_value = .5; br.offset = .0; br.inputs["Color1"].default_value = (0, 0, 0, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1)
    l.new(info.outputs["Color"], sepc.inputs[0])  # red: how much he owns it (0..1); green: how many of its windows are lit
    thr.operation = "SUBTRACT"; thr.inputs[0].default_value = 1.; l.new(sepc.outputs[1], thr.inputs[1]); lit.operation = "GREATER_THAN"; l.new(br.outputs["Color"], lit.inputs[0]); l.new(thr.outputs[0], lit.inputs[1])
    win.operation = "SUBTRACT"; win.inputs[0].default_value = 1.; l.new(br.outputs["Fac"], win.inputs[1]); l.new(geo.outputs["Normal"], up.inputs[0]); absn.operation = "ABSOLUTE"; l.new(up.outputs[2], absn.inputs[0]); flat.operation = "LESS_THAN"; flat.inputs[1].default_value = .5; l.new(absn.outputs[0], flat.inputs[0])
    em.operation = "MULTIPLY"; l.new(lit.outputs[0], em.inputs[0]); l.new(win.outputs[0], em.inputs[1]); mul2.operation = "MULTIPLY"; l.new(em.outputs[0], mul2.inputs[0]); l.new(flat.outputs[0], mul2.inputs[1])
    mixc.data_type = "RGBA"; mixc.inputs[6].default_value = rgb("cfdcff"); mixc.inputs[7].default_value = rgb("ffa53a"); l.new(sepc.outputs[0], mixc.inputs[0]); l.new(mixc.outputs[2], p.inputs["Emission Color"])
    k_ = N("ShaderNodeMath"); k_.operation = "MULTIPLY_ADD"; l.new(sepc.outputs[0], k_.inputs[0]); k_.inputs[1].default_value = 1.6; k_.inputs[2].default_value = 1.2; st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; l.new(mul2.outputs[0], st.inputs[0]); l.new(k_.outputs[0], st.inputs[1]); l.new(st.outputs[0], p.inputs["Emission Strength"])
    stone, red = solid("stone", "6f665a", .7), solid("beacon", "ff2a1a", glow=40.)
    towers = []  # (object, beacon, owner, base lit share, distance)

    def tower(at, w, d, h, owner="town"):
        o = add(box(w, d, h, .4), tw, None, (at[0], at[1], 0)); share = rng.uniform(.25, .5); o.color = (0, share, 0, 1)
        b = add(ball(1.2, u=10), red, None, (at[0], at[1], h + 1.5)); b.hide_render = True; towers.append((o, b, owner, share, math.hypot(*at)))
        return o
    special = {MILL, INS, SQ, SEES, *BIZ, *INS2}
    for i in range(-8, 9):
        for j in range(-8, 10):
            x, y = XY((i, j))
            if (i, j) in special or x > rx - 40:
                continue
            mid = math.exp(-(i * i + j * j) / 14)
            for _ in range(int(rng.integers(1, 4))):
                w, d = rng.uniform(18, 30), rng.uniform(18, 30); h = rng.uniform(14, 40) + rng.uniform(0, 260) * mid ** 1.5 * rng.uniform(.3, 1)
                tower((x + rng.uniform(-16, 16), y + rng.uniform(-16, 16)), w, d, h)
    for k, c in enumerate(BIZ):
        tower(XY(c), 30, 30, rng.uniform(170, 300), f"b{k}")
    for j, c in enumerate(INS2):
        tower(XY(c), 34, 26, 120, f"i{j}")
    mx, my = XY(MILL); brick = solid("brick", "5a2a1e", .8, bump=(3, .3)); add(box(56, 26, 14, .3), brick, None, (mx, my, 0))
    for k in range(5):
        add(join((lathe([(9.8, 0), (0, 8)], 4), Matrix.Rotation(math.pi / 4, 4, "Z"))), brick, None, (mx - 22 + k * 11, my, 14))
    add(rod(2.8, 46, .2), brick, None, (mx + 20, my + 8, 0)); spot(4e5, "ffcf9a", 50, 3, (mx - 40, my - 80, 50), (mx, my, 8)); mill_win = solid("millwin", "ffb060", glow=0.); mill_win.cycles.emission_sampling = "NONE"
    for k in range(8):
        add(box(4, .4, 4, 0), mill_win, None, (mx - 22 + k * 6.2, my - 13.2, 5))
    ix, iy = XY(INS); add(box(64, 46, 4, .3), stone, None, (ix, iy + 6, 0))
    for k in range(8):
        add(rod(2, 22, .1), stone, None, (ix - 24 + k * 6.85, iy - 13, 4))
    add(box(60, 32, 22, .3), stone, None, (ix, iy + 10, 4)); add(box(66, 48, 9, .3, top=(66, 1.5)), stone, None, (ix, iy + 6, 26))
    flood = [spot(0, "ffc27a", 40, 2, (ix + dx, iy - 40, 2), (ix, iy, 20)) for dx in (-30, 30)]
    sx, sy = XY(SEES); add(box(30, 20, 10, .3), stone, None, (sx, sy, 0)); shop_lamp = lamp(0, "ffb060", 3, (sx, sy - 16, 8))
    px, py = XY(SQ); pool_m = solid("pool", "ff9a1a", .1, glow=3.); pool_m.cycles.emission_sampling = "NONE"; pool = add(rod(1, .2, .05, 96), pool_m, None, (px, py + 8, .05))
    NL = 3000; streak = crowd("streaks", [(box(.3, 7, .2, 0), solid("headlight", "fff1dc", glow=8.))], NL); tail = crowd("tails", [(box(.3, 7, .2, 0), solid("taillight", "ff2a1a", glow=8.))], NL)
    lane, pos_, vert = rng.integers(-8, 9, NL), rng.uniform(-9, 10, NL) * (B + S), rng.uniform(size=NL) < .5; ln = lane * (B + S) + (B + S) / 2
    xy = np.c_[np.where(vert, ln - 4, pos_), np.where(vert, pos_, ln - 4)]; keep = (xy[:, 0] < rx - 20)
    streak(np.c_[xy, np.full(NL, .4)], np.c_[np.zeros(NL), np.zeros(NL), np.where(vert, 0, math.pi / 2)], keep * 1.); tail(np.c_[xy + np.where(vert[:, None], [[8, 0]], [[0, 8]]), np.full(NL, .4)], np.c_[np.zeros(NL), np.zeros(NL), np.where(vert, 0, math.pi / 2)], keep * 1.)

    def stream(a, b, lift):
        cu = bpy.data.curves.new("s", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .8, 3; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        pa, pb = Vector((*XY(a), 30)), Vector((*XY(b), 30)); mid = (pa + pb) / 2 + Vector((0, 0, lift))
        for q, v in zip(sp.bezier_points, (pa, mid, pb)):
            q.co = v; q.handle_left_type = q.handle_right_type = "AUTO"
        o = bpy.data.objects.new("s", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(solid("streamm", "ffc06a", glow=12.)); cu.bevel_factor_end = 0
        return cu
    ST = {"cash": stream(MILL, INS, 220), "sees": stream(INS, SEES, 260), "back": stream(SEES, SQ, 320)} | {f"b{k}": stream(SQ, c, 300) for k, c in enumerate(BIZ)} | {f"i{j}": stream(c, SQ, 200) for j, c in enumerate(INS2)}
    shots = [("h", (700, -1150, 620), (0, 60, 60), 30), ("m1", (mx - 90, my - 200, 110), (mx, my, 10), 35), ("m2", (mx - 160, my - 520, 300), ((mx + ix) / 2, (my + iy) / 2, 20), 30),
             ("m3", (ix + 90, iy - 230, 150), (ix, iy, 14), 35), ("m4", (ix - 200, iy - 420, 380), (ix, iy - 20, 10), 32), ("m5", (px + 110, py - 260, 240), (px, py + 8, 0), 35),
             ("m6", (sx - 70, sy - 220, 140), (sx, sy, 6), 35), ("m7", (520, -900, 520), (0, 80, 60), 30), ("m8", (-520, -880, 520), (0, 60, 60), 30),
             ("m9", (px + 140, py - 360, 320), (px, py, 0), 32), ("m10", (900, -1400, 820), (0, 80, 80), 26), ("z", (0, -1700, 1100), (0, 100, 60), 26)]

    def pose(t):
        bought, dying = P.mill(t); s = P.sees(t); town = P.town(t)
        k = {f"b{i}": P.biz(t, i) for i in range(P.BIZ)} | {f"i{j}": P.ins2(t, j) for j in range(P.INS2)}
        for o, b, owner, share, d in towers:
            g = k.get(owner, float(d < 100 + 900 * town) * town)
            o.color = (g, share + (.62 - share) * g, 0, 1); b.hide_render = g < .5
        mill_win.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3 * (1 - dying) if not P.flash(t) else 3
        for f in flood:
            f.data.energy = 6e5 * P.ins(t)
        shop_lamp.data.energy = 2e4 * s[0]; r = 6 + 40 * P.float(t); pool.scale = (r, r * .7, 1)
        ST["cash"].bevel_factor_end = P.cash(t)[1]; ST["sees"].bevel_factor_end = P.on(t, P.c("m6", 2), 1.4); ST["back"].bevel_factor_end = s[1]
        for i in range(P.BIZ):
            ST[f"b{i}"].bevel_factor_end = P.on(t, P.c("m7", 2) + i * .35 - .4, 1.)
        for j in range(P.INS2):
            ST[f"i{j}"].bevel_factor_end = P.on(t, P.c("m8", j * 2) + .3, 1.)
        loc, at, lens = glide(t, clip, shots, 2., .07); shoot(loc, at, lens, 60)
    return pose
