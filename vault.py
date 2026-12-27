"""Berkshire as a bright bank vault lined with steel safe-deposit boxes. Each move slides one box out of the wall and opens it on
what was bought: a little brick mill whose windows go dark, a stack of insurance policies, a box of chocolates, then one business
after another down both walls. At the end of the aisle the round vault door swings open on the float, stacked higher and higher."""
from goods import shelf
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.35, "AgX - Medium High Contrast"
AX, L, WH = 2.3, 13., 3.4               # the aisle's half width, its length, the walls' height
BIG, SMALL = (.62, .5), (.31, .25)      # deposit box fronts: the two lower rows big, the rest small
SLOTS = [(-1 if k % 2 == 0 else 1, .315 + .63 * (1 + round(k * 1.3))) for k in range(14)]   # along the aisle in the order he bought
WHO = ["mill", "ins", "sees"] + [f"b{k}" for k in range(8)] + [f"i{j}" for j in range(3)]


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(12); world("e9e6df", .5)
    marble, nd, l = nodes("marble"); p = nd["Principled BSDF"]; nz, rp, wv = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB"), nd.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 1.2; wv.inputs["Distortion"].default_value = 14.; wv.inputs["Detail"].default_value = 6.; l.new(wv.outputs["Fac"], rp.inputs["Fac"])
    rp.color_ramp.elements[0].color = rgb("f1eee8"); rp.color_ramp.elements[1].color = rgb("c9c3ba"); rp.color_ramp.elements[0].position = .55; l.new(rp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .06; p.inputs["Coat Weight"].default_value = .6
    add(box(AX * 2 + 1.4, L + 8, .2, 0), marble, None, (0, L / 2, -.2))
    stone, steel, brass, satin = solid("stone", "e6dfd2", .7, bump=(5, .08)), solid("steel", "c9ccd1", .18, metal=1.), solid("brass", "c9a25a", .25, metal=1.), solid("satin", "d2d6da", .26, metal=1.)
    add(box(AX * 2 + 1.4, L + 8, .3, 0), stone, None, (0, L / 2, WH + .4))
    for k, y in enumerate(np.arange(-.5, L + 1, 2.4)):   # long light panels in the ceiling
        area(260, "f6f8fb", 1.6, .7, (0, y, WH + .38), (0, y, 0)); add(box(1.7, .8, .02, 0), solid("panel", "ffffff", glow=6.), None, (0, y, WH + .38))
    # the two walls of boxes: one crowd of fronts, each with a keyhole and a little brass number plate
    front = join((box(.3, .028, .24, .006), (0, 0, 0)), (rod(.012, .01, .002, 12), Matrix.Translation((.08, -.016, .14)) @ Matrix.Rotation(math.pi / 2, 4, "X")))
    plate = join((box(.06, .01, .022, .002), (-.08, -.018, .16)))
    bigf = join((box(.61, .028, .49, .008), (0, 0, 0)), (box(.16, .03, .03, .006), (0, -.02, .34)))
    pts, bigs, taken = [], [], {(s, y) for s, y in SLOTS}
    for s in (-1, 1):
        for y in np.arange(0, L, .63):
            for row in (0, 1):
                if row == 0 or not any(s == a and abs(y + .315 - b) < .2 for a, b in taken):
                    bigs.append((s * (AX + .014), y + .315, .02 + row * .51))
            for z in np.arange(1.06, WH - .1, .255):
                for dy in (0, .315):
                    pts.append((s * (AX + .014), y + dy + .1575, z))
    def wall(name, parts, at):
        put = crowd(name, parts, len(at)); A = np.array(at, np.float32); turn = np.c_[np.zeros(len(at)), np.zeros(len(at)), np.where(A[:, 0] < 0, math.pi / 2, -math.pi / 2)]
        put(A, turn, np.ones(len(at)))
    wall("small", [(front, satin)], pts); wall("plates", [(plate, brass)], pts); wall("big", [(bigf, satin)], bigs)
    for s in (-1, 1):
        add(box(.3, L + .4, WH + .4, 0), stone, None, (s * (AX + .18), L / 2 - .1, 0))

    # the drawers that come out, each with what was bought inside
    goods = shelf(steel); drawers = []
    tray, papers = solid("tray", "8f9499", .3, metal=1.), solid("papers", "f2eee4", .9)
    for k, (s, y) in enumerate(SLOTS):
        g = empty(None, (s * (AX + .014), y, .53), (0, 0, -s * math.pi / 2))
        lid = empty(g, (0, 0, 0)); add(box(.61, .028, .49, .008), satin, lid, (0, 0, 0)); add(box(.16, .03, .03, .006), brass, lid, (0, -.02, .34))
        add(box(.58, .9, .02, .003), tray, g, (0, .46, .02)); add(box(.02, .9, .12, .003), tray, g, (-.29, .46, .02)); add(box(.02, .9, .12, .003), tray, g, (.29, .46, .02)); add(box(.58, .02, .12, .003), tray, g, (0, .9, .02))
        who = WHO[k]; it = empty(g, (0, .46, .04)); it.scale = (.2, .2, .2)
        if who == "mill":
            add(box(2.2, 1.6, 1.1, .03), solid("minibrick", "8f4a32", .85, bump=(40, .4)), it); add(box(2.3, 1.7, .12, .02), solid("miniroof", "3b3f44", .7), it, (0, 0, 1.1)); add(rod(.18, 2.6, .02, 16), solid("minibrick", "8f4a32", .85), it, (.85, .5, 0))
            glowm = solid("millglow", "ffc98a", glow=0.); g["glow"] = glowm.name
            for x in np.arange(-.8, .9, .4):
                add(box(.22, .02, .35, 0), glowm, it, (x, -.81, .45))
        elif who in ("ins", "i0", "i1", "i2"):
            for z in range(10):
                add(box(1.8, 1.3, .07, .01), papers, it, (rnd.normal(0, .04), rnd.normal(0, .04), z * .075))
            add(box(1.9, .25, .02, 0), solid("ribbon", "8b1a1a", .5), it, (0, 0, .76))
        else:
            for me_, m_, loc in goods[0 if who == "sees" else int(who[1:]) + 1]:
                add(me_, m_, it, loc, smooth=True)
        lit = spot(0, "fff3e2", 40, .05, (s * (AX - 1.1), y, 1.7), (s * (AX - .4), y, .6)); drawers.append((g, lit, who, lid))

    # the end of the aisle: the round door standing open, the float stacked beyond it
    for x0, x1 in ((-AX - .3, -1.9), (1.9, AX + .3)):
        add(box(x1 - x0, .6, WH + .4, 0), satin, None, ((x0 + x1) / 2, L + .3, 0))
    add(box(3.8, .6, WH + .4 - 3.6, 0), satin, None, (0, L + .3, 3.6))
    vd = empty(None, (-1.85, L, 0)); add(rod(1.8, .7, .08, 72), steel, vd, (1.8, -.35, 1.8), (math.pi / 2, 0, 0), smooth=True)
    for a in range(12):
        add(rod(.1, 1., .02, 12), steel, vd, (1.8 + 1.5 * math.cos(TAU * a / 12), -.5, 1.8 + 1.5 * math.sin(TAU * a / 12)), (math.pi / 2, 0, 0))
    add(rod(.35, .2, .03, 32), brass, vd, (1.8, -.85, 1.8), (math.pi / 2, 0, 0))
    room = area(0, "fff1dc", 3.6, 5, (0, L + 3.5, WH - .1), (0, L + 3.5, 0)); add(box(4.6, 6, .2, 0), marble, None, (0, L + 3.6, -.2)); add(box(4.6, .3, WH + .4, 0), stone, None, (0, L + 6.5, 0))
    for sx in (-1, 1):
        add(box(.3, 6, WH + .4, 0), stone, None, (sx * 2.3, L + 3.6, 0))
    cash, band = solid("cash", "9fb38a", .7, bump=(30, .1)), solid("band", "e9e2cf", .6); bun = join((box(.6, .26, .12, .01), (0, 0, 0)), (box(.12, .27, .125, .005), (0, 0, 0)))
    slots = np.array([(-1.6 + .64 * i, L + 1.4 + .3 * j, h * .125) for i in range(6) for j in range(16) for h in range(22)])
    slots = slots[np.argsort(slots[:, 2] + rnd.uniform(0, .4, len(slots)))]; heap = crowd("float", [(bun, cash)], len(slots)); turns = np.c_[np.zeros(len(slots)), np.zeros(len(slots)), rnd.normal(0, .04, len(slots))]

    def on_of(who, t):
        if who in ("mill", "ins", "sees"):
            return {"mill": P.mill(t)[0], "ins": P.ins(t), "sees": P.sees(t)[0]}[who]
        return P.biz(t, int(who[1:])) if who[0] == "b" else P.ins2(t, int(who[1:]))
    S = dict(zip(WHO, SLOTS)); at = lambda w_, dz=0: (S[w_][0] * (AX - .5), S[w_][1] + .05, .62 + dz)
    shots = [("h", (.5, -1.8, 1.65), (-.4, 6, .45), 22), ("m1", (-.9, S["mill"][1] - .9, 1.75), at("mill"), 30), ("m2", (-.7, S["mill"][1] - .7, 1.6), at("mill"), 34), ("m3", (.9, S["ins"][1] - .9, 1.75), at("ins"), 30),
             ("m4", (.7, S["ins"][1] - .7, 1.6), at("ins"), 34), ("m5", (0, L - 4.6, 1.6), (0, L + 2.5, .9), 26), ("m6", (-.9, S["sees"][1] - .9, 1.75), at("sees"), 30), ("m7", (.3, 1.0, 2.2), (-.2, 7.5, .6), 22),
             ("m8", (-.9, S["i1"][1] - 1.0, 1.8), at("i1"), 30), ("m9", (.2, L - 3.8, 1.5), (0, L + 2.6, .9), 28), ("m10", (.5, -1.6, 1.7), (-.4, 6, .85), 22), ("z", (.55, -2.1, 1.75), (-.4, 6, .9), 22)]

    def pose(t):
        bought, dying = P.mill(t); w_ = P.float(t)
        for g, lit, who, lid in drawers:
            on = on_of(who, t); lid.rotation_euler.x = math.radians(88 * io(seg(on, .55, 1.))); g.location.x = math.copysign(AX + .014, g.location.x) - math.copysign(.85 * out(on), g.location.x); lit.data.energy = 60 * on
            if who == "mill":
                bpy.data.materials[g["glow"]].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14 * (1 - dying) * on
        room.data.energy = 1400 * P.ins(t); vd.rotation_euler.z = math.radians(-100 * out(P.on(t, P.c("m5", 1), 1.4)))
        heap(slots, turns, (np.arange(len(slots)) < int(len(slots) * w_ * (P.ins(t) > .5))).astype(np.float32))
        loc, at_, lens = glide(t, clip, shots, 2., .06); shoot(loc, at_, lens, 3.2 if lens < 28 else 2.2)
    return pose
