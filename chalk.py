"""Berkshire taught on the blackboard of an empty lecture hall in afternoon light. Each move is written in chalk as it is told and
its diagram draws itself: a sketch of the mill, the cash taken out of it, the premiums pouring into a circle marked FLOAT in red
chalk, a branch for every business it buys, until the whole board is the plan."""
from plot import Buffett
from stage import *
from wallkit import FC, KEY, MOVES, TEXT, drawn, plan, reveal, ribbon, sheet_on, shots, steps, writing

EXPOSURE, GRADE = -.3, "AgX - Medium High Contrast"
BY = 0.                                 # the board's face


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(6); world("d9d2c4", .3)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 5.5, math.radians(1.), rgb("ffe7c6")[:3]
    sun.rotation_euler = Vector((-1., -.9, .5)).to_track_quat("Z", "Y").to_euler()
    for k in range(3):   # the tall windows' frames, out of shot, throw their bars across the board
        o = add(box(.12, .12, 6, 0), solid("win", "2a2420", .7), None, (-4.5, -3.2 + k * 1.6, -1)); o.visible_camera = False
        o = add(box(.12, 5, .12, 0), solid("win", "2a2420", .7), None, (-4.5, -1.2, .5 + k * 1.5)); o.visible_camera = False
    area(120, "eef2f8", 6, 1, (0, -3, 4.2), (0, 0, 1.6))
    plaster, wood = solid("plaster", "e6dccb", .85, bump=(6, .08)), solid("wood", "6b4428", .45, coat=.3, bump=(30, .1))
    add(box(14, .2, 5, 0), plaster, None, (0, .2, 0)); add(box(14, .06, 1.0, .01), wood, None, (0, .08, 0)); add(box(14, 8, .1, 0), solid("floor", "5a3a24", .4, coat=.4, bump=(20, .05)), None, (0, -3, -.1))
    slate, nd, l = nodes("slate"); p = nd["Principled BSDF"]; nz, nz2, rp = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = 3.; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 2.; nz2.inputs["Scale"].default_value = 400.
    mx = nd.new("ShaderNodeMath"); mx.operation = "ADD"; l.new(nz.outputs["Fac"], mx.inputs[0]); l.new(nz2.outputs["Fac"], mx.inputs[1]); l.new(mx.outputs[0], rp.inputs["Fac"])
    rp.color_ramp.elements[0].position = .9; rp.color_ramp.elements[0].color = rgb("1f2b26"); rp.color_ramp.elements[1].position = 1.35 / 1.5; rp.color_ramp.elements[1].color = rgb("3b4842")   # old eraser marks
    rp.color_ramp.elements[1].position = 1.; l.new(rp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .85
    add(box(6.4, .04, 2.0, .005), slate, None, (0, BY + .02, .92))
    for x, z, w, h in ((0, .9, 6.6, .06), (0, 2.92, 6.6, .06), (-3.24, .9, .06, 2.08), (3.24, .9, .06, 2.08)):
        add(box(w, .07, h, .01), wood, None, (x, BY + .01, z))
    add(box(6.4, .14, .03, .005), wood, None, (0, BY - .06, .88))
    chalkm = solid("chalkstick", "f1eee6", .9, bump=(200, .3))
    for k in range(5):
        add(rod(.006, .07, .002, 10), chalkm if k != 2 else solid("redchalk", "c8473c", .9, bump=(200, .3)), None, (-1.6 + k * .09 + rnd.uniform(0, .05), BY - .06, .915), (0, math.pi / 2, rnd.uniform(-.3, .3)))
    er = empty(None, (1.4, BY - .06, .91), (0, 0, .2)); add(box(.16, .06, .025, .005), solid("erwood", "c49a68", .5), er); add(box(.16, .06, .012, .003), solid("felt", "2a2a2c", .95, bump=(300, .4)), er, (0, 0, -.012))
    dust, nd, l = nodes("dust"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .015; vol.inputs["Anisotropy"].default_value = .55
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(9, 3, 3.6, 0), dust, None, (0, -1.6, 0))

    white, red = drawn("chalk", "eeebe3", .95, dry=.36), drawn("redline", "d24a3c", .95, dry=.36)
    y = BY - .002; words, strokes = {}, []
    for key, (x0, ztop) in TEXT.items():
        lines = MOVES[key]; f = writing(f"chalk_{key}.png", lines, ink=(238, 235, 227), key=KEY.get(key), accent=(214, 80, 66), chalk=True)
        w = 1.1; h = w * 150 * len(lines) / 1100; o = sheet_on(reveal(f"w{key}", f, len(lines), .95), w, h, (x0 + w / 2, ztop - h / 2), y); words[key] = (o, len(lines))
    f = writing("chalk_float.png", ("FLOAT",), size=200, ink=(214, 80, 66), row=260, width=700, chalk=True); fl = sheet_on(reveal("wfloat", f, 1, .95), .64, .24, (FC[0] + .02, FC[1]), y); words["m5"] = (fl, 1)

    plan(lambda beat, a, d, pts, w=.016, r=False, head=0.: strokes.append((beat, a, d, ribbon(pts, w, y - .0005, red if r else white, head))))

    cam = shots(BY)

    def pose(t):
        for key, (o, n) in words.items():
            o.color = (steps(t, clip, key, n), 0, 0, 1)
        for beat, a, d, o in strokes:
            o.color = ((1.001 if t < clip.t0("m1") else seg(t, clip.t0(beat) + a, clip.t0(beat) + a + d) * 1.001), 0, 0, 1)
        loc, at, lens = glide(t, clip, cam, 1.8, .07); shoot(loc, at, lens, 3.2 if lens < 28 else 2.4)
    return pose
