"""Berkshire as one long building in afternoon sun, cut open like a doll's house: the brick mill hall whose lamps go out, the insurer's
office filling with desks and files, a vault behind a round steel door filling with bundles of cash (the float), and a marble hall
where each business he buys is lit in its own glass case. The camera walks through the rooms, the roof lifting away to show it all."""
from goods import shelf
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.1, "AgX - Medium High Contrast"
X, H = 6., 6.2                         # half the width, wall height
ROOM = {"mill": (0., 16.), "office": (16., 30.), "vault": (30., 40.), "hall": (40., 62.)}
LOOMS = [(x, y) for y in (3.4, 7.6, 11.8) for x in (-3.4, 0., 3.4)]
CASES = [(x, y) for y in (45., 50.5, 56.) for x in (-3.4, 0., 3.4)]


def build(clip):
    P = Buffett(clip); world("a9c4e0", .8)
    add(mesh([(-300, -300, -.21), (300, -300, -.21), (300, 300, -.21), (-300, 300, -.21)], [(0, 1, 2, 3)]), solid("paving", "b3ab9c", .8, bump=(2, .15))); rnd = np.random.default_rng(11)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 9., math.radians(.6), rgb("ffe9c8")[:3]
    sun.rotation_euler = Vector((-1., .35, 1.05)).to_track_quat("Z", "Y").to_euler()  # low from the left, through the windows
    brick, plaster, panel, steelw, marble = solid("brick", "8f4a32", .85, bump=(3, .5)), solid("plaster", "e6dccb", .8), solid("panel", "5b3b22", .4, coat=.3), solid("vaultwall", "8c9196", .4, metal=1.), solid("marble", "efebe4", .12, coat=.6)
    wood, park, conc, floorm = solid("planks", "7a5232", .6, bump=(6, .3)), solid("parquet", "4a2e1a", .25, coat=.5), solid("concrete", "a7a49e", .5), solid("marblefloor", "e8e2d8", .06, coat=.8)
    iron, cloth, steel, green = solid("iron", "2f3a33", .45, coat=.2), solid("cloth", "efe6d2", .85, bump=(40, .15)), solid("steel", "c4c8cc", .2, metal=1.), solid("cab", "5f6f62", .45, coat=.3)
    WALL = {"mill": brick, "office": plaster, "vault": steelw, "hall": marble}; FLOOR = {"mill": wood, "office": park, "vault": conc, "hall": floorm}
    lid = empty(None, (0, 0, 0))   # what lifts away for the cut-open views: the roof, the near wall, the front
    for name, (a, b) in ROOM.items():
        L = b - a; add(box(2 * X, L, .2, .02), FLOOR[name], None, (0, (a + b) / 2, -.2))
        for y0 in np.arange(a, b, 3.):  # the window wall: piers, sills and heads
            add(box(.5, .9, H, .02), WALL[name], None, (-X, y0 + .45, 0)); add(box(.5, 2.1, 1., .02), WALL[name], None, (-X, y0 + 1.95, 0)); add(box(.5, 2.1, 1.4, .02), WALL[name], None, (-X, y0 + 1.95, H - 1.4))
        add(box(.5, L, H, .02), WALL[name], lid, (X, (a + b) / 2, 0))
        for y in (a,) if a else ():
            add(box(X - 1.5, .5, H, .02), WALL[name], None, (-X + (X - 1.5) / 2 + .25, y, 0)); add(box(X - 1.5, .5, H, .02), WALL[name], None, (X - (X - 1.5) / 2 - .25, y, 0)); add(box(3., .5, H - 3.6, .02), WALL[name], None, (0, y, 3.6))
    add(box(2 * X + .5, .5, H, .02), brick, lid, (0, 0, 0)); add(box(2 * X + .5, .5, H, .02), marble, None, (0, 62, 0))
    add(box(2 * X + .9, 62.6, .4, .05), solid("roof", "3b3f44", .7), lid, (0, 31, H))
    for y in np.arange(1.5, 62, 3.):
        add(box(2 * X, .35, .5, .02), solid("beam", "3a2a1e", .7), lid, (0, y, H - .5))
    haze, nd, l = nodes("haze"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .012; vol.inputs["Anisotropy"].default_value = .6; vol.inputs["Color"].default_value = (1, 1, 1, 1)
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(2 * X - .6, 61.4, H - .2, 0), haze, None, (0, 31, .05))   # dust in the sun

    # the mill hall: looms under hanging lamps
    rolls, lamps = [], []
    for x, y in LOOMS:
        g = empty(None, (x, y, 0))
        for sx in (-1.15, 1.15):
            add(box(.18, 2.0, 1.5, .03), iron, g, (sx, 0, 0))
        add(box(2.5, .2, .2, .03), iron, g, (0, .9, 1.45)); add(box(2.2, 1.7, .03, 0), cloth, g, (0, -.1, 1.0), (math.radians(-12), 0, 0))
        rolls.append(add(rod(.36, 2.2, .03), cloth, g, (-1.1, -.95, .85), (0, math.pi / 2, 0), smooth=True)); add(rod(.12, 2.4, .02), steel, g, (-1.2, .85, 1.25), (0, math.pi / 2, 0))
        bulb = solid(f"bulb{len(lamps)}", "ffd29a", glow=0.); add(lathe([(0, 0), (.45, 0), (.12, .35), (0, .4)], 24), iron, None, (x, y, H - 1.6)); add(ball(.13, u=12), bulb, None, (x, y, H - 1.58))
        add(rod(.015, 1.2, 0, 6), iron, None, (x, y, H - 1.2)); lamps.append((bulb, lamp(0, "ffc98a", .2, (x, y, H - 1.75))))

    # the insurer's office: desks with paper, files along the wall
    desks = []
    for k in range(6):
        for x in (-3., 1.2):
            g = empty(None, (x, 17.8 + k * 1.95, 0)); add(box(1.8, .85, .06, .01), panel, g, (0, 0, .74))
            for sx in (-.82, .82):
                add(box(.06, .75, .74, .01), panel, g, (sx, 0, 0))
            add(box(.5, .4, .16, .03), solid("typer", "1d1d1f", .35, coat=.5), g, (-.3, 0, .8)); pile = add(box(.3, .4, .25, .005), solid("paper", "f2eee4", .9), g, (.45, .05, .8))
            add(lathe([(0, 0), (.1, 0), (.03, .05), (.03, .35), (.2, .45), (.1, .5)], 16), solid("lampshade", "1f5a3a", .3, coat=.5), g, (.75, .25, .8)); desks.append((g, pile, k))
    files = []
    for y in np.arange(16.8, 29.6, .95):
        g = empty(None, (X - .6, y, 0)); add(box(.7, .85, 1.6, .03), green, g)
        for d in range(4):
            add(box(.05, .7, .3, .02), green, g, (-.37, 0, .12 + d * .38)); add(box(.04, .2, .04, .01), steel, g, (-.41, 0, .3 + d * .38))
        files.append(g)

    office = [area(0, "ffe2b8", 1.2, 1.2, (x, y, H - .6), (x, y, 0)) for x in (-2.6, 1.6) for y in (19.5, 23.5, 27.5)]
    vault = [area(0, "eef4ff", .4, 8, (x, 35, H - .5), (x, 35, 0)) for x in (-3, 3)]
    hall = area(0, "fff4e6", 10, 18, (0, 51, H - .5), (0, 51, 0))
    # the vault: a round door standing open, shelves of cash
    vd = empty(None, (-1.5, 30.1, 0)); add(rod(1.75, .55, .08, 64), steel, vd, (1.75, 0, 1.75), (math.pi / 2, 0, 0), smooth=True)
    for a in range(12):
        add(rod(.09, .8, .02, 12), steel, vd, (1.75 + 1.45 * math.cos(TAU * a / 12), -.2, 1.75 + 1.45 * math.sin(TAU * a / 12)), (math.pi / 2, 0, 0))
    vd.rotation_euler.z = math.radians(-100)
    stack = solid("cash", "9fb38a", .7, bump=(30, .1)); band = solid("band", "e9e2cf", .6); bun = join((box(.6, .26, .12, .01), (0, 0, 0)), (box(.12, .27, .125, .005), (0, 0, 0)))
    for x in (-X + .9, X - .9):
        for zz in (.4, 1.2, 2.0, 2.8):
            add(box(.9, 9., .06, .01), steel, None, (x, 35, zz - .06))
    slots = [(x + rnd.uniform(-.25, .25), y, zz + .01 + h * .125) for x in (-X + .9, X - .9) for zz in (.4, 1.2, 2.0, 2.8) for y in np.arange(31, 39.4, .32) for h in range(4)]
    slots += [(px + i * .62, py + j * .28, h * .125) for px, py in ((-1.7, 33), (.3, 33), (-1.7, 36), (.3, 36)) for i in range(3) for j in range(5) for h in range(12)]
    slots = np.array(slots); order = np.argsort(slots[:, 2] + rnd.uniform(0, .2, len(slots))); slots = slots[order]; cash = crowd("cash", [(bun, stack)], len(slots))
    turns = np.c_[np.zeros(len(slots)), np.zeros(len(slots)), rnd.normal(0, .04, len(slots))]

    # the hall: a glass case for each business, each with its own light
    goods = shelf(steel); glassm, nd, l = nodes("glass"); gp = nd["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.; gp.inputs["Roughness"].default_value = .02
    lp, mx, tr = nd.new("ShaderNodeLightPath"), nd.new("ShaderNodeMixShader"), nd.new("ShaderNodeBsdfTransparent"); l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); l.new(gp.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nd["Material Output"].inputs["Surface"])
    cases = []
    for k, (x, y) in enumerate(CASES):
        add(box(1.6, 1.6, 1.0, .03), solid("plinth", "2b2b2d", .3, coat=.6), None, (x, y, 0)); add(box(1.5, 1.5, 1.4, .01), glassm, None, (x, y, 1.0))
        g = empty(None, (x, y, 1.02)); g.scale = (.55, .55, .55)
        for me_, m_, loc in goods[k]:
            add(me_, m_, g, loc, smooth=True)
        cases.append((g, spot(0, "fff1dc", 22, .15, (x, y, H - .3), (x, y, 1))))

    def lift(t):
        open_ = {"h", "m8", "m9", "m10", "z"}; T = [("h", 0.)] + [(b, clip.t0(b)) for b in ("m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8", "m9", "m10", "z")]
        i = max(k for k, (_, x) in enumerate(T) if t >= x); now = T[i][0] in open_; was = T[i - 1][0] in open_ if i else now; k = io(seg(t, T[i][1], T[i][1] + 1.6))
        return lerp(float(was), float(now), k)
    shots = [("h", (11, -17, 30), (0, 30, 0), 28), ("m1", (4.4, .8, 3.2), (-1.2, 10, .9), 22), ("m2", (1.5, 6, 1.9), (0, 17, 2.1), 24), ("m3", (3.2, 17.2, 2.1), (-2, 28, 1.3), 22),
             ("m4", (-3.6, 19.2, 2.8), (2.5, 26, .9), 26), ("m5", (.5, 25.2, 1.9), (0, 36, 1.3), 26), ("m6", (2.3, 41.6, 2.3), (-3.4, 45, 1.3), 30), ("m7", (4.2, 41, 4.2), (-1, 55, .8), 22),
             ("m8", (8, 8, 17), (0, 23, 0), 26), ("m9", (6, 27, 15), (0, 35, 0), 28), ("m10", (11, -15, 28), (0, 30, 0), 28), ("z", (12, -19, 32), (0, 31, 0), 28)]

    def pose(t):
        bought, dying = P.mill(t); s, back = P.sees(t); b = P.ins(t); cust = P.customers(t); w = P.float(t)
        up = lift(t); lid.location.z = 40 * up; vol.inputs["Density"].default_value = .012 * (1 - up); bpy.context.scene.view_settings.exposure = lerp(.55, -.2, up)
        for a_ in office:
            a_.data.energy = 260 * b
        for a_ in vault:
            a_.data.energy = 260 * b
        hall.data.energy = 900 * s
        for (bulb, lp_), r in zip(lamps, rolls):
            on = (1 - dying) if not P.flash(t) else 0.; bulb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 30 * on; lp_.data.energy = 220 * on; r.rotation_euler.x = -t * .6 * on
        more = [P.ins2(t, j) for j in range(P.INS2)]
        for g, pile, k in desks:
            on = b if k < 3 else more[k - 3]; g.location.z = -1.2 * (1 - out(on)); g.hide_render = on < .01
            for c in g.children:
                c.hide_render = on < .01
            pile.scale.z = .2 + 1.6 * cust
        for i, g in enumerate(files):
            on = P.on(t, P.t0("m4") + .5 + i * .12, .6); g.hide_render = on < .01; g.scale.z = max(.01, out(on))
            for c in g.children:
                c.hide_render = on < .01
        n = len(slots); vis = np.arange(n) < int(n * w * (P.invest(t) * .3 + .7) if b > .5 else 0); cash(slots, turns, vis.astype(np.float32))
        vd.rotation_euler.z = math.radians(-100 * out(P.on(t, P.c("m5", 1), 1.2)))
        for k, (g, sp_) in enumerate(cases):
            on = s if k == 0 else P.biz(t, k - 1); sp_.data.energy = 1800 * on; g.location.z = 1.02 + .6 * (1 - out(on)); g.hide_render = on < .01
            for c in g.children:
                c.hide_render = on < .01
        loc, at, lens = glide(t, clip, shots, 2., .07); shoot(loc, at, lens, 2.8 if lens < 28 else 2.)
    return pose
