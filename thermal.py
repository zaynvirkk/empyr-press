"""Berkshire through a thermal camera over a city at night: money is heat. The dying mill cools down, the insurer heats up, the
float is a hot pool spreading in the square at its door, money runs between buildings as hot streams, and at the end the
whole city burns bright. The picture is drawn in grey and coloured by heat in the compositor."""
from plot import Buffett
from stage import *

EXPOSURE, VIEW, GRADE = 0., "Standard", "None"
rng = np.random.default_rng(41)
B, S = 34., 12.  # a block, a street
MILL, INS, POOL, SEES = (5, 3), (0, 0), (0, -1), (-5, -1)
BIZ = [(-2, 4), (3, 5), (4, -3), (-1, -4), (-4, 2), (2, -5), (-5, -4), (5, 1)]
INS2 = [(2, 2), (-3, 5), (2, -2)]
XY = lambda c: ((c[0]) * (B + S), (c[1]) * (B + S))


def build(clip):
    P = Buffett(clip); world("000000", 0.); area(6e6, "ffffff", 1500, 1500, (0, -200, 900), (0, 0, 0))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy = 1.2; sun.rotation_euler = Vector((.4, .7, -1)).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene; sc.use_nodes = True; tr = sc.node_tree; tr.nodes.clear(); N = tr.nodes; rl, bw, ramp, gl_, co = N.new("CompositorNodeRLayers"), N.new("CompositorNodeRGBToBW"), N.new("CompositorNodeValToRGB"), N.new("CompositorNodeGlare"), N.new("CompositorNodeComposite")
    cr = ramp.color_ramp; cr.elements[0].position, cr.elements[0].color = 0., (*rgb("05060a")[:3], 1); cr.elements[1].position, cr.elements[1].color = 1., (*rgb("fff4dc")[:3], 1)
    for k, h in ((.12, "13213b"), (.32, "6b1414"), (.5, "d2401a"), (.72, "ffa02a")):
        e = cr.elements.new(k); e.color = (*rgb(h)[:3], 1)
    gl_.glare_type, gl_.quality, gl_.threshold, gl_.size = "FOG_GLOW", "HIGH", .85, 7
    tr.links.new(rl.outputs["Image"], bw.inputs[0]); tr.links.new(bw.outputs[0], ramp.inputs[0]); tr.links.new(ramp.outputs[0], gl_.inputs["Image"]); tr.links.new(gl_.outputs["Image"], co.inputs["Image"])
    body, nd, l = nodes("body"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("2e2e2e"); p.inputs["Roughness"].default_value = .9; p.inputs["Emission Strength"].default_value = 1.
    l.new(nd.new("ShaderNodeObjectInfo").outputs["Color"], p.inputs["Emission Color"]); body.cycles.emission_sampling = "NONE"
    add(mesh([(-2000, -2000, 0), (2000, -2000, 0), (2000, 2000, 0), (-2000, 2000, 0)], [(0, 1, 2, 3)]), body).color = (.09, .09, .09, 1)
    heat = {}

    def thing(me, at, z=0., name="town", base=.0, rot=(0, 0, 0)):
        o = add(me, body, None, (at[0], at[1], z), rot); o.color = (base, base, base, 1); heat.setdefault(name, []).append((o, base))
        return o

    special = {MILL, INS, POOL, SEES, *BIZ, *INS2}
    for i in range(-7, 8):
        for j in range(-8, 9):
            if (i, j) in special:
                continue
            x, y = XY((i, j)); mid = math.exp(-(i * i + j * j) / 30)
            thing(box(B, B, .8, .2), (x, y), 0, "town", .02)
            for _ in range(int(rng.integers(1, 4))):
                w, d = rng.uniform(10, 18), rng.uniform(10, 18); h = rng.uniform(8, 20) + rng.uniform(0, 90) * mid ** 2
                thing(box(w, d, h, .3), (x + rng.uniform(-8, 8), y + rng.uniform(-8, 8)), .8, "town", rng.uniform(.01, .05))
    mx, my = XY(MILL); thing(box(32, 16, 12, .3), (mx, my), 0, "mill")
    for k in range(5):
        thing(join((lathe([(5.6, 0), (0, 5)], 4), Matrix.Rotation(math.pi / 4, 4, "Z"))), (mx - 12.8 + k * 6.4, my), 12, "mill")
    thing(rod(2, 34, .2), (mx + 11, my + 4), 0, "chimney")
    ix, iy = XY(INS); thing(box(36, 26, 4, .3), (ix, iy + 4), 0, "ins")
    for k in range(8):
        thing(rod(1.3, 16, .1), (ix - 14 + k * 4, iy - 7), 4, "ins")
    thing(box(34, 20, 16, .3), (ix, iy + 6), 4, "ins"); thing(box(37, 27, 6, .3, top=(37, 1)), (ix, iy + 4), 20, "ins")
    sx, sy = XY(SEES); thing(box(20, 14, 9, .3), (sx, sy), 0, "sees")
    for k, c in enumerate(BIZ):
        thing(box(18, 18, rng.uniform(50, 110), .3), XY(c), 0, f"b{k}", .03)
    for j, c in enumerate(INS2):
        thing(box(24, 18, 22, .3), XY(c), 0, f"i{j}", .03)
    px, py = XY(POOL); pool = thing(rod(1, .3, .05, 96), (px, py), .05, "pool")
    NC = 140; cars = crowd("cars", [(box(2, 4.4, 1.5, .4), solid("engine", "ffffff", .9, glow=.4))], NC); lane = rng.integers(-7, 8, NC); along_ = rng.uniform(0, 1, NC); speed = rng.uniform(.004, .01, NC) * rng.choice([-1, 1], NC); vert = rng.uniform(size=NC) < .5

    def stream(a, b, lift):
        cu = bpy.data.curves.new("s", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1.1, 3; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        pa, pb = Vector((*XY(a), 14)), Vector((*XY(b), 14)); mid = (pa + pb) / 2 + Vector((0, 0, lift))
        for q, v in zip(sp.bezier_points, (pa, mid, pb)):
            q.co = v; q.handle_left_type = q.handle_right_type = "AUTO"
        o = bpy.data.objects.new("s", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(solid("hot", "ffffff", glow=4.)); cu.bevel_factor_end = 0
        return cu
    ST = {"cash": stream(MILL, INS, 90), "sees": stream(INS, SEES, 110), "back": stream(SEES, INS, 160)} | {f"b{k}": stream(POOL, c, 70) for k, c in enumerate(BIZ)} | {f"i{j}": stream(c, POOL, 60) for j, c in enumerate(INS2)}
    span = 7 * (B + S)
    shots = [("h", (420, -620, 520), (0, 0, 0), 50), ("m1", (mx + 150, my - 260, 330), (mx, my, 6), 60), ("m2", (mx + 60, my - 340, 420), ((mx + ix) / 2, (my + iy) / 2, 0), 50),
             ("m3", (ix + 120, iy - 260, 330), (ix, iy, 10), 60), ("m4", (ix - 180, iy - 280, 400), (ix, iy - 10, 0), 55), ("m5", (px + 90, py - 220, 300), (px, py, 0), 60),
             ("m6", (sx - 120, sy - 260, 330), (sx, sy, 4), 60), ("m7", (260, -560, 460), (0, 0, 0), 45), ("m8", (-300, -520, 460), (0, 20, 0), 45),
             ("m9", (px + 110, py - 260, 360), (px, py, 0), 55), ("m10", (520, -760, 640), (0, 0, 0), 40), ("z", (0, -900, 900), (0, 0, 0), 38)]

    def pose(t):
        bought, dying = P.mill(t); s = P.sees(t)
        h = {"mill": .55 * (1 - .85 * dying) if not P.flash(t) else .15, "chimney": (.9 * (1 - dying)) if not P.flash(t) else .1, "ins": .2 + .7 * P.ins(t), "sees": .2 + .6 * s[0], "pool": 1.2}
        h |= {f"b{k}": .03 + .75 * P.biz(t, k) for k in range(P.BIZ)} | {f"i{j}": .03 + .7 * P.ins2(t, j) for j in range(P.INS2)}
        town = P.town(t)
        for name, objs in heat.items():
            for o, base in objs:
                v = h.get(name, base + (.45 * town * (1 - min(1, o.location.length / span)) if name == "town" else 0))
                o.color = (v, v, v, 1)
        r = 4 + 30 * P.float(t); pool.scale = (r, r, 1)
        u = (along_ + speed * t * 24) % 1; q = (u - .5) * 16 * (B + S); ln = lane * (B + S) + (B + S) / 2
        cars(np.c_[np.where(vert, ln, q), np.where(vert, q, ln), np.zeros(NC)], np.c_[np.zeros(NC), np.zeros(NC), np.where(vert, 0, math.pi / 2)], np.ones(NC))
        ST["cash"].bevel_factor_end = P.cash(t)[1]; ST["sees"].bevel_factor_end = P.on(t, P.c("m6", 2), 1.4); ST["back"].bevel_factor_end = s[1]
        for k in range(P.BIZ):
            ST[f"b{k}"].bevel_factor_end = P.on(t, P.c("m7", 2) + k * .35 - .4, 1.)
        for j in range(P.INS2):
            ST[f"i{j}"].bevel_factor_end = P.on(t, P.c("m8", j * 2) + .3, 1.)
        loc, at, lens = glide(t, clip, shots, 2., .07); shoot(loc, at, lens, 60)
    return pose
