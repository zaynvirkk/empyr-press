"""Berkshire as ten dominoes on a black floor, one for each move, each half as tall again as the one before: the first is no taller
than a hand, the tenth stands like a tower. A domino lights its windows on its move and tips into the next; the money is gold
coins that pile up at their feet. The camera keeps the move being told in frame, so it backs away as the dominoes grow."""
from stage import *

EXPOSURE, GRADE = 0., "AgX - Punchy"
rng = np.random.default_rng(3)
VIEW = [(.55, .14, 1.8), (-.65, .3, 1.7), (.95, .08, 1.6), (-.35, .55, 1.9), (.7, .04, 1.6), (-.9, .22, 1.7), (.3, .75, 2.1), (-.55, .1, 1.7), (.85, .35, 1.9), (.25, .03, 1.9)]  # per move: turn, height, distance
N = 10
H = [1.6 * 1.5 ** i for i in range(N)]
W, D, G = [h * .5 for h in H], [h * .15 for h in H], [h * .5 for h in H]
Y = [0.]
for i in range(N - 1):
    Y.append(Y[i] + G[i] + D[i + 1])  # the front-bottom edge, where a domino pivots: it falls toward +y


def lean(i, ahead):
    """How far domino i leans when it rests on domino i + 1, itself leaning by ahead."""
    back = Y[i + 1] - D[i + 1]; lo, hi = 0., math.pi / 2
    for _ in range(30):
        a = (lo + hi) / 2
        lo, hi = (a, hi) if Y[i] + H[i] * math.sin(a) < back + H[i] * math.cos(a) * math.tan(ahead) else (lo, a)
    return lo


def build(clip):
    t0, t1 = clip.t0, clip.t1; M = [f"m{i + 1}" for i in range(N)]
    glare(1.6, 7); world("0b0d12", .6)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.angle, sun.data.energy, sun.data.color = .04, 3.2, rgb("ffe9cf")[:3]; sun.rotation_euler = Vector((.55, .35, -.6)).to_track_quat("-Z", "Y").to_euler()
    rim = area(9e5, "9fb8ff", 120, 60, (-40, Y[-1] + 120, 90), (0, Y[-1] * .6, 0)); top = area(2.5e5, "fff1de", 200, 200, (60, Y[-1] * .4, 160), (0, Y[-1] * .4, 0))
    add(mesh([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)]), solid("floor", "0b0b0d", .14, coat=.4, bump=(1.5, .05)))
    lacquer, cream, red, gold = solid("lacquer", "101012", .22, coat=1.), solid("inlay", "e6dccb", .5), solid("line", "c8281a", .5), solid("gold", "e0a83c", .22, 1.)
    wins = [solid(f"win{i}", "ffb45a", glow=0.) for i in range(N)]
    for w in wins:
        w.cycles.emission_sampling = "NONE"; w.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb("1c1a18"); w.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = rgb("ff8a2a")

    coin = rod(1., .14, .025, 40)
    piles, tiles = [], []
    for i in range(N):
        h, w, d = H[i], W[i], D[i]; tile = empty(None, (0, Y[i], 0))
        add(join((box(w, d, h, d * .12), (0, -d / 2, 0))), lacquer, tile, smooth=True)
        face = -d - .004 * h
        add(join((box(w * .84, .01 * h, .012 * h, 0), (0, face, h * .5))), red, tile)
        num = letters(f"{i + 1:02d}", h * .27, .015 * h, .004 * h); add(num, cream, tile, (0, face, h * .6))
        rows, cols = 3, 3; cw, ch = w * .16, h * .085
        cells = [(box(cw, .012 * h, ch, 0), (((c - 1) * w * .25), face, h * (.09 + r * .125))) for r in range(rows) for c in range(cols)]
        add(join(*cells), wins[i], tile)
        tiles.append(tile)
        n = 40 + 14 * i; a, r = rng.uniform(0, TAU, n), np.sqrt(rng.uniform(0, 1, n))  # a mound of coins beside it
        pile = empty(None, (w * .95, Y[i] - d * 1.6, 0)); s = h * .06
        parts = [(coin, Matrix.Translation((r[k] * math.cos(a[k]) * 4 * s, r[k] * math.sin(a[k]) * 4 * s, (1 - r[k] ** 2) * 2.2 * s + rng.uniform(0, .3) * s)) @ Matrix.Rotation(rng.uniform(-.5, .5), 4, "X") @ Matrix.Rotation(rng.uniform(-.5, .5), 4, "Y") @ Matrix.Scale(s, 4)) for k in range(n)]
        add(join(*parts), gold, pile, smooth=True, sharp=40); piles.append(pile)

    lit_at = lambda i: t0(M[i]) + .4
    fall_at = lambda i: t1(M[i]) - 1.1
    fall_for = lambda i: .55 + .09 * i

    def pose(t):
        if t < t0("m1"):  # the hook: the end first, every move played and the tower lit
            k_fall = [1.] * (N - 1); k_lit = [1.] * N
        else:
            k_fall = [seg(t, fall_at(i), fall_at(i) + fall_for(i)) ** 2 for i in range(N - 1)]
            k_lit = [seg(t, lit_at(i), lit_at(i) + .6) for i in range(N)]
        ang = [0.] * N
        for i in range(N - 2, -1, -1):
            ang[i] = lean(i, ang[i + 1]) * k_fall[i]
        for i in range(N):
            tiles[i].rotation_euler = (-ang[i], 0, 0)
            wins[i].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 * k_lit[i] * (.35 if i == 0 and t > t0("m1") and t < t0("m2") else 1)
            g = out(k_lit[i]); piles[i].scale = (g, g, max(.001, g))

        # the camera: on the move being told, from a new side each time, backing away as the dominoes grow
        if t < t0("m1"):
            k = io(seg(t, 0, t0("m1"))); shoot(mix((34, 18, 1.5), (30, 26, 2.5), k), (0, Y[-1], H[-1] * .45), 22, 40)
            return
        keys = []
        for i in range(N):
            keys += [(t0(M[i]) - (.2 if i else 0), float(i)), (fall_at(i) + (fall_for(i) * .6 if i < N - 1 else 0), float(i))]
        f = keys[-1][1]
        for (ta, fa), (tb, fb) in zip(keys, keys[1:]):
            if ta <= t < tb:
                f = lerp(fa, fb, io(seg(t, ta, tb))); break
        s = 1.6 * 1.5 ** f; y = float(np.interp(f, range(N), Y)); az, el, far = (float(np.interp(f, range(N), v)) for v in zip(*VIEW))
        loc = (math.sin(az) * far * s, y - math.cos(az) * far * s, el * s); at = (0, y + .15 * s, s * .42)
        if t >= t0("z"):  # the end: the whole row from the side, the tower lit
            k = io(seg(t, t0("z"), clip.card)); loc = mix(loc, (170, Y[-1] * .25, 28), k); at = mix(at, (0, Y[-1] * .55, H[-1] * .3), k)
        shoot(loc, at, 30, max(2.8, s * 1.1))
    return pose
