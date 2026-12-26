"""Berkshire as a tower in a city at golden hour, its front cut away so every floor shows. It starts as one brick mill floor whose
lamps go out; each move lands a new floor on top (the insurer's office, the candy kitchen, a stock room for every business after),
while the cash sinks into a vault under the street that fills as the float grows, until the tower stands over the city."""
from goods import shelf
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.25, "AgX - Medium High Contrast"
W, D, FH = 14., 9., 3.6                # the tower's width, depth and storey height
FLOORS = ["mill", "ins", "sees"] + [f"b{k}" for k in range(8)] + [f"i{j}" for j in range(3)]


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(7)
    w = bpy.context.scene.world.node_tree; sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation, sky.sun_rotation, sky.altitude = math.radians(9), math.radians(235), 50
    w.links.new(sky.outputs[0], w.nodes["Background"].inputs[0]); w.nodes["Background"].inputs[1].default_value = .3; sky.sun_disc = False
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 5., math.radians(.8), rgb("ffc68a")[:3]
    sun.rotation_euler = (math.radians(81), 0, math.radians(235 - 90))

    # the city round it: streets, pavements, blocks of offices with their windows
    add(box(600, 400, .2, 0), solid("road", "3a3a3c", .75, bump=(4, .1)), None, (0, 199.6, -.2))   # the street, cut along y = -0.4 like a drawing's section
    add(box(W + 8, D + 4.4, .25, .03), solid("pave", "b9b2a6", .7, bump=(6, .15)), None, (0, (D + 4.4) / 2 - .4, -.2))
    soil = solid("soil", "5a4636", .9, bump=(1.5, .6)); vz = -6.
    for sx, sy, sz, cx, cy, cz in ((180, 300, 60, -90 - W / 2 - 1, 149.6, -60.2), (180, 300, 60, 90 + W / 2 + 1, 149.6, -60.2), (W + 2, 300, 53.8, 0, 149.6, -60.2),
                                   (W + 2, 300 - D - 1, 6.2, 0, D + .6 + (300 - D - 1) / 2, vz - .4)):
        add(box(sx, sy, sz, 0), soil, None, (cx, cy, cz))
    def bricks(name, c1, c2, mortar, bw, bh, rough):
        m, nd, l = nodes(name); p = nd["Principled BSDF"]; bk, tc = nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexCoord"); sx_, cb, ad = nd.new("ShaderNodeSeparateXYZ"), nd.new("ShaderNodeCombineXYZ"), nd.new("ShaderNodeMath")
        bk.inputs["Scale"].default_value = 1.; bk.inputs["Mortar Size"].default_value = .22 * bh / 3.6 if bh > 1 else .006; bk.inputs["Brick Width"].default_value = bw; bk.inputs["Row Height"].default_value = bh
        bk.inputs["Color1"].default_value = rgb(c1); bk.inputs["Color2"].default_value = rgb(c2); bk.inputs["Mortar"].default_value = rgb(mortar)
        l.new(tc.outputs["Object"], sx_.inputs[0]); l.new(sx_.outputs[0], ad.inputs[0]); l.new(sx_.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx_.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], bk.inputs["Vector"])
        l.new(bk.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
        if bh < 1:
            bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .4; l.new(bk.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
        else:
            p.inputs["Coat Weight"].default_value = .5
        return m
    win = bricks("facade", "2a3138", "3a434b", "c9c1b4", 1.6, 3.6, .25)
    for k in range(70):
        a = rnd.uniform(0, TAU); r = rnd.uniform(34, 160); x, y = r * math.cos(a), r * math.sin(a) + 40
        if y < -10 and abs(x) < 50:
            continue
        hgt = rnd.uniform(10, 46) * (1.25 if r > 80 else .85); bw, bd = rnd.uniform(14, 26), rnd.uniform(14, 26)
        b_ = add(box(bw, bd, hgt, .05), win, None, (x, y, 0)); b_.rotation_euler.z = rnd.choice((0, .02, -.03))
        add(box(bw - 1, bd - 1, .8, .05), solid("parapet", "5b5650", .6), None, (x, y, hgt))
    trees = [(x, y) for x in (-W / 2 - 6, W / 2 + 6) for y in np.arange(-6, D + 4, 5)]
    for x, y in trees:
        add(rod(.12, 2.5, .02, 8), solid("trunk", "4a3a2c", .8), None, (x, y, 0)); add(ball(1.6, (1, 1, 1.2), 16), solid("leaf", "4c6b3a", .8, bump=(3, .6)), None, (x, y, 3.4), smooth=True)

    # the tower: a steel frame with glass sides; each floor a room open to the street
    frame, slab, glassm = solid("frame", "d7d2c8", .35), solid("slab", "c8c2b6", .6), solid("glassside", "6d7f88", .05, metal=1.)
    brick, plaster, iron, cloth, steel = bricks("brick", "6e3322", "8a4530", "b9aa96", .25, .075, .85), solid("plaster", "ece4d6", .8), solid("iron", "2f3a33", .45, coat=.2), solid("cloth", "efe6d2", .85, bump=(40, .15)), solid("steel", "c4c8cc", .2, metal=1.)
    wood, copper, crate = solid("wood", "6e4a2e", .45, coat=.4), solid("copper", "c97a4e", .2, metal=1.), solid("crate", "b08a5a", .75, bump=(20, .2))
    goods = shelf(steel); fl, lights = {}, {}
    warp, nd, l = nodes("warp"); wp = nd["Principled BSDF"]; wv = nd.new("ShaderNodeTexWave"); wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 180.; l.new(wv.outputs["Fac"], wp.inputs["Alpha"]); wp.inputs["Base Color"].default_value = rgb("f2ead8")
    for i, name in enumerate(FLOORS):
        g = empty(None, (0, 0, i * FH)); fl[name] = g; inner = brick if name == "mill" else plaster
        add(box(W, D, .3, .02), slab, g, (0, D / 2, 0)); add(box(W, .3, FH, .02), inner, g, (0, D - .15, 0))
        for sx in (-1, 1):
            add(box(.3, D, FH, .02), glassm if name != "mill" else brick, g, (sx * (W / 2 - .15), D / 2, 0))
            add(box(.5, .5, FH, .03), frame, g, (sx * (W / 2 + .1), .2, 0))
        add(box(W + .7, .55, .3, .02), frame, g, (0, .1, FH - .3))
        warm = area(0, "ffd9a8", W - 2, D - 2, (0, D / 2, FH - .35), (0, D / 2, 0)); warm.parent = g; warm.location = (0, D / 2, FH - .35); lights[name] = warm
        if name == "mill":
            for x in (-4.2, 0, 4.2):
                for y in (2.6, 6.2):
                    lg = empty(g, (x, y, .3))
                    for sx in (-1.15, 1.15):
                        add(box(.14, 1.6, .14, .02), iron, lg, (sx, 0, 0)); add(box(.12, .12, 2.1, .02), iron, lg, (sx, -.7, 0)); add(box(.12, .12, 2.1, .02), iron, lg, (sx, .7, 0))
                        add(box(.12, 1.5, .12, .02), iron, lg, (sx, 0, 2.0))
                    add(box(2.4, .14, .14, .02), iron, lg, (0, .7, 2.0)); add(box(2.4, .14, .14, .02), iron, lg, (0, -.7, 1.0))
                    add(box(2.1, 1.3, .004, 0), warp, lg, (0, 0, 1.55), (math.radians(-28), 0, 0))
                    add(rod(.16, 2.2, .02), cloth, lg, (-1.1, .72, 1.75), (0, math.pi / 2, 0), smooth=True); add(rod(.3, 2.2, .03), cloth, lg, (-1.1, -.82, .75), (0, math.pi / 2, 0), smooth=True)
                    add(rod(.55, .08, .02, 40), iron, lg, (1.3, -.3, .9), (0, math.pi / 2, 0), smooth=True)
        elif name.startswith("i") or name == "ins":
            for x in (-4.5, -1.5, 1.5, 4.5):
                for y in (2.4, 5.6):
                    dg = empty(g, (x, y, .3)); add(box(2., .9, .06, .01), wood, dg, (0, 0, .72))
                    for sx in (-.9, .9):
                        add(box(.06, .8, .72, .01), wood, dg, (sx, 0, 0))
                    add(box(.45, .35, .15, .03), solid("typer", "1d1d1f", .35, coat=.5), dg, (-.4, 0, .78)); add(box(.32, .42, .22, .005), solid("paper", "f2eee4", .9), dg, (.45, 0, .78))
                    add(lathe([(0, 0), (.1, 0), (.03, .05), (.03, .35), (.2, .45), (.1, .5)], 16), solid("shade", "1f5a3a", .3, coat=.5), dg, (.8, .25, .78))
            for x in np.arange(-6., 6.5, 1.):
                add(box(.85, .7, 1.7, .03), solid("cab", "5f6f62", .45, coat=.3), g, (x, D - .7, .3))
        elif name == "sees":
            for x in (-4.5, -1.5, 1.5, 4.5):
                add(lathe([(0, 0), (.85, .05), (1.05, .6), (1.1, 1.2), (1.0, 1.25), (0, 1.25)], 40), copper, g, (x, 3., .3), smooth=True); add(rod(.08, 1.2, .02, 8), steel, g, (x, 3., 1.5))
            for x in np.arange(-5.5, 6, 1.1):
                for z in range(3):
                    bx = empty(g, (x, 6.8, .3 + z * .5)); bx.scale = (.42, .42, .42)
                    for me_, m_, loc in goods[0]:
                        add(me_, m_, bx, loc)
        else:
            k = int(name[1:]); item = goods[k + 1]
            for x in (-4.6, -1.55, 1.55, 4.6):
                for y in (2.4, 5.9):
                    it = empty(g, (x, y, .3)); it.scale = (.75, .75, .75); it.rotation_euler.z = rnd.normal(0, .15)
                    for me_, m_, loc in item:
                        add(me_, m_, it, loc, smooth=True)
            for x in np.arange(-6, 6.5, 1.3):
                add(box(1.1, 1.1, 1.1, .02), crate, g, (x, D - .9, .3))
        g["k"] = i
    roof = empty(None, (0, 0, 0)); add(box(W + 1, D + 1, .6, .04), frame, roof, (0, D / 2, 0))
    sign = add(letters("BERKSHIRE", 1.5, .25), solid("signwhite", "f4efe6", .3, glow=1.2), roof, (0, .4, .7))

    # the vault under the street: cut open, cash stacked on steel shelving
    add(box(W + 2, D + 1, .4, .02), solid("conc", "9a978f", .55), None, (0, D / 2, vz - .4))
    for sx in (-1, 1):
        add(box(.6, D + 1, 5.8, .02), solid("vwall", "8c9196", .4, metal=1.), None, (sx * (W / 2 + .7), D / 2, vz))
    add(box(W + 2, .6, 5.8, .02), solid("vwall2", "8c9196", .4, metal=1.), None, (0, D + .2, vz))
    vd = empty(None, (-W / 2 + .5, D - .3, vz)); add(rod(2.2, .6, .08, 64), steel, vd, (2.2, 0, 2.4), (math.pi / 2, 0, 0), smooth=True)
    vlight = area(0, "eef4ff", W, D, (0, D / 2, -.9), (0, D / 2, vz))
    cash, band = solid("cash", "9fb38a", .7, bump=(30, .1)), solid("band", "e9e2cf", .6); bun = join((box(.6, .26, .12, .01), (0, 0, 0)), (box(.12, .27, .125, .005), (0, 0, 0)))
    slots = np.array([(x + .66 * i, y + .3 * j, vz + h * .125) for x, y in ((-6, 1.2), (-1.5, 1.2), (3, 1.2), (-6, 4.6), (-1.5, 4.6), (3, 4.6)) for i in range(5) for j in range(9) for h in range(30)])
    slots = slots[np.argsort(slots[:, 2] + rnd.uniform(0, .3, len(slots)))]; heap = crowd("vaultcash", [(bun, cash)], len(slots)); turns = np.c_[np.zeros(len(slots)), np.zeros(len(slots)), rnd.normal(0, .04, len(slots))]

    def floor_on(name, t):
        if name in ("mill", "ins", "sees"):
            return {"mill": P.mill(t)[0], "ins": P.ins(t), "sees": P.sees(t)[0]}[name]
        return P.biz(t, int(name[1:])) if name[0] == "b" else P.ins2(t, int(name[1:]))

    top = lambda n: (n + .5) * FH
    shots = [("h", (15, -44, 23), (0, 4, 23), 26), ("m1", (6, -10, 3.2), (-1, 4, 1.4), 24), ("m2", (-5, -9, 1.2), (0, 4, -3.6), 26), ("m3", (8, -14, 6.4), (0, 4, top(1)), 28),
             ("m4", (-5, -7.5, 5.6), (1, 4, top(1) - .6), 24), ("m5", (4, -10, -1.5), (-1, 4, -4.2), 24), ("m6", (7, -11, 9.5), (-1, 4, top(2) - .5), 26), ("m7", (22, -40, 16), (0, 6, 24), 32),
             ("m8", (-14, -26, 40), (0, 5, top(12)), 30), ("m9", (10, -16, -1), (0, 4, -3.4), 24), ("m10", (16, -47, 24), (0, 4, 23), 26), ("z", (18, -52, 25), (0, 4, 23), 26)]

    def pose(t):
        bought, dying = P.mill(t); w_ = P.float(t); b = P.ins(t); peak = FH
        for name in FLOORS:
            on = floor_on(name, t); g = fl[name]; k = g["k"]; show(g, on > .01); g.location.z = k * FH + 26 * (1 - out(on)) ** 2
            lights[name].data.energy = 900 * on * ((1 - dying) if name == "mill" else 1.)
            if on > .01:
                peak = max(peak, g.location.z + FH)
        roof.location.z = peak
        vlight.data.energy = 700 * max(b, P.cash(t)[0]); vis = (np.arange(len(slots)) < int(len(slots) * min(1., .04 * P.cash(t)[1] + w_))).astype(np.float32); heap(slots, turns, vis)
        vd.rotation_euler.z = math.radians(-95 * out(P.on(t, P.c("m2", 3), 1.4)))
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 5.6 if lens < 30 else 4.)
    return pose
