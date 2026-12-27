"""Berkshire in the dive (dive.py): the plan on the board, and behind its photographs the brick mill by its river in 1965, the
insurer's stone office, See's shop on its street, and the city where a tower rises for every business bought; the mill's cash, the
premiums, See's profits and the float moving across the board the way the voice says they do."""
from board import CARDS, LINKS, docs  # noqa: F401  (the dive reads them off this module)
from dive import blocks, cars, facade, ground, haze, street
from estate import insurer, masonry, mill, prism, shop, tower
from plot import Buffett as Plot  # noqa: F401
from stage import *

PAPER = {  # each move's paper: its kind, its typed lines, the line run over with highlighter, its figure circled in marker
    "m1": ("index", ("Berkshire Hathaway,", "a textile mill,", "losing money."), 2, "1965"),
    "m2": ("sticky0", ("Stop feeding", "the mill.", "Take its cash."), 2, None),
    "m3": ("index", ("National Indemnity,", "an insurer."), 0, "$8.6M"),
    "m4": ("graph", ("Premiums in today.", "Claims paid", "years later."), 0, None),
    "m5": ("float", ("the money in between",), None, "Float"),
    "m6": ("kraft", ("1972", "See's Candies"), None, "$25M"),
    "m7": ("sticky1", ("Its profits buy", "the next business.", "And the next."), 1, None),
    "m8": ("note", ("More insurers.", "More float.", "Never borrowed."), 2, None),
    "m9": ("kraft", ("2024", "the float"), None, "$171B"),
    "m10": ("index", ("Worth over",), None, "$1T"),
}
YEAR = {"m1": "1965", "m3": "1967"}
HEADS = {"TEXTILE MILL": "Textile mill", "LOSING MONEY": "losing money", "BERKSHIRE BUYS": "Berkshire buys", "AN INSURER": "an insurer", "SEE'S CANDIES": "See's Candies", "SOLD FOR": "sold for", "$25 MILLION": "$25 million"}
SUN = (-.6, .62, .42)
PHOTOS = {"city": (.66, -.66, .05), "mill": (-.64, .5, -.04), "ins": (.66, .28, .03), "sees": (-.66, -.62, -.05)}
WORLD = {"mill": Vector((20000, 0, 0)), "ins": Vector((40000, 0, 0)), "sees": Vector((60000, 0, 0)), "city": Vector((80000, 0, 0))}
ENTRY = {"mill": ((80, -120, 70), (0, 0, 10)), "ins": ((45, -100, 50), (0, 0, 9)), "sees": ((24, -48, 22), (0, 0, 5)), "city": ((260, -380, 240), (0, 0, 50))}


def up(clip, C):
    """When each card and each business bought goes up."""
    return {k: C[k] for k in ("m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8", "m9", "m10")} | {0: C["buy1"] - .25, 1: C["buy2"] - .25} | {k: C["cityin"] + 1.5 + .35 * k for k in range(2, 8)}


def money(clip, C, rnd, kit):
    """The mill's cash to the insurer, premiums into the float, a bundle out to See's and its profits back, bundles out for the next
    businesses, and the float piled up to $171 billion."""
    bundle, note, CORK, ONCARD = kit.bundle, kit.note, kit.CORK, kit.ONCARD
    PY = -.43
    PILE = lambda i, k: (rnd.uniform(-.02, .02) * k, PY + rnd.uniform(-.02, .02) * k, CORK + i * .0008, rnd.uniform(-.25, .25) * k)
    INS, SEES, MILLP = (*PHOTOS["ins"][:2], .05), (*PHOTOS["sees"][:2], .05), (*PHOTOS["mill"][:2], .05)
    out = []
    for j in range(2):   # the mill's cash: out from under its photo to the card that takes it, then to the insurer it buys
        out.append((bundle(), [(C["cash"], (MILLP[0], MILLP[1] - .04, .045 + j * .012), 0.), (C["cash"] + .85, (.42, .80, ONCARD + j * .012), .1),
                               (C["buy_ins"], (.42, .80, ONCARD + j * .012), .1), (C["buy_ins"] + .8, (.48, .32, ONCARD + j * .012), -.05)]))
    slots = [PILE(i, 1.) for i in range(20)]
    for i in range(14):   # premiums, out of the insurer's photo into the pile; the last two go back later as claims
        x, y, z, r = slots[i]; t = C["premiums"] + i * .06
        keys = [(t, INS, 0.), (t + .75, (x, y, z), r), (C["sits"] + .02 * i, (x, y, z), r), (C["sits"] + .5 + .02 * i, (x * .1, PY + (y - PY) * .1, z), r * .1)]
        if i >= 12:
            keys = keys[:2] + [(C["claims"] + .4 * (i - 12), (x, y, z), r), (C["claims"] + .4 * (i - 12) + .8, INS, 0.), None]
        out.append((note(), keys))
    for i in range(8):   # See's profits, coming back to him
        x, y, z, r = slots[12 + i]; t = C["profits"] + i * .08
        out.append((note(), [(t, SEES, 0.), (t + .8, (x * .1, PY + (y - PY) * .1, z), r * .1)]))
    pz = CORK + 20 * .0008
    out.append((bundle(), [(C["invest"], (0, PY, pz - .01), 0.), (C["invest"] + 1.2, (-.30, -.54, ONCARD), .08)]))      # invested in See's
    out.append((bundle(), [(C["buy1"], (0, PY, pz - .01), 0.), (C["buy1"] + .7, (.33, -.63, ONCARD), -.06)]))           # the next business
    out.append((bundle(), [(C["buy2"], (0, PY, pz - .01), 0.), (C["buy2"] + .7, (.33, -.74, ONCARD), .05)]))             # and the next
    for k in range(54):   # the float at $171 billion: bundles stacked six to a layer
        L, c = divmod(k, 6); x, y = -.077 + .154 * (c % 2), PY + .07 * (c // 2 - 1); t = C["billions"] + 1.55 * k / 54
        out.append((bundle(), [(t, (x, y, pz + L * .0116 + .12), rnd.uniform(-.1, .1)), (t + .22, (x, y, pz + L * .0116), rnd.uniform(-.03, .03))]))
    return out


def worlds(clip, P, rnd, C):
    # 1965: the mill by its river, terraced houses across the lane
    W = WORLD["mill"]; add(box(1400, 1400, .1, 0), ground("grass", "4d5631", "6f7444", .02), None, W + Vector((0, 0, -.1)))
    add(box(160, 90, .12, 0), masonry("setts", "6d6a64", "7c7870", "55524d", .3, .15, 1.), None, W + Vector((0, 0, -.1)))
    add(box(1400, 46, .1, 0), solid("river", "27353b", .04), None, W + Vector((0, 78, -.6))); add(box(1400, 6, .7, .1), masonry("bank", "77706a", "6b645e", "5a544f", .8, .3, 1.), None, W + Vector((0, 53, -.6)))
    m_, win = mill(25., 1.); m_.location = W
    street(W + Vector((0, -58, 0)), 600, 9)
    house = [masonry(f"terr{k}", c, c2, "a99883", .22, .075, 1.) for k, (c, c2) in enumerate((("7d4030", "6d3729"), ("8a4a36", "7a4130"), ("6f3a2c", "623328")))]
    for k in range(22):
        x = -170 + k * 15.5; add(box(15, 10, 9, .05), house[k % 3], None, W + Vector((x, -78, 0))); add(prism(10.4, 15.2, 4), solid("roofslate", "3e4247", .6), None, W + Vector((x, -78, 9)), (0, 0, 0))
    haze(W, 1400)
    # 1967: the insurer's office on a stone street
    W = WORLD["ins"]; add(box(1400, 1400, .1, 0), ground("cityground", "6b6862", "7d7a73", .05), None, W + Vector((0, 0, -.1)))
    ins = insurer(14., 1.); ins.location = W; street(W + Vector((0, -24, 0)), 700, 14); cars(W, rnd, [((-200, -28.5, 0), (200, -28.5, 0)), ((-200, -19.5, 0), (200, -19.5, 0))], 60)
    stone = [facade(f"fac{k}", c, c2) for k, (c, c2) in enumerate((("bfae92", "b19f84"), ("8f5a44", "7f4e3a"), ("a7a299", "999389"), ("c9c2b5", "bdb6a8"), ("5c6168", "51565c"), ("9c7a5e", "8d6d52")))]
    blocks(W, rnd, [(x, 22, 26, 30) for x in (-110, -80, -50, 50, 80, 110, 140, -140)], stone, 18, 34)
    blocks(W, rnd, [(x, -75, 27, 30) for x in range(-150, 160, 30)], stone, 5, 8)   # low shops across the street, under the camera's way in and out
    haze(W, 1400)
    # 1972: See's shop between its neighbours
    W = WORLD["sees"]; add(box(1400, 1400, .1, 0), ground("cityground2", "6b6862", "7d7a73", .05), None, W + Vector((0, 0, -.1)))
    sh = shop(8., True); sh.location = W; street(W + Vector((0, -12, 0)), 500, 10); cars(W, rnd, [((-120, -14.5, 0), (-6, -14.5, 0)), ((8, -14.5, 0), (120, -14.5, 0)), ((-120, -9.5, 0), (120, -9.5, 0))], 40)
    fronts = [masonry("nb0", "8a4a36", "7a4130", "a99883", .22, .075, 1.), solid("nb1", "e4dccb", .7, bump=(40, .02)), masonry("nb2", "c9bfae", "bfb4a2", "ada290", .8, .4, 1.), solid("nb3", "b9c2bf", .7)]
    for k, x in enumerate((-17, -8.5 - 1, 9.5, 18.5, -26, 27.5, -35, 37)):
        add(box(8.6, 9, rnd.uniform(8, 15), .05), fronts[k % 4], None, W + Vector((x, 1, 0)))
        add(box(6, .2, 3, 0), solid("nbglass", "1b2026", .1), None, W + Vector((x, -3.55, .6)))
    blocks(W, rnd, [(x, -78, 20, 26) for x in range(-90, 100, 22)], stone, 10, 22)  # behind the camera's climb back to the photo
    haze(W, 1400)
    # the city where every business bought stands as a tower, and the insurers bought after
    W = WORLD["city"]; add(box(3000, 3000, .1, 0), ground("cityground3", "4e4d4a", "5c5a56", .03), None, W + Vector((0, 0, -.1)))
    for k in range(-6, 7):
        street(W + Vector((0, k * 70 - 35, 0)), 900, 12); street(W + Vector((k * 70 - 35, 0, 0)), 900, 12, False)
    cars(W, rnd, [((-450, k * 70 - 35 + s_ * 3, 0), (450, k * 70 - 35 + s_ * 3, 0)) for k in range(-6, 7) for s_ in (-1, 1)] + [((k * 70 - 35 + s_ * 3, -450, 0), (k * 70 - 35 + s_ * 3, 450, 0)) for k in range(-6, 7) for s_ in (-1, 1)], 900)
    skins = stone + [facade(f"cg{k}", c, c, "22303a", 1.6, 3.6, .18) for k, c in enumerate(("3a4148", "6c7680"))]
    spots = [(x, y, 40, 40) for x in range(-420, 421, 70) for y in range(-420, 421, 70) if abs(x) > 80 or abs(y) > 80]
    blocks(W, rnd, spots, skins, 14, 46)
    towers = []
    for k, (x, y) in enumerate(((-28, 12), (25, -18), (-10, -30), (30, 25), (0, 30), (-35, -20), (12, 0), (40, -5))):
        h = 4.5 + 3.5 * ((k * 3) % 8) / 7; t_, body = tower(k, 16., h, 1.); t_.location = W + Vector((x * 1.4, y * 1.4, 0)); body.color = (.1, 0, 0, 1); t_["h"] = h * 16 + 3; towers.append(t_)
    ins2 = []
    for j, (x, y) in enumerate(((-95, 48), (98, -40), (60, 95))):
        o = insurer(9., 1.); o.location = W + Vector((x, y, 0)); o["h"] = 13; ins2.append(o)
    haze(W, 3000)

    def rise(o, k, z0):
        show(o, k > .01); o.location.z = z0 - o["h"] * (1 - out(k))

    def places(t):   # the state of every place at time t
        show(m_, P.mill(t)[0] > .01); dying = 0. if P.flash(t) else seg(t, C["millin"] + .7, C["millin"] + 2.7)
        for o in win:
            o.color = (1 - dying, 0, 0, 1)
        for k, o in enumerate(towers):
            rise(o, 1. if P.flash(t) or t > C["cityout"] else seg(t, C["cityin"] + .4 + k * .5, C["cityin"] + 1.3 + k * .5), WORLD["city"].z)
        for j, o in enumerate(ins2):
            rise(o, 1. if P.flash(t) else seg(t, clip.wd("m8", (1, 3, 5)[j]), clip.wd("m8", (1, 3, 5)[j]) + .8), WORLD["city"].z)
    return places


def keys(clip, T, cam):
    """Each new card is on screen for a second and a half or more before the camera dives; each dive lands on the word that names the place."""
    v, wd, into, entry = cam.v, cam.wd, cam.into, cam.entry
    return [wd(0., "city", (105, -140, 22), (0, 0, 75), 24.), entry(T["hookout"], "city", "in"), into(T["hookout"], "city"),
            v(T["hookout"] + 1.4, 0, -.1, 1.3, "out", 26), v(T["m1"] - .2, 0, -.08, 1.24, tilt=24),
            v(T["m1"] + .9, -.48, .68, .64), v(T["millin"] - .9, -.52, .66, .58), into(T["millin"], "mill"),
            entry(T["millin"], "mill", "in"), wd(T["millin"] + 2.5, "mill", (42, -48, 4), (0, 0, 16), 24., "out"), wd(T["millout"] - .9, "mill", (36, -52, 5), (0, 0, 16), 24.),
            entry(T["millout"], "mill", "in"), into(T["millout"], "mill"),
            v(T["millout"] + .8, -.12, .68, 1.15, "out"), v(T["m3"] - .3, .3, .8, .62), v(T["m3"] + .5, .36, .62, .62), v(T["insin"] - .75, .5, .42, .52), into(T["insin"], "ins"),
            entry(T["insin"], "ins", "in"), wd(T["insin"] + 2.6, "ins", (12, -34, 1.7), (0, 0, 11), 24., "out"), wd(T["insout"] - .8, "ins", (8, -36, 2.2), (0, 0, 11), 24.),
            entry(T["insout"], "ins", "in"), into(T["insout"], "ins"),
            v(T["insout"] + .8, .32, -.08, .95, "out"), v(T["claims"] + .6, .3, -.1, .92),
            v(T["m5"] + .7, 0, -.25, .62), v(T["invest"] - .1, -.08, -.3, .66), v(T["m6"] + .9, -.22, -.45, .76), v(T["seesin"] - .75, -.52, -.55, .56), into(T["seesin"], "sees"),
            entry(T["seesin"], "sees", "in"), wd(T["seesout"] - .75, "sees", (5, -15, 1.7), (0, 0, 4.5), 24., "out"), entry(T["seesout"], "sees", "in"), into(T["seesout"], "sees"),
            v(T["seesout"] + .8, -.33, -.5, .92, "out"), v(T["m7"] + .3, .12, -.6, .86), v(T["cityin"] - .75, .4, -.62, .62), into(T["cityin"], "city"),
            entry(T["cityin"], "city", "in"), wd(T["cityin"] + 2.4, "city", (35, -300, 14), (0, 0, 70), 24., "out"), wd(T["cityout"] - .75, "city", (35, -175, 60), (0, 0, 80), 24.),
            entry(T["cityout"], "city", "in"), into(T["cityout"], "city"),
            v(T["cityout"] + .8, -.22, -.64, .86, "out"), v(T["m10"] - .2, -.18, -.62, .84),
            v(T["m10"] + 2.6, 0, -.1, 1.3, tilt=26), v(clip.card + 1, 0, -.12, 1.22)]


def pinned(T):
    """When each photo is pinned up: all of them from the start, under the hook's full board."""
    return dict.fromkeys(PHOTOS, 0.)


def snaps(clip, T):
    """Each photo's renders: (shown from, rendered at)."""
    return {"city": [(0., T["hookout"]), (T["millin"] + 1, T["cityin"]), (T["cityin"] + 1, T["cityout"])], "mill": [(0., T["millin"]), (T["millin"] + 1, T["millout"])], "ins": [(0., T["insin"])], "sees": [(0., T["seesin"])]}
