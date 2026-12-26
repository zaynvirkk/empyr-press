"""Berkshire's plan on a whole wall of cork in a dark room, and beside its papers the real things it bought, pinned up as evidence
as each move is told: a brick from the mill in a sealed bag, the insurer's bronze key, the chocolate box with its red ribbon, a key
for every business bought after. Along the foot of the wall the float piles up as bricks of bank notes, layer on layer, until it is
a wall of money under the plan. One warm lamp rakes across the cork, so every object throws a long shadow."""
from board import label, paper, pinboard
from estate import stacks
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.2, "AgX - Medium High Contrast"
LEDGE = -1.45                               # the top of the shelf the cash piles on
ACROSS, LAYERS = 22, 20


def key(parent, at, metal, s=1.):
    """A door key hanging on its bow from a pin, its face to the room."""
    k = empty(parent, (at[0], -.012, at[1]), (math.pi / 2, 0, 0)); a = np.linspace(0, TAU, 17)
    add(lathe([(.017 * s + .005 * s * math.cos(x), .005 * s * math.sin(x)) for x in a], 32), metal, k, (0, -.022 * s, 0), (0, 0, 0), smooth=True)   # the bow
    sh = empty(k, (0, -.043 * s, 0), (-math.pi / 2, 0, 0)); add(box(.007 * s, .004 * s, .075 * s, .001), metal, sh, (0, 0, 0))
    for j, (z, w) in enumerate(((.055, .018), (.066, .012), (.072, .02))):   # the bit
        add(box(w * s, .004 * s, .006 * s, .0008), metal, sh, (w * s / 2, 0, z * s))
    return k


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(31); world("0b0d10", .18)
    add(box(9, .04, 7, 0), __import__("board").corkmat("wall"), None, (0, .03, -3.5))
    pose_board, cards = pinboard(clip, P, rnd, empty(), False)
    spot(3200., "ffcf9c", 62, .06, (-3.3, -1.1, 2.5), (.3, 0, -.5))           # the lamp, raking across the cork from the left
    area(60, "8ea3c4", 2, 2, (2.4, -2.6, -.2), (0, 0, -.3)).visible_glossy = False
    red = solid("pinred", "c8102e", .25, coat=1.); pinm = join((ball(.011, (1, 1, .8), 16), (0, -.012, 0)), (rod(.007, .012, .002, 12), Matrix.Rotation(math.pi / 2, 4, "X")))
    things = []
    def hang(at, beat):
        e = empty(None, (at[0], 0, at[1])); add(pinm, red, e, (0, -.004, 0)); e["z"] = at[1]; things.append((e, beat))
        return e

    # 1965: a brick from the mill, tied up in red string and hung from a pin
    b = hang((-.8, .86), "mill"); rs = solid("tie", "b3121c", .7, bump=(600, .3)); add(box(.215, .065, .102, .004), solid("brick", "8a3b26", .85, bump=(60, .12)), b, (0, -.05, -.2))
    add(box(.012, .069, .106, 0), rs, b, (.03, -.05, -.202)); add(box(.219, .069, .01, 0), rs, b, (0, -.05, -.155)); add(box(.004, .004, .1, 0), rs, b, (.03, -.012, -.098))
    add(box(.07, .002, .045, .001), solid("kraft", "b8935f", .8), b, (-.15, -.09, -.2), (0, -.3, 0))
    # 1967: the insurer's key on a kraft tag
    ins = hang((.74, .46), "ins"); key(ins, (0, -.005), solid("bronze", "b07a3c", .3, metal=1., bump=(300, .2)), 2.4)
    add(box(.07, .002, .045, .001), solid("kraft", "b8935f", .8), ins, (.06, -.014, -.12), (0, .35, 0))
    # 1972: See's box, hung from its ribbon
    se = hang((-.84, -.32), "sees"); bx = empty(se, (0, -.04, -.2))
    add(box(.24, .06, .15, .004), solid("seesbox", "f4efe6", .4, coat=.4), bx, (0, 0, 0)); add(paper(.236, .146, .0, 1), label(), bx, (0, -.0312, .075))
    rib = solid("ribbon", "c8102e", .35, coat=.5)
    add(box(.006, .004, .05, 0), rib, se, (0, -.012, -.05))
    for s_ in (-1, 1):
        add(ball(.024, (1.5, .5, 1), 12), rib, bx, (s_ * .024, -.044, .075), (0, 0, 0))
    # every business bought after: a key each, two rows on the right
    metals = [solid(f"keym{k}", c, .3, metal=1.) for k, c in enumerate(("b07a3c", "c9ccd1", "a8865a", "d6c08a"))]
    keys = [(hang((.7 + .11 * (k % 4), -.38 - .22 * (k // 4)), f"biz{k}"), k) for k in range(8)]
    for e, k in keys:
        key(e, (0, -.005), metals[k % 4], 1.6 + .2 * (k % 3))
    # the shelf the float piles up on
    add(box(4.2, .2, .035, .004), solid("shelf", "5a3a22", .35, coat=.4, bump=(30, .05)), None, (0, -.1, LEDGE - .035))
    cash = stacks("float", ACROSS * LAYERS); spots = []
    for z in range(LAYERS):
        row = rnd.permutation(ACROSS)
        for i in row:
            spots.append(((i - (ACROSS - 1) / 2) * .159 + (.0795 if z % 2 else 0) * (i < ACROSS - 1), -.1 + rnd.normal(0, .004), LEDGE + .0205 * z, rnd.normal(0, .02)))
    when = {"mill": lambda t: P.mill(t)[0], "ins": P.ins, "sees": lambda t: P.sees(t)[0]} | {f"biz{k}": (lambda t, k=k: P.biz(t, k)) for k in range(8)}

    shots = [("h", (.45, -2.5, .1), (0, 0, -.25), 24), ("m1", (-.42, -1.0, .98), (-.6, 0, .74), 32), ("m2", (.1, -1.2, 1.02), (.15, 0, .8), 30), ("m3", (.66, -1.0, .56), (.55, 0, .38), 32),
             ("m4", (-.45, -1.45, -.95), (-.25, 0, -1.2), 26), ("m5", (.12, -1.05, .02), (0, 0, -.14), 30), ("m6", (-.5, -1.0, -.34), (-.63, 0, -.52), 32), ("m7", (.72, -1.05, -.38), (.66, 0, -.56), 30),
             ("m8", (.5, -1.6, -.85), (.3, 0, -1.0), 24), ("m9", (-.3, -1.2, -.95), (-.36, 0, -1.15), 26), ("m10", (-.4, -2.6, -.3), (0, 0, -.45), 22), ("z", (-.55, -3.0, -.2), (0, 0, -.45), 21)]

    def pose(t):
        pose_board(t)
        for e, beat in things:   # each thing swings up onto its pin as it is bought
            k = when[beat](t); e.hide_render = k < .01
            for c in e.children_recursive:
                c.hide_render = k < .01
            e.location.y = -.3 * (1 - out(k)); e.rotation_euler.y = .5 * (1 - out(k)) * math.sin(4 * k)
        n = int(len(spots) * P.float(t) * (P.ins(t) > .5)); xyz = [(x, y, z) if i < n else (0, 0, -50) for i, (x, y, z, r) in enumerate(spots)]
        if 0 < n < len(spots):   # the newest brick drops onto the pile
            x, y, z, r = spots[n - 1]; xyz[n - 1] = (x, y, z + .12 * (1 - (len(spots) * P.float(t) * (P.ins(t) > .5) - n + 1) % 1))
        cash(xyz, [(0, 0, r) for *_, r in spots], np.ones(len(spots)))
        loc, at, lens = glide(t, clip, shots, 1.8, .07); shoot(loc, at, lens, 2.4)
    return pose
