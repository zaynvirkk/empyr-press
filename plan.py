"""A film written as a plan (clip.json's "plan", made by GodsEye's writer; see AUTO.md), told in the dive (dive.py): the plan's papers
on the board, laid out here in two columns that alternate down it; a photograph for each place, pinned at the board's edge beside the
move that reaches it; the places themselves from the library (places.py); what crosses the board; and the camera's way through, made
from the cue times alone: a close look at each card as it goes up, a look at each photo once it is pinned, then the dive on the word
that names the place, two rests inside it and the way back out."""
import json
from types import SimpleNamespace

import board
from dive import ONCARD, PH, flat
from library import KINDS
from places import BUILD
from stage import *

PLAN = json.loads((ROOT / "clip.json").read_text())["plan"]
MOVES = [f"m{i}" for i in range(1, 11)]
PAPER = {k: (kind, tuple(lines), hi, big) for k, (kind, lines, hi, big) in PLAN["papers"].items()}
YEAR, HEADS = PLAN.get("year", {}), {}
SUN = (-.55, -.5, .5)                          # the board's lamp-lit sun
VIEW, GRADE, EXPOSURE = "ACES", "None", .9     # the ACES filmic tone map on board and places alike, so every photo matches its place
FINISH = {"glow": 1.1, "size": 7, "lift": (.985, 1., 1.025), "gamma": (1., 1., 1.), "gain": (1.03, 1., .96)}
OWN_SUNS = True                                # each place lights itself; dive.py keeps the board's sun to the board

# the board, 1.5 wide: the cards in two columns down it (their inner edges .16 from the middle, their outer .6), left and right in
# turn and a little uneven so it reads as pinned by hand; the photographs outside them at the edges, the cuttings and name cards
# in the middle between the columns, each beside the card of its move, moved up or down to the nearest free place
CARDS = {k: (((-1) ** (i + 1) * (.38 + (.02, -.01, .01, -.02, 0.)[i % 5]), .86 - i * .2), "float" if PAPER[k][0] == "float" else "index", ()) for i, k in enumerate(MOVES)}
LINKS = [tuple(x) for x in PLAN.get("links") or zip(MOVES, MOVES[1:])]
TAKEN = {-1: [], 0: [], 1: []}   # what is up at each edge (-1, 1) and in the middle (0): (y, height)


def room(near, h, sides):
    y = CARDS[near][0][1]
    for dy in (0, -.1, .1, -.2, .2, -.3, .3, -.4, .4, -.5, .5):
        for side in sides:
            yy = round(max(-1.0 + h / 2, min(1.0 - h / 2, y + dy)), 3)
            if all(abs(yy - a) >= (h + b) / 2 + .025 for a, b in TAKEN[side]):
                TAKEN[side].append((yy, h))
                return side, yy
    raise ValueError(f"no room on the board near {near}")


PHOTOS = {}
for p in PLAN["photos"]:   # on the side of its card
    x = CARDS[p["near"]][0][0]; side, y = room(p["near"], PH + .05, (1 if x > 0 else -1, -1 if x > 0 else 1))
    PHOTOS[p["name"]] = (side * .665, y, (.03, -.04, .05, -.03)[len(PHOTOS) % 4])
CUTS = [((0., room(near, .27, (0,))[1]), year, tuple(head), near) for year, head, near in PLAN.get("cuttings", [])]
TAGS = [None] * len(PLAN.get("tags", []))
for near in dict.fromkeys(t["near"] for t in PLAN.get("tags", [])):   # a card's names two to a row, the block kept together
    mine = [k for k, t in enumerate(PLAN["tags"]) if t["near"] == near]; rows = -(-len(mine) // 2)
    _, top = room(near, .1 * rows + .005, (0,)); top += .05 * (rows - 1)
    for j, k in enumerate(mine):
        TAGS[k] = (-.08 + .16 * (j % 2) if len(mine) > 1 else 0., round(top - .1 * (j // 2), 3))

# the places: one world per entry in plan["worlds"], far apart; each photo is a view into one of them
WORLDS = {name: Vector((20000 * (i + 1), 0, 0)) for i, name in enumerate(PLAN["worlds"])}
VIEWS = {p["name"]: KINDS[PLAN["worlds"][p["world"]]["kind"]]["views"][p["view"]] for p in PLAN["photos"]}
WORLD = {p["name"]: WORLDS[p["world"]] for p in PLAN["photos"]}
ENTRY = {n: v["entry"] for n, v in VIEWS.items()}
FOCUS = {n: v["focus"] for n, v in VIEWS.items()}
HOOK = PLAN["photos"][0]["name"]               # the first photo is the opening place, as it stands today


class Plot:
    def __init__(self, clip):
        self.t0 = clip.t0

    def flash(self, t):   # before the first move the places show today, as the hook; the board is still empty but for that photo
        return t < self.t0("m1")

    def on(self, t, a, d=.8):
        return seg(t, a, a + d)


def up(clip, C):
    return {k: C[k] for k in MOVES} | {f"tag{k}": C[f"tag{k}"] for k in range(len(TAGS))}


def tag(name):
    """A white card for a name, in black marker under a red line."""
    from PIL import Image, ImageDraw
    f = f"plan_tag_{''.join(c for c in name if c.isalnum())}.png"
    if not (ROOT / f).exists():
        rnd = random.Random(name); w, h = 700, 490; im = Image.new("RGBA", (w, h), (248, 242, 232, 255)); d = ImageDraw.Draw(im)
        d.line([(0, 96), (w, 96)], fill=(206, 72, 66), width=4)
        fn = board.font("marker.ttf", 140)
        while d.textlength(name, font=fn) > w - 110:
            fn = board.font("marker.ttf", fn.size - 6)
        d.text((w / 2 + rnd.uniform(-10, 10), h / 2 + 40), name, font=fn, fill=(26, 24, 28), anchor="mm")
        for _ in range(700):
            x, y = rnd.randrange(w), rnd.randrange(h); c = im.getpixel((x, y)); k = rnd.randint(5, 16); d.point((x, y), fill=tuple(max(0, v - k) for v in c[:3]) + (255,))
        im.save(ROOT / f)
    return printed(f, .8)


def docs(P, when):
    """The cuttings, each up a moment after its move's card, and a name card for each tag."""
    d = [(board.cutting(i, year, head), at, .23, .26, (lambda t, k=near: P.on(t, when[k] + .3))) for i, (at, year, head, near) in enumerate(CUTS)]
    return d + [(tag(t["name"]), TAGS[k], .15, .105, (lambda t, k=k: P.on(t, when[f"tag{k}"], .5))) for k, t in enumerate(PLAN.get("tags", []))]


def slip(label):
    """A slip of paper: its label across the top in red marker over a red rule, its lines filled in with blue ballpoint scrawl."""
    from PIL import Image, ImageDraw
    f = f"plan_slip_{''.join(c for c in label if c.isalnum())}.png"
    if not (ROOT / f).exists():
        rnd = random.Random(label); w, h = 620, 440; im = Image.new("RGB", (w, h), (250, 247, 240)); d = ImageDraw.Draw(im); fn = board.font("marker.ttf", 104)
        while d.textlength(label, font=fn) > w - 60:
            fn = board.font("marker.ttf", fn.size - 6)
        d.text((w / 2, 70), label, font=fn, fill=(200, 40, 46), anchor="mm"); d.line([(30, 128), (w - 30, 128)], fill=(200, 40, 46), width=4)
        for k in range(4):
            y = 190 + 64 * k; d.line([(40, y + 14), (w - 40, y + 14)], fill=(190, 196, 206), width=2); x, end, pts = 52., w - 60 - rnd.randint(0, 220), []
            while x < end:
                pts.append((x, y + rnd.uniform(-10, 6))); x += rnd.uniform(6, 12)
            d.line(pts, fill=(36, 62, 150), width=4, joint="curve")
        im.save(ROOT / f)
    return printed(f, .7)


def spot(where):
    """A thing's spot on the board: a card (m3), a photo (photo:fab) or a tag (tag:Apple)."""
    if where.startswith("photo:"):
        return (*PHOTOS[where[6:]][:2], .05)
    if where.startswith("tag:"):
        k = [t["name"] for t in PLAN.get("tags", [])].index(where[4:])
        return (*TAGS[k], .046)
    return (*CARDS[where][0], ONCARD)


def money(clip, C, rnd, kit):
    """What crosses the board, as the plan says: bundles of notes or loose notes, n of them one after another, from a spot to a spot,
    leaving on their cue."""
    out = []
    for i, f in enumerate(PLAN.get("flights", [])):
        a, b = spot(f["from"]), spot(f["to"])
        for j in range(f.get("n", 1)):
            t = C[f"f{i}"] + .12 * j; o = {"bundle": kit.bundle, "note": kit.note}[f["what"]]() if f["what"] != "slip" else add(flat(.07, .05), slip(f["label"]))
            z = b[2] + j * (.012 if f["what"] == "bundle" else .0008)
            out.append((o, [(t, (a[0], a[1], a[2] + .004), rnd.uniform(-.2, .2)), (t + .85, (b[0] + rnd.uniform(-.015, .015), b[1] + rnd.uniform(-.015, .015), z), rnd.uniform(-.15, .15))]))
    return out


SUNS = []   # (the place's sun, the place's own objects, its dome)


def worlds(clip, P, rnd, C):
    """Every place the plan names, each lit by a sun of its own that reaches nothing outside it."""
    views = {}
    for p in PLAN["photos"]:
        views.setdefault(p["world"], {})[p["view"]] = (C.get(f"{p['name']}in", 0.), C.get(f"{p['name']}out", C["hookout"]))
    states = []
    for name, spec in PLAN["worlds"].items():
        kind, W = KINDS[spec["kind"]], WORLDS[name]; before = set(bpy.data.objects); s = bpy.context.scene; sun = None
        if kind["sun"]:
            d, col, power, spread = kind["sun"]; sun = bpy.data.objects.new(f"sun_{name}", bpy.data.lights.new(f"sun_{name}", "SUN")); s.collection.objects.link(sun)
            sun.data.energy, sun.data.angle, sun.data.color = power, math.radians(spread), rgb(col)[:3]; sun.rotation_euler = Vector(d).normalized().to_track_quat("Z", "Y").to_euler()
            sun.data.cycles.is_caustics_light = True
        A = SimpleNamespace(flash=P.flash, view=lambda v, mine=views.get(name, {}): mine.get(v), sun=sun)
        state, dome = BUILD[spec["kind"]](W, spec, rnd, A)
        if sun:
            mine = [o for o in set(bpy.data.objects) - before if o.type != "LIGHT"]; lit, block = bpy.data.collections.new(f"lit_{name}"), bpy.data.collections.new(f"block_{name}")
            for o in mine:
                lit.objects.link(o)
                if o is not dome:
                    block.objects.link(o)
            sun.light_linking.receiver_collection = lit; sun.light_linking.blocker_collection = block
        states.append(state)

    def places(t):
        for st in states:
            st(t)
    return places


def frame(*things, least=.6):
    """A board look (centre x, centre y, width) that holds these whole: cards by key, photos by name; the frame is 9 wide by 16 high."""
    box = []
    for k in things:
        if k in CARDS:
            (x, y), kind, _ = CARDS[k]; w, h = (.36, .36) if kind == "float" else (.4, .28)
        else:
            x, y, _ = PHOTOS[k]; w, h = .12, .2
        box += [(x - w / 2, y - h / 2), (x + w / 2, y + h / 2)]
    xs, ys = [p[0] for p in box], [p[1] for p in box]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 - .04, max(least, max(xs) - min(xs) + .14, (max(ys) - min(ys) + .2) * 9 / 16)


def back(name, after):
    """Out of a photo: a look holding it and the cards that went up meanwhile, or only those cards if both would be too small to read."""
    both = frame(name, *after, least=.95)
    return both if both[2] <= 1.15 or not after else frame(*after, least=.95)


def keys(clip, T, cam):
    """The camera's way, from the cues: the opening place and back out over its photo alone on the empty board, then over to the first
    card; a look at each card as it goes up and at each photo once it is pinned, beside its card; each dive into its photo on its word,
    two rests inside, and back out to a look that holds the photo and any card going up just after; a wide look at the whole board at
    the end. A board look that would crowd a dive or the look before it is left out."""
    v, wd, into, entry = cam.v, cam.wd, cam.into, cam.entry
    hook, hv = HOOK, VIEWS[HOOK]
    px, py, _ = PHOTOS[hook]
    loc, at = (Vector(x) for x in hv["entry"])
    first = ["m1"] + [n for n, t in PINNED.items() if n != hook and t < T["hookout"] + 2.5]
    keys_ = [wd(0., hook, tuple(loc + (loc - at) * .04), tuple(at), 27.), entry(T["hookout"], hook, "in"), into(T["hookout"], hook),
             v(T["hookout"] + 1.1, px, py, .58, "out"), v(T["hookout"] + 2., *frame(*first, least=.9))]
    dives = [(T[f"{p['name']}in"], T[f"{p['name']}out"], p["name"]) for p in PLAN["photos"][1:]]
    looks = [(T[k] - .3, *frame(k, least=.66)) for k in MOVES]   # each card as it goes up
    looks += [(T[f"tag{i}"] + .4, .05, TAGS[i][1] - .05, .9) for i in range(len(TAGS))]
    for i, f in enumerate(PLAN.get("flights", [])):   # a wide look over the whole of a thing's way
        a, b = spot(f["from"]), spot(f["to"]); looks.append((T[f"f{i}"] + .2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .04, max(.8, abs(a[0] - b[0]) + .3, (abs(a[1] - b[1]) + .3) * 9 / 16)))
    for p in PLAN["photos"][1:]:   # each photo, the moment it is pinned, beside its card
        looks.append((PINNED[p["name"]] + .2, *frame(p["name"], p["near"], least=.8)))
    busy = [(T["hookout"] - .5, T["hookout"] + 2.9)] + [(i - 1.6, o + 1.5) for i, o, _ in dives]
    kept, last = [], T["hookout"] + 2.
    for t, x, y, w in sorted(looks):
        if t - last >= .9 and not any(a <= t <= b for a, b in busy):
            kept.append(v(t, x, y, w)); last = t
    for t_in, t_out, name in dives:
        x, y, _ = PHOTOS[name]; (r1, r2) = VIEWS[name]["rest"]
        after = [k for k in MOVES if t_in < T[k] < t_out + 2.5]   # the cards that went up while the camera was inside, or go up just after
        kept += [v(t_in - .75, x * .84, y, .5), into(t_in, name), entry(t_in, name, "in"), wd(t_in + 1.4, name, *r1, "out"), wd(t_out - .65, name, *r2),
                 entry(t_out, name, "in"), into(t_out, name), v(t_out + .8, *back(name, after), "out")]
    end = max(clip.t1("m10") + 1.5, max(k[0] for k in kept) + .9)
    kept += [v(end, 0, -.1, 1.3, tilt=26), v(clip.card + 1, 0, -.12, 1.22)]
    return keys_ + sorted(kept, key=lambda k: k[0])


PINNED = {}


def pinned(T):
    """When each photo is pinned up: the opening place's from the start; each other one 2.4 s before its dive, or as soon as the camera
    is back on the board if that is later, so it is on screen a second and a half or more before the camera goes in."""
    PINNED.clear(); PINNED[HOOK] = 0.
    back = T["hookout"] + 1.
    for p in PLAN["photos"][1:]:
        t_in = T[f"{p['name']}in"]; PINNED[p["name"]] = max(back, t_in - 2.4); back = T[f"{p['name']}out"] + 1.
    return dict(PINNED)


def snaps(clip, T):
    """Each photo's renders: (shown from, rendered at), one for the way in and one for the way out."""
    out = {HOOK: [(0., T["hookout"])]}
    for p in PLAN["photos"][1:]:
        n = p["name"]; out[n] = [(0., T[f"{n}in"]), (T[f"{n}in"] + .5, T[f"{n}out"])]
    return out
