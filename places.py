"""The place library: every place a film can dive into, each built at its own spot far from the board, under its own sky and its
own sun, and seen through one or more views (a photo on the board, the camera's way in, two poses to rest in, its focus).
GodsEye's films choose places from here by kind and set them up with a few settings; nobody writes a place for one film.

library.py says what each kind is; BUILD[kind](W, spec, rnd, A) builds it and returns (state(t), its sky dome or None). A gives the time: A.flash(t) (the hook, which shows the place as it stands today), A.view(name) ->
(time in, time out) of that view's dive or None, and A.sun, the place's own sun."""
from craft import *
from dive import ground, haze, street
from estate import lit, masonry
from library import KINDS
from stage import *

HOUSE, FIRST, SHRINE = (-30, 52), (75, 230), (7, -17.5)        # the farmhouse; the first fab; the roadside shrine
PARK = [(-420, 700, 230, 130, 30), (-60, 640, 260, 150, 34), (330, 700, 220, 130, 30), (-300, 980, 250, 140, 32), (120, 950, 270, 150, 34),
        (520, 980, 230, 140, 32), (-620, 1000, 200, 120, 28), (-180, 1260, 240, 140, 32), (300, 1250, 240, 140, 32)]   # today's fabs: x, y, w, d, h
SUN, POWER = KINDS["valley"]["sun"][0], KINDS["valley"]["sun"][2]   # setting over the hills ahead of the paddies


def valley(W, spec, rnd, A):
    dome, skyglow, night = sky(W, SUN); haze(W, 9000, .00003, "c9d2e0")
    hz = bpy.data.materials[f"haze{W.x:.0f}"].node_tree.nodes["Principled Volume"]; hz.inputs["Anisotropy"].default_value = .25   # the haze glows toward the sun, the hills behind it stay green-blue

    # Hsinchu: flooded paddies to the hills, bunds between them, a raised farm road, a brick farmhouse among palms and trees
    wat = add(box(5200, 4400, .22, 0), water("paddywater"), None, W + Vector((0, -300, -.2))); wat.cycles.is_caustics_caster = True   # the water, 20 cm deep
    mud = add(box(5200, 4400, .1, 0), ground("mud", "5a4a34", "6a573c", 1.5, .9), None, W + Vector((0, -300, -.3))); mud.cycles.is_caustics_receiver = True
    mist("mist", W + Vector((0, 160, .02)), 900, 900, 7., .005)
    add(join(*[(box(.7, 4000, .3, .14), (x, -496, 0)) for x in range(-2600, 2601, 22)] + [(box(5200, .7, .3, .14), (0, y, 0)) for y in range(-2492, 1500, 16)]), ground("bund", "3f4c28", "56603a", .9, .9), None, W)
    edge = [(x + rnd.normal(0, .12), y + rnd.normal(0, .18)) for y in range(-2492, 1500, 16) if -80 < y < 130 for x in np.arange(-80, 80, .45)]
    edge += [(x + rnd.normal(0, .18), y + rnd.normal(0, .12)) for x in range(-2600, 2601, 22) if -80 < x < 80 for y in np.arange(-80, 130, .45)]
    crowd("bundgrass", [(tuft(4), leaves("bundgrass", "4f6a2c", "7a8a3c", .7))], len(edge))([W + Vector((x, y, .2)) for x, y in edge], [(0, 0, rnd.uniform(0, TAU)) for _ in edge], rnd.uniform(1.1, 1.8, len(edge)))
    hv, n_ = [], (110, 36)
    for j in range(n_[1]):
        for i in range(n_[0]):
            x, y = -3600 + 7200 * i / (n_[0] - 1), 1500 + 2900 * j / (n_[1] - 1); k = seg(y, 1500, 2300)
            hv.append((x, y, -3 + k * (70 + 300 * (.5 + .5 * noise.noise(Vector((x / 600, y / 600, .3))))) + 55 * k * noise.noise(Vector((x / 150, y / 150, 2.)))
                       + 260 * seg(y, 2800, 4400) * (.6 + .4 * noise.noise(Vector((x / 900, 4., 0))))
                       + 90 * k * (1 - abs(noise.noise(Vector((x / 260, y / 260, 7.))))) ** 3))   # ridges and gullies
    hf = [(j * n_[0] + i, j * n_[0] + i + 1, (j + 1) * n_[0] + i + 1, (j + 1) * n_[0] + i) for j in range(n_[1] - 1) for i in range(n_[0] - 1)]
    hm = leaves("hills", "1a2c14", "2c4220", .95, 0., 0.); hm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.   # forest: no sheen of the sky off it at a grazing angle
    add(mesh(hv, hf), hm, None, W, smooth=True, sharp=80).modifiers.new("soft", "SUBSURF").render_levels = 1
    add(box(5200, 5, .4, .3), ground("farmroad", "9c8a68", "8a7a5c", 2., .95), None, W + Vector((0, -24, 0)))
    farmhouse(W + Vector(HOUSE + (0,)), rnd)
    shrine(W + Vector(SHRINE + (0,)))

    # young rice in rows across the near paddies, clear of the bunds, the road and the yard
    gx, gy = np.meshgrid(np.arange(-80, 80, .34), np.arange(-70, 120, .3)); gx, gy = gx.ravel() + rnd.normal(0, .03, gx.size), gy.ravel() + rnd.normal(0, .03, gy.size)
    keep = ((gx + 2600) % 22 > .55) & ((gx + 2600) % 22 < 21.45) & ((gy + 2492) % 16 > .55) & ((gy + 2492) % 16 < 15.45) & ~((gy > -27) & (gy < -21))
    keep &= ~((gx > HOUSE[0] - 17) & (gx < HOUSE[0] + 17) & (gy > HOUSE[1] - 20) & (gy < HOUSE[1] + 16))
    gx, gy = gx[keep], gy[keep]; m_ = len(gx)
    crowd("rice", [(tuft(1), leaves("rice", "6e9a3c", "8bab45", .55))], m_)(np.c_[gx + W.x, gy + W.y, np.full(m_, W.z - .19)], np.c_[np.zeros(m_), np.zeros(m_), rnd.uniform(0, TAU, m_)], rnd.uniform(.75, 1.25, m_))

    broad, bark = foliage("broad"), solid("bark", "4a3a2c", .85, bump=(5, .3))
    spots = [(HOUSE[0] + rnd.uniform(-22, 22), HOUSE[1] + rnd.uniform(18, 30)) for _ in range(9)] + [(x + rnd.normal(0, 3), rnd.uniform(-34, -31)) for x in range(-600, 600, 13) if rnd.random() < .5 and not -70 < x < 50]
    spots += [(x + rnd.normal(0, 6), y + rnd.normal(0, 4)) for x, y in ((-300, 150), (-180, 340), (260, 120), (420, 300), (-520, 420), (150, 460)) for _ in range(int(rnd.integers(4, 9)))]
    kinds = [tree(k + 3, 7.) for k in range(4)]   # four trees, so the groves do not repeat
    for k, (tr, cr) in enumerate(kinds):
        s_ = spots[k::4]; crowd(f"trees{k}", [(tr, bark), (cr, broad)], len(s_))([W + Vector((x, y, .3)) for x, y in s_], [(0, 0, rnd.uniform(0, TAU)) for _ in s_], rnd.uniform(.8, 1.4, len(s_)))
    frond, ring = leaves("frond", "4c7a2a", "6f9334", .6), solid("palmtrunk", "8c8170", .8, bump=(12, .4))
    pals = [(HOUSE[0] + 18 + rnd.uniform(-3, 6), HOUSE[1] - 14 + 3.2 * i + rnd.normal(0, .4)) for i in range(9)] + [(HOUSE[0] - 20 + rnd.normal(0, 1), HOUSE[1] - 12 + 3 * i) for i in range(6)]
    pals += [(x + rnd.normal(0, 1.5), -19 + rnd.normal(0, .5)) for x in range(20, 140, 6) if rnd.random() < .6]
    for k in range(2):
        tr, cr = palm(k + 9); s_ = pals[k::2]
        crowd(f"palms{k}", [(tr, ring), (cr, frond)], len(s_))([W + Vector((x, y, .3)) for x, y in s_], [(0, 0, rnd.uniform(0, TAU)) for _ in s_], rnd.uniform(.85, 1.15, len(s_)))
    culms, tops_, rb = [], [], random.Random(5)
    for i in range(26):   # a bamboo clump behind the house, its narrow leaves on cards at the tops
        a, r = rnd.uniform(0, TAU), rnd.uniform(0, 2.4); h = rnd.uniform(8, 12); lean = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(.5, 2.5)
        base = Vector((r * math.cos(a), r * math.sin(a), 0)); culms.append((tube([base, base + lean * .3 + Vector((0, 0, h * .5)), base + lean + Vector((0, 0, h))], .05, 8, .6), (0, 0, 0)))
        tops_ += [(base + lean * rb.uniform(.6, 1.2) + Vector((rb.gauss(0, .8), rb.gauss(0, .8), h * rb.uniform(.6, 1.05))), lean.normalized()) for _ in range(14)]
    at = W + Vector((HOUSE[0] - 4, HOUSE[1] + 24, .3)); add(join(*culms), solid("culm", "7d8a4a", .4, bump=(20, .2)), None, at); add(cards(tops_, rb, 2.2), foliage("blade"), None, at)
    white, horn, shank = solid("egret", "f2f0e8", .6), solid("bill", "e2b23a", .35), solid("legs", "1e1d1b", .5)
    fe = white.node_tree.nodes["Principled BSDF"]; fe.inputs["Subsurface Weight"].default_value = .25; fe.inputs["Subsurface Scale"].default_value = .02; fe.inputs["Sheen Weight"].default_value = .5   # feathers: light scatters in them
    stand = [(-18.5, -45.5), (-12.5, -38.5), (-6.5, -37), (-12, -40), (-4, -31), (-20, -15), (3, -10), (-9, 0), (8, 6), (-25, 10), (14, 20), (-2, 28), (20, 36), (-14, 44)]
    crowd("egrets", list(zip(egret(), (white, horn, shank))), len(stand))([W + Vector((x, y, -.2)) for x, y in stand], [(0, 0, rnd.uniform(0, TAU)) for _ in stand], rnd.uniform(.9, 1.1, len(stand)))
    flock = crowd("flock", list(zip(egret(True), (white, horn, shank))), 5)
    motes = crowd("motes", [(ball(.012, u=8), solid("mote", "ffe6bc", .5, glow=.6))], 400); drift = rnd.uniform(0, 1, (400, 4))   # pollen and seed down, drifting
    poles, wires = [], []
    for x in range(-440, 441, 44):   # wooden power poles along the road, their wires sagging between them
        poles += [(rod(.13, 9, .03, 10), (x, -27.5, .3)), (box(2.4, .14, .14, .02), (x, -27.5, 8.7))] + [(rod(.06, .2, .01, 8), (x + dy, -27.5, 8.84)) for dy in (-1, 0, 1)]
        if x < 440:
            wires += [(tube([(x, -27.5 + dy, 9.04), (x + 22, -27.5 + dy, 8.3), (x + 44, -27.5 + dy, 9.04)], .012, 4), (0, 0, 0)) for dy in (-1, 0, 1)]
    add(join(*poles), solid("pole", "5b4a3a", .8, bump=(10, .3)), None, W); add(join(*wires), solid("wire", "1d1d1d", .5), None, W)
    (kit, still), rc = carkit(), random.Random(11)

    # the first fab, 1987: standing in the paddies, its lights off until it opens; a car park in front of it
    first, first_lit, _ = fab("first", 170, 100, 24, rnd); first.location = W + Vector(FIRST + (0,))
    lot = [W + Vector((FIRST[0] - 75 + 3 * i, FIRST[1] - 80 - 6.5 * j, .5)) for i in range(36) for j in range(2) if rnd.random() < .7 and not 18 < i < 22]
    park_cars("lot", still, lot, math.pi / 2, rc, (0, 1))
    lp = [(FIRST[0] - 80 + 16 * i, FIRST[1] - y, .5) for i in range(11) for y in (73, 96)]   # the car park's lamps, and a row of trees and a gatehouse along the road
    crowd("lotlamps", [(join((rod(.1, 8, .03, 8), (0, 0, 0)), (box(1.2, .35, .18, .04), (.5, 0, 8))), solid("lotpost", "6b7075", .4, metal=1.)), (box(.8, .26, .06, .02), solid("lotlamp", "ffd9a0", .3, glow=18.))], len(lp))(
        [W + Vector(p_) for p_ in lp], [(0, 0, 0)] * len(lp), np.ones(len(lp)))
    drive = empty(None, W); add(box(8, 140, .3, .05), ground("driveway", "2a2c2e", "34373a", 3., .6), drive, (FIRST[0] - 15, FIRST[1] - 178, 0))   # the driveway in from the farm road, lamps either side
    add(join(*[(box(.15, 3, .02, 0), (FIRST[0] - 15, FIRST[1] - 240 + 6 * k, .31)) for k in range(22)]), solid("drivelane", "d8d4c8", .6), drive)
    dl = [(FIRST[0] - 15 + sx * 5.5, FIRST[1] - 236 + 19 * k) for k in range(7) for sx in (-1, 1)]
    add(join(*[(join((rod(.09, 7, .02, 8), (0, 0, 0)), (box(1.1, .3, .15, .03), (-sx * .5, 0, 7))), (x, y, .3)) for (x, y), sx in zip(dl, [-1, 1] * 7)]), solid("drivepost", "6b7075", .4, metal=1.), drive)
    add(join(*[(box(.7, .24, .06, .02), (x - sx * .9, y, 7.2)) for (x, y), sx in zip(dl, [-1, 1] * 7)]), solid("drivelamp", "ffd9a0", .3, glow=18.), drive)
    lotlights = [spot(700, "ffd7a0", 110, .3, W + Vector((x - sx * .9, y, 7.)), W + Vector((x - sx * .9, y, 0))) for (x, y), sx in zip(dl, [-1, 1] * 7)]
    lotlights += [spot(900, "ffd7a0", 110, .3, W + Vector((x + .5, y, 7.8)), W + Vector((x + .5, y, 0))) for x, y, _ in lp]   # each lamp's pool of light on the cars
    hedge = [(x + rnd.normal(0, .6), FIRST[1] - 104 + rnd.normal(0, .4)) for x in range(-20, 170, 8) if not 52 < x < 68]
    tr, cr = kinds[1]; crowd("lottrees", [(tr, bark), (cr, broad)], len(hedge))([W + Vector((x, y, .3)) for x, y in hedge], [(0, 0, rnd.uniform(0, TAU)) for _ in hedge], rnd.uniform(.75, 1., len(hedge)))
    gate = empty(None, W + Vector((FIRST[0] - 15, FIRST[1] - 108, .3))); add(box(4, 3.4, 3, .06), solid("gatehouse", "e4e2dc", .6), gate); add(box(4.6, 4, .25, .05), solid("gateroof", "5a6066", .4), gate, (0, 0, 3))
    add(box(3.2, .06, 1.1, .01), lit("gatewin", "ffe0b0", 3.), gate, (0, -1.72, 1.2)); add(box(7, .12, .12, .02), solid("barrier", "e8e4dc", .4), gate, (5.6, -2, 1.05)).color = (1, 1, 1, 1)
    add(join(*[(rod(.08, 10, .02, 8), (FIRST[0] - 20 + 3 * k, FIRST[1] - 95, .5)) for k in range(3)]), solid("flagpole", "c9ccce", .3, metal=1.), None, W)
    sign = add(letters(spec.get("sign", ""), 4.5, .35, .04), lit("sign", "f4f1ea", 2.), first, (-34, -68.4, 32.4))

    # today's science park by night: fab after fab, their offices lit, red lights on their stacks, steam lit by the site lamps;
    # lawns and trees along the roads, full car parks, traffic both ways
    park, lights_, stacks = [], [], []
    for k, (x, y, w, d, h) in enumerate(PARK):
        o, li, tops = fab(f"fab{k}", w, d, h, rnd, TONES[k % len(TONES)]); o.location = W + Vector((x, y, 0)); park.append(o); lights_.append(li); stacks += [o.location + t for t in tops[::3]]
        fl = [area(160000, "ffe7cc", w * .7, 3, W + Vector((x, y - d / 2 - 30, 2)), W + Vector((x, y - d / 2, h * .6))), area(70000, "dfe8ff", d * .6, 3, W + Vector((x + w / 2 + 25, y, 2)), W + Vector((x + w / 2, y, h * .5)))]   # floodlights on the facades
        for f_ in fl:
            f_.data.spread = math.radians(35)
        park += fl
    add(box(1700, 1100, .45, .1), ground("lawn", "2c4220", "3f5a2a", .6, .9), None, W + Vector((0, 860, 0)))
    for y in (420, 560, 830, 1110, 1380):
        street(W + Vector((0, y, .45)), 1700, 12)
    for x in (-760, -520, -180, 180, 560):
        street(W + Vector((x, 950, .46)), 820, 10, False)
    lamps = [(x, y + s_ * 9, .45) for y in (420, 560, 830, 1110, 1380) for x in range(-840, 841, 36) for s_ in (-1, 1)]
    streetlights = [spot(3500, "ffd2a0", 120, .25, W + Vector((x + .6, y, 8.9)), W + Vector((x + .6, y, 0))) for x, y, _ in lamps[::2]]   # every other lamp's light on the road
    park += streetlights
    crowd("lamps", [(join((rod(.12, 9, .03, 8), (0, 0, 0)), (box(1.4, .4, .2, .05), (.6, 0, 9))), solid("lamppost", "6b7075", .4, metal=1.)), (box(.9, .3, .08, .02), solid("lamphead", "ffd9a0", .3, glow=14.))], len(lamps))(
        [W + Vector(p_) for p_ in lamps], [(0, 0, 0)] * len(lamps), np.ones(len(lamps)))
    rows = [(x + rnd.normal(0, 1.), y + s_ * 15) for y in (560, 830, 1110, 1380) for x in range(-830, 831, 14) for s_ in (-1, 1) if rnd.random() < .7 and all(abs(x - c) > 12 for c in (-760, -520, -180, 180, 560))]
    clumps = []
    for _ in range(900):   # trees in clumps across the lawns, clear of the fabs and the roads
        cx, cy = rnd.uniform(-840, 840), rnd.uniform(330, 1400)
        if any(abs(cx - x) < w / 2 + 45 and abs(cy - y) < d / 2 + 70 for x, y, w, d, h in PARK) or any(abs(cy - ry) < 22 for ry in (420, 560, 830, 1110, 1380)) or any(abs(cx - rx) < 18 for rx in (-760, -520, -180, 180, 560)):
            continue
        clumps += [(cx + rnd.normal(0, 7), cy + rnd.normal(0, 7)) for _ in range(int(rnd.integers(3, 9)))]
    tr, cr = kinds[2]; crowd("lawntrees", [(tr, bark), (cr, broad)], len(clumps))([W + Vector((x, y, .45)) for x, y in clumps], [(0, 0, rnd.uniform(0, TAU)) for _ in clumps], rnd.uniform(.9, 1.6, len(clumps)))
    tr, cr = kinds[0]; crowd("streettrees", [(tr, bark), (cr, broad)], len(rows))([W + Vector((x, y, .45)) for x, y in rows], [(0, 0, rnd.uniform(0, TAU)) for _ in rows], rnd.uniform(.9, 1.2, len(rows)))
    parked = [W + Vector((x + 3 * i, y - d / 2 - 40 - 6.5 * j, .5)) for x, y, w, d, h in PARK for i in range(int(w * .3 / 3)) for j in range(3) if rnd.random() < .8]
    park_cars("parked", still, parked, math.pi / 2, rc)
    lanes = [(y + o_, s_) for y in (420, 560, 830, 1110) for o_, s_ in ((-2.6, 1), (2.6, -1))]
    traffic = [fleet(f"traffic{j}", kit, 40, rc, (0, 1)) for j in range(len(lanes))]
    vapour = steam(); plumes = [(s_, k, add(ball(1., u=24), vapour, None, s_)) for s_ in stacks for k in range(3)]

    fields, factory = A.view("fields"), A.view("factory")
    built = lambda t: A.flash(t) or (fields is None or t > fields[1] + 1)   # the first fab stands once the camera has left the fields

    def state(t):
        today = A.flash(t)
        dusk = .72 if today else .55 * io(seg(t, fields[1] + .5, factory[0] - .5)) if fields and factory else .55 if factory and not fields else 0.   # the park by night; the paddies at sunset; the first fab opening at dusk
        night.default_value = dusk; skyglow.default_value = 1.1 * (1 - .7 * dusk ** 1.5); A.sun.data.energy = POWER * (1 - dusk) ** 2.2; A.sun.data.color = Vector(rgb("ff9a55")[:3]).lerp(Vector(rgb("ff6a3a")[:3]), min(1, dusk * 1.8))
        show(first, built(t) and (today or factory is not None))
        show(drive, built(t) and not today and factory is not None)
        for o in lotlights:
            o.hide_render = not (built(t) and not today and factory is not None)
        on = 1. if today else io(seg(t, factory[0] + 1.1, factory[0] + 1.7)) if factory else 0.   # the first fab opens: its lights come on
        first_lit.color = (on, 1, 1, 1); sign.color = (.2 + .8 * on, 1, 1, 1)
        for o in park:
            show(o, today)
        motes([W + Vector((-45 + 75 * a + .6 * math.sin(.4 * t + 9 * d), -52 + ((60 * b + .5 * t) % 75), .4 + 6 * c + .3 * math.sin(.7 * t + 5 * a))) for a, b, c, d in drift], np.zeros((400, 3)), .6 + .8 * drift[:, 3])
        flock([W + Vector((-60 + 5.5 * t + 9 * k, 40 + 14 * k, 13 + 3 * k)) for k in range(5)], [(0, .1 * math.sin(t + k), 0) for k in range(5)], np.ones(5))
        for j, ((y, s_), groups) in enumerate(zip(lanes, traffic)):   # forty cars a lane, east and west
            for put, mine in groups:
                put([W + Vector((((k * 43.7 + s_ * 13.5 * t + 61 * j) % 1700) - 850, y, .5)) for k in mine], [(0, 0, 0 if s_ > 0 else math.pi)] * len(mine), np.ones(len(mine))); show(put.obj, today)
        for s_, k, o in plumes:   # steam: puffs rising off the stacks, swelling and thinning as they go
            q = (t * .16 + k / 3) % 1.; show(o, today); o.location = s_ + Vector((14 * q * q, 4 * q, 2 + 34 * q)); o.scale = (3 + 13 * q,) * 3; o.color = (.12 * (1 - q) ** 1.5, 1, 1, 1)
    return state, dome


def cleanroom(W, spec, rnd, A):
    # the cleanroom: a long white bay under a ceiling of filter panels, tools either side of a glossy aisle, pods on rails overhead,
    # and at its far end, behind glass, the yellow light of the lithography bay
    L0, L1, LY, HW, H = -12., 100., 72., 15., 5.2
    fl, nd, l = nodes("cleanfloor"); p = nd["Principled BSDF"]; tc, bk, dots, mr, mx = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeMapRange"), nd.new("ShaderNodeMix")
    for b_, s_, mo, c1, c2, c3 in ((bk, .6, .006, "c7cbcc", "bfc3c4", "7d8284"), (dots, .025, .006, "c3c7c8", "c3c7c8", "50555a")):   # raised tiles, each perforated
        b_.offset = 0.; b_.inputs["Scale"].default_value = 1.; b_.inputs["Brick Width"].default_value = s_; b_.inputs["Row Height"].default_value = s_; b_.inputs["Mortar Size"].default_value = mo
        b_.inputs["Color1"].default_value = rgb(c1); b_.inputs["Color2"].default_value = rgb(c2); b_.inputs["Mortar"].default_value = rgb(c3); l.new(tc.outputs["Object"], b_.inputs["Vector"])
    mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = .5; l.new(bk.outputs["Color"], mx.inputs[6]); l.new(dots.outputs["Color"], mx.inputs[7]); l.new(mx.outputs[2], p.inputs["Base Color"])
    l.new(bk.outputs["Fac"], mr.inputs["Value"]); mr.inputs["To Min"].default_value = .12; mr.inputs["To Max"].default_value = .3; l.new(mr.outputs[0], p.inputs["Roughness"]); p.inputs["Metallic"].default_value = 1.
    add(box(2 * HW, L1 - L0, .1, 0), fl, None, W + Vector((0, (L0 + L1) / 2, -.1)))
    for c, a, b_, glow in (("f2f5ff", L0, LY, 1.5), ("ffc24a", LY, L1, 1.6)):   # the ceiling: filter panels in dark frames, white, then yellow
        cl, nd, l = nodes(f"ceiling{c}"); p = nd["Principled BSDF"]; bk, tc = nd.new("ShaderNodeTexBrick"), nd.new("ShaderNodeTexCoord")
        bk.offset = 0.; bk.inputs["Scale"].default_value = 1.; bk.inputs["Brick Width"].default_value = 1.2; bk.inputs["Row Height"].default_value = 1.2; bk.inputs["Mortar Size"].default_value = .045
        bk.inputs["Color1"].default_value = rgb(c); bk.inputs["Color2"].default_value = rgb(c); bk.inputs["Mortar"].default_value = rgb("6a7076"); l.new(tc.outputs["Object"], bk.inputs["Vector"])
        p.inputs["Base Color"].default_value = rgb("3a3d40"); l.new(bk.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
        add(box(2 * HW, b_ - a, .1, 0), cl, None, W + Vector((0, (a + b_) / 2, H)))
    panel = clad("cleanwall", "eceeec", .45)
    for x in (-HW, HW):
        add(box(.2, L1 - L0, H, 0), panel, None, W + Vector((x, (L0 + L1) / 2, 0)))
    for y in (L0, L1):
        add(box(2 * HW, .2, H, 0), panel, None, W + Vector((0, y, 0)))
    add(box(2 * HW, .06, H, 0), glass("bayglass", "f3f0e2", .02), None, W + Vector((0, LY, 0)))
    add(join(*[(box(.12, .14, H, .02), (-HW + i * 2.5, 0, 0)) for i in range(13)]), solid("baymullion", "c9ccce", .3, metal=1.), None, W + Vector((0, LY, 0)))
    for k in range(4):
        area(240, "eef2ff", 24, 16, W + Vector((0, L0 + 10 + k * 18, H - .3)), W + Vector((0, L0 + 10 + k * 18, 0)))
    area(260, "ffc860", 26, 24, W + Vector((0, (LY + L1) / 2, H - .3)), W + Vector((0, (LY + L1) / 2, 0)))
    add(join(*[(box(.12, L1 - L0, .005, 0), (s_ * 2.6, (L0 + L1) / 2, 0)) for s_ in (-1, 1)]), solid("aisleline", "e3bd2d", .5), None, W)
    skins = [solid("tool", "eeeeea", .3, coat=.4), solid("toolgrey", "a8b0b6", .32, coat=.3), solid("toolsteel", "c4c9cd", .22, metal=1.)]
    view, inner, screen, port = glass("toolglass", "dfe8ee", .02), solid("toolinner", "3f8fe0", .4, glow=2.4), solid("screen", "bcd6ff", .2, glow=3.), solid("port", "b9bcbc", .3, metal=1.)
    lamps_ = [solid(f"lamp{c}", c, .3, glow=g) for c, g in (("3cff7a", 14.), ("ffb02e", 4.), ("ff3b2b", 2.))]
    holds = []
    for side in (-1, 1):
        for x0 in (2.8, 8.6):
            y = L0 + 3
            while y < L1 - 6:
                ln, dp, ht = rnd.choice((2.6, 3.4, 4.6, 5.8)), rnd.uniform(2.4, 3.4), rnd.uniform(2.1, 2.8); at = W + Vector((side * (x0 + dp / 2), y + ln / 2, 0)); face = -side * dp / 2
                add(box(dp, ln, ht, .08), skins[int(rnd.integers(3))], None, at)
                if rnd.random() < .7:   # a window into the tool, lit blue inside
                    add(box(.05, ln * .5, ht * .3, .01), view, None, at + Vector((face - side * .02, -ln * .05, ht * .42)))
                    add(box(.05, ln * .45, ht * .26, .01), inner, None, at + Vector((face + side * .12, -ln * .05, ht * .44)))
                add(box(.04, .5, .32, .01), screen, None, at + Vector((face - side * .02, ln * .35, 1.35)))
                add(box(.5, ln * .9, .06, .01), port, None, at + Vector((face - side * .25, 0, 1.0)))
                if rnd.random() < .75:
                    holds.append((at + Vector((face - side * .25, -ln * .2, 1.06)), 0. if side > 0 else math.pi))
                lx = at + Vector((side * dp * .3, -ln / 2 + .3, ht)); add(rod(.035, .1, .005, 12), port, None, lx)
                for j, m in enumerate(lamps_):
                    add(rod(.045, .09, .01, 16), m, None, lx + Vector((0, 0, .12 + .1 * j)))
                y += ln + rnd.uniform(.5, 1.1)
    foup, front, discs = solid("foup", "e9e8e2", .3, coat=.6), glass("foupwindow", "eef0f0", .05), solid("discs", "8fb4b0", .15, metal=1.)
    shell, window = join((box(.34, .38, .34, .05), (.04, 0, 0))), join((box(.01, .36, .3, .005), (-.2, 0, .02)))   # a FOUP: its shell, a clear front onto its wafers
    wafers = join(*[(rod(.15, .004, .001, 24), (0, 0, .05 + .022 * i)) for i in range(10)])
    crowd("foups", [(shell, foup), (window, front), (wafers, discs)], len(holds))([p_ for p_, _ in holds], [(0, 0, r_) for _, r_ in holds], np.ones(len(holds)))
    rail = solid("rail", "4a5055", .35, metal=1.)
    for x in (-1.7, 1.7, -5.5, 5.5):
        add(box(.14, L1 - L0, .16, .01), rail, None, W + Vector((x, (L0 + L1) / 2, H - .7)))
    rider = join((box(.6, .7, .32, .06), (0, 0, .36)), (box(.04, .04, .36, .005), (0, 0, 0)))
    pods = [crowd(f"pods{x}", [(rider, solid("oht", "d8dad8", .35, coat=.4)), (join((shell, (0, 0, -.4))), foup), (join((wafers, (0, 0, -.4))), discs)], 9) for x in (-1.7, 1.7, -5.5, 5.5)]

    def state(t):
        for x, put in zip((-1.7, 1.7, -5.5, 5.5), pods):   # pods running along the rails, each rail its own way
            ys = [L0 + 2 + (k * 11.3 + (1 if x > 0 else -1) * 2.4 * t + 3 * x) % (L1 - L0 - 4) for k in range(9)]
            put([W + Vector((x, y, H - 1.18)) for y in ys], [(0, 0, 0)] * 9, np.ones(9))
    return state, None


BUILD = {"valley": valley, "cleanroom": cleanroom}
