"""Berkshire's plan on a cork board at night, and the money on the desk in front of it casting the empire up the cork as a skyline of
shadows. A low lamp on the desk throws everything onto the board: a brick and a pencil become the mill and its chimney, a stack
of books the insurer, a chocolate box the shop; coins stack up into towers for every business bought, and bricks of bank notes
pile into the tallest tower of all as the float grows."""
from board import BH, pinboard
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.1, "AgX - Medium High Contrast"
DZ = -1.2                                   # the desk top; the board stands on it against the wall
LIGHT = Vector((0., -1.95, DZ + .012))
COINS = 150                                 # the tallest coin column
YC = -1.3                                   # where the coins stand: a third of the way from the lamp to the board
STACKS = [(-.66, .55), (.12, .75), (.6, .5), (-.28, .85), (.36, .62), (-.52, .45), (.7, .7), (-.06, .95)]   # each column's shadow: across the board, and how high


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(23); world("141820", .25)
    l = bpy.data.lights.new("lamp", "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = 320., rgb("ffcf96")[:3], .004, math.radians(120), .6
    lo = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(lo); aim(lo, LIGHT, (0, 0, -.35))
    area(14, "9fb4d6", 3, 2, (-1.6, -2.4, 1.4), (0, 0, -.3)).visible_glossy = False          # cold night from a window
    area(6, "ffcf96", 1, 1, (.6, -2.6, -.6), (0, -1.4, DZ))
    add(box(8, .2, 6, 0), solid("wall", "2b2f33", .85, bump=(6, .1)), None, (0, .15, -3)); add(box(3.2, 2.6, .05, .004), solid("desk", "4a2c18", .3, coat=.6, bump=(40, .04)), None, (0, -1.2, DZ - .05))
    pose_board, cards = pinboard(clip, P, rnd, empty(None, (0, 0, DZ + BH / 2 + .07)))
    for o in (add(ball(.012, u=16), solid("bulb", "ffe2b8", glow=60.), None, LIGHT), add(rod(.02, .01, .003, 24), solid("lampbase", "222222", .3, metal=1.), None, LIGHT - Vector((0, 0, .022)))):
        o.visible_shadow = False

    # the things on the desk: each slides in from the camera's side as it is bought
    items = []
    def thing(at, rot=0.):
        e = empty(None, (at[0], at[1], DZ), (0, 0, rot)); e["at"] = Vector(e.location); items.append(e)
        return e
    millo = thing((-.16, -1.2)); add(box(.215, .065, .102, .004), solid("brick", "6a2a1b", .85, bump=(120, .4)), millo, rot=(0, 0, 0))
    pen = add(rod(.0045, .19, .001, 12), solid("pencil", "2a2a2a", .4), millo, (.07, 0, .1)); add(box(.215, .065, .002, 0), solid("mortar", "a39b8d", .9), millo, (0, 0, .1))
    for k in range(3):   # three folded cards make its saw-tooth roof
        add(mesh([(-.03, -.03, 0), (.03, -.03, 0), (.03, .03, 0), (-.03, .03, 0), (.03, -.03, .04), (.03, .03, .04)], [(0, 1, 2, 3), (0, 4, 5, 3), (1, 4, 0), (2, 5, 4, 1), (3, 5, 2)]), solid(f"roof{k}", "8f8a82", .7), millo, (-.07 + k * .055, 0, .102))
    ins = thing((.02, -1.25), .05); book = [("6b2a24", .17, .12, .035), ("2c3e50", .15, .11, .03), ("3f4a3c", .13, .1, .03), ("e8e1d0", .11, .085, .025)]
    z = 0
    for c, w, d, h in book:
        add(box(w, d, h, .003), solid(f"book{c}", c, .5), ins, (0, 0, z)); z += h
    for k in range(4):
        add(rod(.005, .07, .001, 10), solid("colm", "e8e1d0", .5), ins, (-.03 + k * .02, -.03, z))
    add(box(.11, .07, .012, .002), solid("pedi", "e8e1d0", .5), ins, (0, 0, z + .07))
    sees = thing((.17, -1.2), -.08); add(box(.2, .12, .055, .004), solid("seesbox", "f4efe6", .4, coat=.4), sees); add(box(.205, .125, .02, .004), solid("seeslid", "22201e", .4, coat=.5), sees, (0, 0, .05))
    rib = solid("ribbon", "c8102e", .35, coat=.5); add(box(.015, .127, .003, 0), rib, sees, (0, 0, .07)); add(box(.207, .015, .003, 0), rib, sees, (0, 0, .07))
    for s_ in (-1, 1):
        add(ball(.018, (1.4, .5, 1), 12), rib, sees, (s_ * .018, 0, .085), (0, s_ * .5, 0))
    coin = rod(.016, .0022, .0005, 24); cm = solid("coin", "c9a55a", .3, metal=1., bump=(800, .2)); coins = crowd("coins", [(coin, cm)], COINS * len(STACKS))
    notes = __import__("estate").stacks("float", 14)
    for o in items:
        o.location = Vector(o["at"]) + Vector((0, -2, 0))

    shots = [("h", (.3, -2.3, -1.1), (-.05, 0, -.78), 24), ("m1", (-.42, -2.05, -1.0), (-.2, 0, -.75), 32), ("m2", (-.1, -1.95, -1.02), (-.25, 0, -.85), 30), ("m3", (.3, -2.0, -1.0), (.1, 0, -.75), 32),
             ("m4", (.05, -2.1, -1.0), (0, 0, -.6), 30), ("m5", (-.2, -2.2, -.95), (0, 0, -.45), 30), ("m6", (-.35, -1.95, -1.08), (-.12, -1.0, -1.05), 32), ("m7", (.35, -2.35, -.95), (.05, 0, -.45), 28),
             ("m8", (.45, -2.1, -1.02), (.2, 0, -.6), 30), ("m9", (-.15, -2.0, -1.1), (.0, -1.4, -1.12), 34), ("m10", (-.5, -2.7, -.8), (0, 0, -.35), 26), ("z", (-.55, -3.0, -.72), (0, 0, -.3), 26)]

    def place(o, k):
        o.hide_render = k < .01
        for c in o.children_recursive:
            c.hide_render = k < .01
        o.location = Vector(o["at"]) + Vector((0, -.5 * (1 - out(k)), .08 * math.sin(math.pi * k) if k < 1 else 0))

    def pose(t):
        pose_board(t)
        bought, dying = P.mill(t); place(millo, bought); pen.rotation_euler = (0, -1.4 * io(dying), 0)   # the chimney falls as the mill dies
        place(ins, P.ins(t)); place(sees, P.sees(t)[0])
        xyz = []
        f_ = -LIGHT.y / (YC - LIGHT.y)
        for k, (xs, hs) in enumerate(STACKS):   # a coin column for every business bought, coins dropping onto it
            n = int(min(COINS, hs / f_ / .0022) * P.biz(t, k)); x = xs / f_
            xyz += [(x + .0006 * math.sin(j * 2.3 + k), YC + .0006 * math.cos(j * 1.7), DZ + .0022 * j) if j < n else (0, 0, -50) for j in range(COINS)]
        coins(xyz, np.zeros((len(xyz), 3)), np.ones(len(xyz)))
        f = P.float(t) * (P.ins(t) > .5); n = int(14 * f)
        notes([(.063, -1.4, DZ + .0201 * j) if j < n else (0, 0, -50) for j in range(14)], [(0, 0, math.pi / 2 + .04 * math.sin(j * 2.1)) for j in range(14)], np.ones(14))
        loc, at, lens = glide(t, clip, shots, 1.8, .07); shoot(loc, at, lens, 2.8)
    return pose
