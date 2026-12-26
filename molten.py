"""Berkshire on a volcanic land of black glass: the money is molten gold. It runs from the dying mill to the insurer as a glowing
river, pools into a lake at the insurer's door (the float), runs out again to every business he buys, and at the end the cracks
of the whole land glow with it. Same ground as the night map (bmap.py), set on fire."""
from bmap import BIZ as SPOTS, HOME, INS as WELLS, LAKE, MILL, PLAIN, SEES, coast, height, route, zh
from plot import Buffett
from stage import *

EXPOSURE, GRADE = .1, "AgX - Punchy"


def build(clip):
    P = Buffett(clip); glare(1.1, 8); world("1a0805", .6)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.color, sun.data.angle = .7, rgb("ff9b6a")[:3], .05; sun.rotation_euler = Vector((-.8, .6, -.35)).to_track_quat("-Z", "Y").to_euler()
    area(3e6, "ff7a3a", 400, 60, (0, 260, 30), (0, 0, 0))  # a low glow beyond the land, for a sheen across the black glass
    n = 460; X, Y = np.meshgrid(np.linspace(-100, 100, n), np.linspace(-90, 120, n)); Z = height(X, Y); me = bpy.data.meshes.new("land"); me.vertices.add(n * n); me.vertices.foreach_set("co", np.stack([X, Y, Z], 2).ravel()); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4)
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4)); me.polygons.foreach_set("use_smooth", [True] * len(q)); me.update(calc_edges=True)
    m, nd, l = nodes("obsidian"); p = nd["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("0a0809"); p.inputs["Roughness"].default_value = .16; p.inputs["Coat Weight"].default_value = .6
    tc, vo, ramp, info, sep, mul = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeTexVoronoi"), nd.new("ShaderNodeValToRGB"), nd.new("ShaderNodeObjectInfo"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath")
    vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 2.2; wob, add_ = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeVectorMath"); wob.inputs["Scale"].default_value = .8; wob.inputs["Detail"].default_value = 6; add_.operation = "MULTIPLY_ADD"; add_.inputs[1].default_value = (.9, .9, .9)
    l.new(wob.outputs["Color"], add_.inputs[0]); l.new(tc.outputs["Object"], add_.inputs[2]); l.new(tc.outputs["Object"], wob.inputs["Vector"]); l.new(add_.outputs[0], vo.inputs["Vector"]); ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .0, .03  # cracks, bent so they never look like a net
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = rgb("ff7a10"), rgb("000000"); l.new(vo.outputs["Distance"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], p.inputs["Emission Color"])
    l.new(info.outputs["Color"], sep.inputs[0]); l.new(sep.outputs[0], p.inputs["Emission Strength"])  # how hot the cracks are, kept in the land's colour
    land = add(me, m); land.color = (.15, 0, 0, 1)
    add(mesh([(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [(0, 1, 2, 3)]), solid("sea", "040203", .7))

    gm, nd, l = nodes("molten"); o_ = nd["Material Output"]; pb = nd["Principled BSDF"]; tx, rp = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB"); tx.inputs["Scale"].default_value, tx.inputs["Detail"].default_value = .9, 8
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = rgb("7a1800"), rgb("ffb030"); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .35, .7; l.new(tx.outputs["Fac"], rp.inputs["Fac"]); l.new(rp.outputs["Color"], pb.inputs["Base Color"]); l.new(rp.outputs["Color"], pb.inputs["Emission Color"]); pb.inputs["Emission Strength"].default_value = 2.4; pb.inputs["Roughness"].default_value = .2
    att, sep2, cmp_, tr, mx = nd.new("ShaderNodeAttribute"), nd.new("ShaderNodeSeparateColor"), nd.new("ShaderNodeMath"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader"); att.attribute_name = "u"; att.attribute_type = "GEOMETRY"
    info2 = nd.new("ShaderNodeObjectInfo"); l.new(info2.outputs["Color"], sep2.inputs[0]); cmp_.operation = "GREATER_THAN"; l.new(att.outputs["Fac"], cmp_.inputs[0]); l.new(sep2.outputs[0], cmp_.inputs[1])  # past the reach: not there yet
    l.new(cmp_.outputs[0], mx.inputs[0]); l.new(pb.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o_.inputs[0])

    def river(R, w):
        D, L, g = R; nrm = np.c_[-g[:, 1], g[:, 0]]; k = len(D); left, right = D + nrm * w / 2, D - nrm * w / 2
        v = [(x, y, zh(x, y) + .12) for x, y in left] + [(x, y, zh(x, y) + .12) for x, y in right]; f = [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)]
        me_ = mesh(v, f); a = me_.attributes.new("u", "FLOAT", "POINT"); u = (L / L[-1]).tolist(); a.data.foreach_set("value", u + u); o = add(me_, gm); o.color = (0, 0, 0, 1)
        return o
    R1 = route((MILL[0] - 2, MILL[1] - 2), (32, 12), (18, 2), (HOME[0] + 2, HOME[1] - 1))
    R2 = route((HOME[0] - 3, HOME[1] - 2), (-12, -2), (-24, -5), (-34, -9), (SEES[0] + 2, SEES[1] - 1.5))
    RB = [route(HOME, ((HOME[0] + b[0]) / 2 + .15 * (b[1] - HOME[1]), (HOME[1] + b[1]) / 2 - .15 * (b[0] - HOME[0])), b) for b in SPOTS[:P.BIZ]]
    RI = [route(i_, ((LAKE[0] + i_[0]) / 2 + .12 * (i_[1] - LAKE[1]), (LAKE[1] + i_[1]) / 2), LAKE) for i_ in WELLS]
    rivers = {"cash": river(R1, 1.3), "sees": river(R2, 1.0)} | {f"b{k}": river(R, .7) for k, R in enumerate(RB)} | {f"i{j}": river(R, .9) for j, R in enumerate(RI)}
    lake = add(rod(1, .02, .005, 96), gm, None, (*LAKE, PLAIN - .1)); lake.color = (2, 0, 0, 1); wells = [add(rod(1, .02, .005, 64), gm, None, (*c, PLAIN - .1)) for c in WELLS]
    for o in wells:
        o.color = (2, 0, 0, 1)
    lake.data.attributes.new("u", "FLOAT", "POINT")
    for o in wells:
        o.data.attributes.new("u", "FLOAT", "POINT")

    basalt, win = solid("basalt", "151214", .55, bump=(6, .3)), solid("win", "ff8a1a", glow=8.)
    lit = {}

    def building(at, parts, name):
        root = empty(None, (at[0], at[1], zh(*at)))
        for me_, mat, loc in parts:
            add(me_, basalt if mat == "b" else win, root, loc, smooth=mat == "b")
        lit[name] = root
        return root
    mill = building(MILL, [(box(4.2, 1.7, 1.4, .03), "b", (0, 0, 0))] + [(join((lathe([(.62, 0), (0, .5)], 4), Matrix.Rotation(math.pi / 4, 4, "Z"))), "b", (-1.6 + k * 1.05, 0, 1.4)) for k in range(4)] + [(rod(.22, 3.2, .03), "b", (1.6, .5, 0))] + [(box(.28, .05, .34, 0), "w", (-1.5 + k * .6, -.86, .55)) for k in range(6)], "mill")
    home = building(HOME, [(box(5, 3.4, .4, .05), "b", (0, 0, 0))] + [(rod(.22, 2.4, .02), "b", (-1.9 + k * .76, -1.3, .4)) for k in range(6)] + [(box(4.4, 2.2, 2.4, .05), "b", (0, .4, .4)), (box(5.2, 3.6, 1.2, .05, top=(5.2, .2)), "b", (0, 0, 2.8)), (box(3.6, .05, 1.8, 0), "w", (0, -.72, .55))], "home")
    sees = building(SEES, [(box(2.6, 1.8, 1.5, .04), "b", (0, 0, 0)), (box(2.2, .05, .7, 0), "w", (0, -.92, .4))], "sees")
    towers = [building(c, [(box(1.6, 1.6, 6., .04), "b", (0, 0, 0))] + [(box(1.3, .05, .12, 0), "w", (0, -.82, .6 + r * .5)) for r in range(10)], f"b{k}") for k, c in enumerate(SPOTS[:P.BIZ])]
    o3 = lambda c, dx, dy, z: (c[0] + dx, c[1] + dy, zh(c[0], c[1]) + z)
    shots = [("h", (6, -78, 58), (0, 8, 0), 26), ("m1", o3(MILL, -4.2, -10, 6.2), o3(MILL, 0, .4, 1.6), 30), ("m2", o3(MILL, -12, -14, 9), o3(((MILL[0] + HOME[0]) / 2, (MILL[1] + HOME[1]) / 2), 0, 0, 0), 26),
             ("m3", o3(HOME, 4, -12, 6.4), o3(HOME, 0, 0, 1.8), 30), ("m4", o3(HOME, -6, -14, 8), o3(HOME, 0, -3, 1), 28), ("m5", o3(LAKE, 5, -12, 4.5), o3(LAKE, 0, 0, 0), 30),
             ("m6", o3(SEES, 4, -10, 5.5), o3(SEES, 0, 0, 1.2), 30), ("m7", (10, -66, 44), (0, 10, 0), 26), ("m8", (-14, -64, 46), (0, 8, 0), 26),
             ("m9", o3(LAKE, 6, -16, 7), o3(LAKE, 0, 1, 0), 28), ("m10", (14, -96, 70), (0, 14, 0), 24), ("z", (0, -110, 92), (0, 16, 0), 24)]

    def pose(t):
        bought, dying = P.mill(t); s = P.sees(t)
        rivers["cash"].color = (P.cash(t)[1] * 1.001, 0, 0, 1); rivers["sees"].color = (P.on(t, P.c("m6", 2), 1.4) * 1.001, 0, 0, 1)
        for k in range(P.BIZ):
            rivers[f"b{k}"].color = (P.on(t, P.c("m7", 2) + k * .35 - .4, 1.) * 1.001, 0, 0, 1); towers[k].scale = (1, 1, max(.001, out(P.biz(t, k))))
        for j in range(len(WELLS)):
            rivers[f"i{j}"].color = (P.on(t, P.c("m8", j * 2) + .3, 1.) * 1.001, 0, 0, 1); r = 3.4 * out(P.ins2(t, j)); wells[j].scale = (max(.01, r), max(.01, r), 1)
        r = 1.5 + 4.4 * P.float(t); lake.scale = (r, r, 1)
        land.color = (.1 + 1.1 * P.town(t), 0, 0, 1)
        for c_ in lit["mill"].children:
            if c_.active_material and c_.active_material.name.startswith("win"):
                c_.hide_render = dying > .6 and not P.flash(t)
        loc, at, lens = glide(t, clip, shots, 2., .07); shoot(loc, at, lens, max(3., (Vector(loc) - Vector(at)).length / 3.5))
    return pose
