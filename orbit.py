"""Berkshire seen from orbit at night: a dark planet with its towns as specks of light. What he owns turns gold, the money flies
between towns as arcs of light, the float is a pool of gold light spreading round the insurer's town, and at the end the gold
covers the continent."""
from plot import Buffett
from stage import *

EXPOSURE, GRADE = 0., "AgX - Punchy"
rng = np.random.default_rng(21)
R = 60.
WAVES = [(rng.normal(size=3), rng.uniform(1.2, 2.6), rng.uniform(0, TAU), 1.) for _ in range(5)] + [(rng.normal(size=3), rng.uniform(5, 9), rng.uniform(0, TAU), .35) for _ in range(6)] + [(rng.normal(size=3), rng.uniform(14, 24), rng.uniform(0, TAU), .12) for _ in range(6)]


def land(d):
    """Above 0 on land, below 0 at sea, for unit directions d (N x 3)."""
    return sum(a * np.sin(d @ (w / np.linalg.norm(w)) * f + p) for w, f, p, a in WAVES) - .2


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def build(clip):
    P = Buffett(clip); glare(.9, 7); world("000000", 0.)
    # ---- the planet: land and sea from one shape function, kept in a colour per point
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=R); me = bpy.data.meshes.new("earth"); bm.to_mesh(me); bm.free()
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); D = unit(co.reshape(-1, 3)); L = land(D)
    at = me.color_attributes.new("land", "FLOAT_COLOR", "POINT"); k = np.clip(L * 6 + .5, 0, 1); at.data.foreach_set("color", np.c_[k, k, k, np.ones_like(k)].ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m, nd, l = nodes("earth"); p = nd["Principled BSDF"]; ca, mx, rough = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeMix"), nd.new("ShaderNodeMapRange"); ca.attribute_name = "land"; mx.data_type = "RGBA"
    mx.inputs[6].default_value, mx.inputs[7].default_value = rgb("01030a"), rgb("2a241c"); l.new(ca.outputs["Fac"], mx.inputs[0]); l.new(mx.outputs[2], p.inputs["Base Color"]); rough.inputs[3].default_value, rough.inputs[4].default_value = .12, .85; l.new(ca.outputs["Fac"], rough.inputs[0]); l.new(rough.outputs[0], p.inputs["Roughness"])
    add(me, m)
    air, nd, l = nodes("air"); out_ = nd["Material Output"]; nd.remove(nd["Principled BSDF"]); lw, pw, em, tr, mixs = nd.new("ShaderNodeLayerWeight"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeEmission"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    lw.inputs[0].default_value = .2; pw.operation, pw.inputs[1].default_value = "POWER", 5.; l.new(lw.outputs["Facing"], pw.inputs[0]); em.inputs[0].default_value, em.inputs[1].default_value = rgb("3f7dff"), 1.2
    l.new(pw.outputs[0], mixs.inputs[0]); l.new(tr.outputs[0], mixs.inputs[1]); l.new(em.outputs[0], mixs.inputs[2]); l.new(mixs.outputs[0], out_.inputs[0]); air.blend_method = "BLEND"
    add(ball(R * 1.025, u=96), air, smooth=True)
    moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); bpy.context.scene.collection.objects.link(moon); moon.data.energy, moon.data.color, moon.data.angle = 1.2, (.6, .72, 1.), .01; moon.rotation_euler = Vector((-.6, .8, -.3)).to_track_quat("-Z", "Y").to_euler()
    NS = 2500; star = crowd("stars", [(ball(1., u=6), solid("star", "dfe6ff", glow=6.))], NS); sd = unit(rng.normal(size=(NS, 3))); star(sd * 1500, np.zeros((NS, 3)), rng.uniform(.3, 1.3, NS))

    # ---- the places: a town in the middle of the big continent facing the camera, the rest around it
    def near(dir_, deg, n=1, spread=None):
        c = unit(dir_); out = []
        while len(out) < n:
            q = unit(c + rng.normal(size=3) * math.radians(spread or deg)); a = math.degrees(math.acos(np.clip(q @ c, -1, 1)))
            if land(q[None])[0] > .25 and (spread or a <= deg * 1.4) and a >= (deg * .6 if spread is None else 0):
                out.append(q)
        return out
    cand = unit(rng.normal(size=(20000, 3))); cand = cand[(land(cand) > .5) & (cand[:, 2] > .1) & (cand[:, 2] < .6)]
    HOME = cand[np.argmax([(land(cand[i:i + 1])[0]) for i in range(min(len(cand), 400))])]
    east = unit(np.cross((0, 0, 1), HOME)); north = np.cross(HOME, east)
    pick = lambda e, nn: unit(HOME + east * e + north * nn)
    MILL, SEES = near(pick(.2, .05), 3, spread=3)[0], near(pick(-.22, -.04), 3, spread=3)[0]
    BIZ = [near(pick(*rng.uniform(-.35, .35, 2)), 3, spread=4)[0] for _ in range(P.BIZ)]; INS2 = [near(pick(*xy), 3, spread=3)[0] for xy in ((.14, .2), (-.16, .18), (.05, -.22))]

    # ---- the towns: specks of light in clumps, dim white; the same specks in gold for what he owns
    cand = unit(rng.normal(size=(500000, 3))); pop = np.sin(cand @ unit((1, 2, 3)) * 31) * np.sin(cand @ unit((3, -1, 2)) * 27) * np.sin(cand @ unit((-2, 1, 1)) * 23)
    keep = (land(cand) > .05) & (rng.uniform(size=len(cand)) < np.clip(pop + .15, 0, 1) ** 1.2 * 1.6 + .06); C = cand[keep]; NC = len(C)
    size = rng.uniform(.5, 1.4, NC) * np.where(rng.uniform(size=NC) < .03, 2.6, 1.); pos = C * (R + .02)
    spec = ball(.04, u=8); dim = crowd("dim", [(spec, solid("dim", "ffe8c8", glow=3.))], NC); gold = crowd("gold", [(spec, solid("goldlight", "ffae3a", glow=14.))], NC)
    ang = lambda c: np.degrees(np.arccos(np.clip(C @ c, -1, 1)))
    dist = {"mill": ang(MILL), "home": ang(HOME), "sees": ang(SEES)} | {f"b{k}": ang(c) for k, c in enumerate(BIZ)} | {f"i{j}": ang(c) for j, c in enumerate(INS2)}

    # ---- the money: arcs of light from town to town
    def arc(a, b, lift):
        cu = bpy.data.curves.new("arc", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .045, 3; sp = cu.splines.new("POLY"); n = 64; sp.points.add(n - 1)
        th = math.acos(np.clip(a @ b, -1, 1))
        for i in range(n):
            u = i / (n - 1); q = (math.sin((1 - u) * th) * a + math.sin(u * th) * b) / math.sin(th); sp.points[i].co = (*(q * (R + .05 + lift * math.sin(math.pi * u))), 1)
        o = bpy.data.objects.new("arc", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(solid("arcm", "ffc46a", glow=10.)); cu.bevel_factor_end = 0
        return cu
    A = {"cash": arc(MILL, HOME, 2.2), "sees": arc(HOME, SEES, 2.6), "back": arc(SEES, HOME, 4.)} | {f"b{k}": arc(HOME, c, 1.6) for k, c in enumerate(BIZ)} | {f"i{j}": arc(c, HOME, 2.) for j, c in enumerate(INS2)}

    # ---- the float: a pool of gold light on the ground round the insurer's town
    cap = bpy.data.meshes.new("cap"); n_r, n_a, MAXA = 40, 96, 5.
    v = [unit(HOME)]
    for i in range(1, n_r + 1):
        a = math.radians(MAXA * i / n_r)
        for j in range(n_a):
            ph = TAU * j / n_a; v.append(math.cos(a) * HOME + math.sin(a) * (math.cos(ph) * east + math.sin(ph) * north))
    v = np.array(v) * (R + .03); f = [(0, 1 + j, 1 + (j + 1) % n_a) for j in range(n_a)] + [(1 + (i - 1) * n_a + j, 1 + (i - 1) * n_a + (j + 1) % n_a, 1 + i * n_a + (j + 1) % n_a, 1 + i * n_a + j) for i in range(1, n_r) for j in range(n_a)]
    cap = mesh(v, f); ra = cap.attributes.new("ang", "FLOAT", "POINT"); ra.data.foreach_set("value", [0.] + [MAXA * i / n_r for i in range(1, n_r + 1) for _ in range(n_a)])
    pm, nd, l = nodes("pool"); o_ = nd["Material Output"]; nd.remove(nd["Principled BSDF"]); att, info, div, sm, em, tr, mixs = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeMapRange"), nd.new("ShaderNodeEmission"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    att.attribute_name = "ang"; att.attribute_type = "GEOMETRY"; div.operation = "DIVIDE"; l.new(att.outputs["Fac"], div.inputs[0]); sep = nd.new("ShaderNodeSeparateColor"); l.new(info.outputs["Color"], sep.inputs[0]); l.new(sep.outputs[0], div.inputs[1])  # ang / reach, reach kept in the object's colour
    sm.inputs[1].default_value, sm.inputs[2].default_value, sm.inputs[3].default_value, sm.inputs[4].default_value = .2, 1., .7, 0.; l.new(div.outputs[0], sm.inputs[0])
    em.inputs[0].default_value, em.inputs[1].default_value = rgb("ff8a10"), 2.; l.new(sm.outputs[0], mixs.inputs[0]); l.new(tr.outputs[0], mixs.inputs[1]); l.new(em.outputs[0], mixs.inputs[2]); l.new(mixs.outputs[0], o_.inputs[0]); pm.blend_method = "BLEND"
    pool = add(cap, pm)

    P3 = lambda d, h=0., e=0., nn=0.: tuple(unit(d) * (R + h) + east * e + north * nn)
    shots = [("h", P3(HOME, 62, -4, -66), P3(HOME, 0, 0, 10), 35), ("m1", P3(MILL, 11, 1, -12), P3(MILL), 35), ("m2", P3(MILL, 14, -4, -16), P3((MILL + HOME) / 2), 30),
             ("m3", P3(HOME, 11, 1, -12), P3(HOME), 35), ("m4", P3(HOME, 14, -3, -16), P3(HOME), 35), ("m5", P3(HOME, 7, 2, -11), P3(HOME, 0, 0, 1), 30),
             ("m6", P3(SEES, 11, -1, -12), P3(SEES), 35), ("m7", P3(HOME, 22, 0, -30), P3(HOME, 0, 0, 3), 35), ("m8", P3(HOME, 26, 6, -32), P3(HOME, 0, 0, 3), 35),
             ("m9", P3(HOME, 12, 3, -16), P3(HOME), 30), ("m10", P3(HOME, 70, -10, -80), P3(HOME, 0, 0, 12), 35), ("z", P3(HOME, 120, -10, -130), P3(HOME, 0, 0, 10), 35)]
    W = rgb("ffae3a")

    def pose(t):
        bought, dying = P.mill(t); reach = {"mill": 1.6 * bought, "home": 2.4 * P.ins(t), "sees": 1.6 * P.sees(t)[0]} | {f"b{k}": 2. * P.biz(t, k) for k in range(P.BIZ)} | {f"i{j}": 1.8 * P.ins2(t, j) for j in range(P.INS2)}
        own = np.zeros(NC, bool)
        for k, r in reach.items():
            own |= dist[k] < r
        own |= dist["home"] < 34 * P.town(t)
        mill_dim = np.where(dist["mill"] < 1.6, 1 - .75 * dying * (1 - P.ins(t)), 1.)
        dim(pos, np.zeros((NC, 3)), size * ~own * mill_dim); gold(pos, np.zeros((NC, 3)), size * own * 1.25)
        A["cash"].bevel_factor_end = P.cash(t)[1]; A["sees"].bevel_factor_end = P.on(t, P.c("m6", 2), 1.4); A["back"].bevel_factor_end = P.sees(t)[1]
        for k in range(P.BIZ):
            A[f"b{k}"].bevel_factor_end = P.on(t, P.c("m7", 2) + k * .35 - .4, 1.)
        for j in range(P.INS2):
            A[f"i{j}"].bevel_factor_end = P.on(t, P.c("m8", j * 2) + .3, 1.)
        pool.color = (max(.05, MAXA * P.float(t)), 0, 0, 1)
        loc, at_, lens = glide(t, clip, shots, 2.2, .08); shoot(loc, at_, lens, 40)
    return pose
