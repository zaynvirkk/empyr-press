"""Berkshire planned in marker on the glass wall of a high office at dusk. Each move is written in white marker on the glass as
it is told and its diagram draws itself, FLOAT ringed in red, while the city lights come on far below and behind the writing."""
from plot import Buffett
from stage import *
from wallkit import FC, KEY, MOVES, TEXT, drawn, plan, reveal, ribbon, sheet_on, shots, steps, writing

EXPOSURE, GRADE = -.1, "AgX - Medium High Contrast"


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(11)
    w = bpy.context.scene.world.node_tree; sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.altitude = 120
    w.links.new(sky.outputs[0], w.nodes["Background"].inputs[0]); w.nodes["Background"].inputs[1].default_value = .55
    az, el = math.radians(205), math.radians(1.2); sky.sun_elevation, sky.sun_rotation = el, math.atan2(-math.cos(az), math.sin(az))

    # the room: dark oak floor, a pale ceiling, a warm light behind the camera on the writing
    add(box(12, 8, .1, 0), solid("floor", "3a2a1e", .35, coat=.4, bump=(20, .05)), None, (0, -4, -.1)); add(box(12, 8, .1, 0), solid("ceil", "cfcac2", .9), None, (0, -4, 3.4))
    for o in (area(260, "ffd7a6", 5, 1.2, (0, -3.2, 3.3), (0, 0, 1.6)), area(60, "ffe2bd", 2, 2, (-3.5, -2, 2.5), (0, 0, 1.6))):
        o.visible_glossy = False
    glass, nd, l = nodes("glass"); p = nd["Principled BSDF"]; p.inputs["Transmission Weight"].default_value = 1.; p.inputs["Roughness"].default_value = .02; p.inputs["IOR"].default_value = 1.45
    lp, tr, mx = nd.new("ShaderNodeLightPath"), nd.new("ShaderNodeBsdfTransparent"), nd.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); l.new(p.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nd["Material Output"].inputs["Surface"])
    add(box(9.6, .012, 3.4, 0), glass, None, (0, .008, 0))
    alu = solid("alu", "9aa0a6", .35, metal=1.)
    for k in range(7):
        add(box(.05, .09, 3.4, .005), alu, None, (-4.8 + k * 1.6, .03, 0))
    add(box(9.6, .1, .06, .005), alu, None, (0, .03, 0)); add(box(9.6, .1, .06, .005), alu, None, (0, .03, 3.34))
    # the sill under the writing: pens, an eraser
    oak = solid("sill", "6b4a30", .4, coat=.5, bump=(40, .05)); add(box(9.6, .34, .05, .006), oak, None, (0, -.19, .8))
    for k, c in enumerate(("f4f2ee", "e2392b", "1d1f22", "f4f2ee")):
        pen = empty(None, (-1.9 + k * .09 + rnd.uniform(0, .03), -.16 - rnd.uniform(0, .08), .865), (0, math.pi / 2, rnd.uniform(-.25, .25))); add(rod(.011, .12, .003, 16), solid(f"pen{k}", "e9e9ea", .3, coat=.5), pen); add(rod(.012, .035, .003, 16), solid(f"cap{k}", c, .3, coat=.6), pen, (0, 0, .12))
    er = empty(None, (1.5, -.16, .85), (0, 0, .15)); add(box(.15, .055, .03, .006), solid("erb", "1d1f22", .4), er); add(box(.15, .055, .014, .003), solid("erf", "6b6e72", .95, bump=(300, .4)), er, (0, 0, -.012))

    # the city below at dusk: towers whose windows light, a haze over the far ones
    win, nd, l = nodes("win"); p = nd["Principled BSDF"]; bk, tc, sx, cb, ad = nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeSeparateXYZ"), nd.new("ShaderNodeCombineXYZ"), nd.new("ShaderNodeMath")
    bk.inputs["Scale"].default_value = 1.; bk.inputs["Mortar Size"].default_value = .35; bk.inputs["Brick Width"].default_value = 2.2; bk.inputs["Row Height"].default_value = 3.4; bk.offset = 0.
    bk.inputs["Color1"].default_value = rgb("0c1018"); bk.inputs["Color2"].default_value = rgb("ffc07a"); bk.inputs["Bias"].default_value = -.45; bk.inputs["Mortar"].default_value = rgb("10151c")
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[0], ad.inputs[0]); l.new(sx.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], bk.inputs["Vector"])
    p.inputs["Base Color"].default_value = rgb("1a2029"); p.inputs["Roughness"].default_value = .3; l.new(bk.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.6
    for k in range(420):
        y = rnd.uniform(260, 2200); x = rnd.uniform(-1, 1) * (300 + y * .9); h = rnd.uniform(25, 120) * (1.8 if rnd.random() < .15 else 1); bw, bd = rnd.uniform(18, 46), rnd.uniform(18, 46)
        add(box(bw, bd, h, 0), win, None, (x, y, -70), (0, 0, rnd.uniform(-.3, .3)))
    add(box(8000, 6000, 1, 0), solid("ground", "141a22", .8), None, (0, 2500, -71))
    haze, nd, l = nodes("haze"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .0005; vol.inputs["Color"].default_value = rgb("c9b8c4")
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(7000, 4400, 400, 0), haze, None, (0, 2400, -75))

    white, red = drawn("marker", "f6f4ef", .35), drawn("redmarker", "e2392b", .35)
    y = -.004; words, strokes = {}, []
    for key, (x0, ztop) in TEXT.items():
        lines = MOVES[key]; f = writing(f"glass_{key}.png", lines, ink=(246, 244, 239), key=KEY.get(key), accent=(226, 57, 43))
        w_ = 1.1; h = w_ * 150 * len(lines) / 1100; o = sheet_on(reveal(f"g{key}", f, len(lines), .35), w_, h, (x0 + w_ / 2, ztop - h / 2), y); words[key] = (o, len(lines))
    f = writing("glass_float.png", ("FLOAT",), size=200, ink=(226, 57, 43), row=260, width=700); words["m5"] = (sheet_on(reveal("gfloat", f, 1, .35), .64, .24, (FC[0] + .02, FC[1]), y), 1)
    plan(lambda beat, a, d, pts, w=.016, r=False, head=0.: strokes.append((beat, a, d, ribbon(pts, w * .75, y - .0005, red if r else white, head))))
    cam = shots(0., 1.5)

    def pose(t):
        for key, (o, n) in words.items():
            o.color = (steps(t, clip, key, n), 0, 0, 1)
        for beat, a, d, o in strokes:
            o.color = ((1.001 if t < clip.t0("m1") else seg(t, clip.t0(beat) + a, clip.t0(beat) + a + d) * 1.001), 0, 0, 1)
        loc, at, lens = glide(t, clip, cam, 1.8, .07); shoot(loc, at, lens, 2.2 if lens < 28 else 1.6)
    return pose
