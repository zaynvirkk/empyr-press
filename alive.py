"""Berkshire's plan on a cork board lying on a pale desk in daylight, and the board coming alive: each deal's paper grows its
building up out of the cork as it is bought (the brick mill from its 1965 share certificate, the stone insurer from its policy,
See's shop from its box lid, a tower from every business's certificate after), and the notes round FLOAT pile up into a tower
of cash that ends taller than everything. The camera looks down on the board from high and steady, the sky in the glass."""
from board import pinboard
from estate import insurer, mill, shop, stacks, tower
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.1, "AgX - Base Contrast"
TOP = .035                                  # the face of the papers above the desk
RING = [(.04 + .13 * math.cos(a), -.7 + .1 * math.sin(a)) for a in np.linspace(0, TAU, 8, endpoint=False)]
INS2 = [(-.64, .46), (.67, .2), (-.66, -.62)]
LAYERS = 26


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(37)
    w = bpy.context.scene.world.node_tree; sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False
    w.links.new(sky.outputs[0], w.nodes["Background"].inputs[0]); w.nodes["Background"].inputs[1].default_value = .45
    L = Vector((-.55, .55, .63)).normalized(); sky.sun_elevation = math.asin(L.z); sky.sun_rotation = math.atan2(L.y, L.x)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.2, math.radians(3.), rgb("fff1dc")[:3]; sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
    add(box(6, 6, .05, .004), solid("desk", "d9ccb6", .45, bump=(30, .03)), None, (0, 0, -.05))
    pose_board, cards = pinboard(clip, P, rnd, empty(None, (0, 0, .03), (-math.pi / 2, 0, 0)))

    grown = []
    def grow(o, at, h, when, turn=0.):
        o.location = (at[0], at[1], TOP); o.rotation_euler.z = turn; o["h"] = h; grown.append((o, when))
        return o
    m_, win = mill(.12); grow(m_, (-.02, .56), .26, lambda t: P.mill(t)[0], .04)
    grow(insurer(.12), (.08, .2), .2, P.ins, -.06)
    grow(shop(.11), (-.08, -.66), .16, lambda t: P.sees(t)[0], .05)
    for k, at in enumerate(RING):
        h = 3.4 + 2.2 * ((k * 5) % 8) / 7; t_, body = tower(k, .08, h); body.color = (.15, 0, 0, 1); grow(t_, at, h * .08 + .02, (lambda t, k=k: P.biz(t, k)), rnd.uniform(-.2, .2))
    for j, at in enumerate(INS2):
        grow(insurer(.075), at, .13, (lambda t, j=j: P.ins2(t, j)), rnd.uniform(-.15, .15))
    cash = stacks("float", LAYERS * 2); cx, cy = .02, -.4

    shots = [("h", (.5, -1.5, 1.2), (0, -.2, .06), 30), ("m1", (.22, .08, .44), (-.03, .56, .05), 34), ("m2", (.36, .3, .5), (.14, .74, .03), 32), ("m3", (.34, -.26, .42), (.07, .2, .07), 34),
             ("m4", (-.14, -.36, .5), (-.28, .12, .03), 32), ("m5", (.3, -.62, .5), (0, -.12, .1), 32), ("m6", (.16, -1.12, .42), (-.06, -.66, .05), 34), ("m7", (.42, -1.35, .62), (.04, -.7, .12), 30),
             ("m8", (.78, -.7, .9), (.2, -.02, .02), 28), ("m9", (-.18, -1.42, .55), (-.3, -.8, .05), 32), ("m10", (.5, -1.65, 1.3), (0, -.2, .08), 30), ("z", (.6, -1.95, 1.6), (0, -.15, .08), 28)]

    def pose(t):
        pose_board(t)
        for o, when in grown:   # each building grows up out of its paper
            k = when(t); o.hide_render = k < .01
            for c in o.children_recursive:
                c.hide_render = k < .01
            o.location.z = TOP - o["h"] * (1 - out(k))
        dying = P.mill(t)[1]
        for o in win:
            o.color = (.25 * (1 - dying), 0, 0, 1)
        f = P.float(t) * (P.ins(t) > .5); n = int(LAYERS * 2 * f); xyz, turn = [], []
        for i in range(LAYERS * 2):
            z, side = divmod(i, 2); r = .35 * math.sin(z * 1.7)   # each layer turned a little, two bricks a layer
            off = Vector((0, (side - .5) * .068, 0)); off.rotate(Matrix.Rotation(r, 3, "Z"))
            xyz.append((cx + off.x, cy + off.y, TOP + .0205 * z) if i < n else (0, 0, -50)); turn.append((0, 0, r))
        cash(xyz, turn, np.ones(len(xyz)))
        loc, at, lens = glide(t, clip, shots, 1.8, .07); shoot(loc, at, lens, 4.)
    return pose
