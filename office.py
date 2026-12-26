"""Berkshire as one office seen across sixty years. The sun swings through the window again and again as time passes; through the
glass the old mill stands, and towers rise behind it one by one. Inside, each move leaves something behind: a certificate framed on
the wall, cash on the desk, filing cabinets filling a wall, a safe in the corner filling with the float, a box of chocolates, frame
after frame, until the light turns to evening on a room full of what he built."""
from goods import note
from plot import Buffett
from stage import *

EXPOSURE, GRADE = -.15, "AgX - Medium High Contrast"
RW, RD, RH = 6.4, 5.2, 3.2            # the room: x -3.2..3.2, y 0..5.2, z 0..3.2
FRAMES = [(y, z) for z in (2.3, 1.55) for y in (.9, 1.75, 2.6, 3.45, 4.3)] + [(y, 2.95) for y in (1.3, 3.9)]


def build(clip):
    import desk
    P = Buffett(clip); desk.pictures(); rnd = np.random.default_rng(8)
    w = bpy.context.scene.world.node_tree; sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.altitude = 30
    w.links.new(sky.outputs[0], w.nodes["Background"].inputs[0]); bg = w.nodes["Background"].inputs[1]; bg.default_value = .25
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.angle = math.radians(.7)

    plaster, trim, floor = solid("plaster", "e9e1d3", .85, bump=(8, .05)), solid("trim", "f3efe6", .4, coat=.3), solid("floor", "6b4428", .3, coat=.5, bump=(18, .08))
    walnut = solid("walnut", "4a2a17", .3, coat=.7, bump=(40, .05)); brass, steel, leather = solid("brass", "c9a25a", .25, metal=1.), solid("steel", "c4c8cc", .2, metal=1.), solid("leather", "2b1a12", .5, coat=.3)
    add(box(RW + .4, RD + .4, .2, 0), floor, None, (0, RD / 2, -.2)); add(box(RW + .4, RD + .4, .2, 0), plaster, None, (0, RD / 2, RH)); add(box(RW + .4, .2, RH, 0), plaster, None, (0, -.12, 0))
    add(box(.2, RD, RH, 0), plaster, None, (-RW / 2 - .1, RD / 2, 0)); add(box(.2, RD, RH, 0), plaster, None, (RW / 2 + .1, RD / 2, 0))
    for x0, x1 in ((-RW / 2, -1.6), (1.6, RW / 2)):   # the back wall round one big window
        add(box(x1 - x0, .25, RH, 0), plaster, None, ((x0 + x1) / 2, RD + .12, 0))
    add(box(3.2, .25, .75, 0), plaster, None, (0, RD + .12, 0)); add(box(3.2, .25, .45, 0), plaster, None, (0, RD + .12, RH - .45))
    for x in (-1.6, -.53, .53, 1.6):
        add(box(.07, .1, RH - 1.2, .01), solid("mullion", "2a2522", .5), None, (x, RD + .02, .75))
    for z in (.75, 1.75, RH - .45):
        add(box(3.2, .1, .07, .01), solid("mullion", "2a2522", .5), None, (0, RD + .02, z - .035))
    add(box(3.3, .35, .05, .01), trim, None, (0, RD - .05, .72))
    for sx in (-1, 1):
        add(box(.04, RD, .12, 0), trim, None, (sx * (RW / 2 - .02), RD / 2, 0))
    haze, nd, l = nodes("haze"); nd.remove(nd["Principled BSDF"]); vol = nd.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = .03; vol.inputs["Anisotropy"].default_value = .55
    l.new(vol.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(RW - .1, RD - .1, RH - .1, 0), haze, None, (0, RD / 2, .05))
    add(box(3.4, 2.4, .012, .004), solid("rug", "24324a", .95, bump=(200, .2)), None, (0, 2.6, 0))

    # outside: a street, the old mill and its chimney, and the towers that rise behind it
    add(box(400, 300, .2, 0), solid("ground", "8d8a80", .8), None, (0, 160, -4.2)); bricks = solid("millbrick", "7a3a26", .85, bump=(2, .4))
    add(box(14, 7, 6, .05), bricks, None, (-4, 26, -4)); add(box(14.4, 7.4, .6, .05), solid("millroof", "3b3f44", .7), None, (-4, 26, 2)); add(rod(.9, 22, .05, 24), bricks, None, (3.4, 27, -4))
    for x in np.arange(-10, 3, 1.6):
        add(box(.8, .1, 1.6, 0), solid("millwin", "2b2f33", .2), None, (x, 22.45, -1.5))
    glassf = solid("tower", "7f95a3", .08, metal=1.); towers = []
    for k, (x, y, h) in enumerate([(-27, 60, 40), (26, 56, 52), (-36, 80, 58), (34, 72, 44), (-46, 95, 50), (44, 92, 62), (-56, 70, 36), (54, 110, 56)]):
        t_ = add(box(9, 9, h, .1), glassf, None, (x, y, -4)); towers.append(t_)
    area(110, "f4efe6", 5, 1.2, (0, .5, RH - .05), (0, 2.2, 0))   # the room behind the camera, lit too
    deskg = empty(None, (0, 2.6, 0))
    add(box(2.0, .95, .06, .01), walnut, deskg, (0, 0, .74))
    for sx in (-.78, .78):
        add(box(.42, .88, .72, .02), walnut, deskg, (sx, 0, .02))
    add(box(1.18, .05, .6, .01), walnut, deskg, (0, .42, .12)); add(box(.55, .4, .006, .002), solid("blotter", "1d3a2c", .55), deskg, (0, -.05, .8))
    add(rod(.07, .02, .004), brass, deskg, (.7, .2, .8)); add(rod(.008, .32, .002, 12), brass, deskg, (.7, .2, .8)); add(lathe([(.13, 0), (.11, .03), (.03, .09), (0, .095)], 32), solid("shade", "1f6b45", .2, coat=1.), deskg, (.7, .2, 1.1), smooth=True)
    bulb = solid("bulb", "ffd59a", glow=0.); add(ball(.03, u=12), bulb, deskg, (.7, .2, 1.1)); dl = lamp(0, "ffc98a", .03, (.7, 2.8, 1.08))
    chair = empty(None, (0, 3.45, 0)); add(box(.6, .55, .1, .04), leather, chair, (0, 0, .45)); add(box(.6, .1, .7, .04), leather, chair, (0, .26, .5)); add(rod(.03, .45, .01, 12), steel, chair)
    book = add(box(.32, .24, .04, .005), solid("ledger", "5a1a16", .5, bump=(80, .2)), deskg, (-.3, -.05, .8)); book.rotation_euler.z = .1
    cash_ = [add(box(.156, .066, .012 * (k + 1), .001), solid("cashstack", "a9b892", .7), deskg, (-.65 + .17 * (k % 2), -.2 + .08 * (k // 2), .8)) for k in range(4)]
    letters_ = add(box(.22, .3, .2, .003), solid("letters", "f2eee4", .9), deskg, (.35, -.25, .8))
    sees = empty(deskg, (.15, .25, .8)); sees.scale = (.09, .09, .09)
    import goods
    for me_, m_, loc in goods.shelf(steel)[0]:
        add(me_, m_, sees, loc)

    # filing cabinets along the left wall, the safe in the far corner
    cabs = []
    for k in range(8):
        g = empty(None, (-RW / 2 + .4, .6 + (k % 4) * .62, 0 if k < 4 else 1.42)); add(box(.7, .58, 1.4, .02), solid("cab", "5f6f62", .45, coat=.3), g)
        for d in range(3):
            add(box(.04, .45, .3, .01), solid("cab", "5f6f62", .45, coat=.3), g, (.36, 0, .15 + d * .43)); add(box(.03, .14, .03, .005), brass, g, (.39, 0, .35 + d * .43))
        cabs.append(g)
    safe = empty(None, (-2.0, RD - .6, 0)); sm_ = solid("safe", "2e3a34", .35, coat=.6)
    for w_, d_, h_, at in ((.8, .06, 1.4, (0, .37, 0)), (.06, .8, 1.4, (-.37, 0, 0)), (.06, .8, 1.4, (.37, 0, 0)), (.8, .8, .06, (0, 0, 0)), (.8, .8, .06, (0, 0, 1.34))):   # a hollow box, open at the front
        add(box(w_, d_, h_, .01), sm_, safe, at)
    door = empty(safe, (-.4, -.4, .05)); add(box(.7, .08, 1.3, .02), solid("safedoor", "2e3a34", .35, coat=.6), door, (.35, -.04, 0)); add(rod(.1, .05, .01, 32), brass, door, (.35, -.1, .7), (math.pi / 2, 0, 0))
    sh = solid("safeshelf", "8c8f90", .4, metal=1.)
    for z in (.35, .7, 1.05):
        add(box(.66, .6, .02, 0), sh, safe, (0, -.05, z))
    bun = join((box(.156, .066, .05, .001), (0, 0, 0)), (box(.03, .068, .052, .0005), (0, 0, 0)))
    slots = np.array([(safe.location.x - .24 + .16 * i, safe.location.y - .33 + .075 * j, z + .07 + .05 * h) for z in (.0, .35, .7, 1.05) for i in range(4) for j in range(7) for h in range(5)])
    slots = slots[np.argsort(slots[:, 2] + rnd.uniform(0, .5, len(slots)))]; heap = crowd("safecash", [(bun, solid("bun", "a9b892", .7))], len(slots))

    # the frames on the right wall: the mill, the policy, the candy box, then every business
    fr = solid("frame", "1b1714", .35, coat=.6); frames = []
    pics = ["cert.png", "policy.png", "lid"] + ["biz.png"] * 8 + ["policy.png"]
    import board
    for k, ((y, z), f) in enumerate(zip(FRAMES, pics)):
        tall = f == "policy.png"; w_, h_ = (.42, .56) if tall else (.62, .45); g = empty(None, (RW / 2 - .04, y, z), (0, 0, -math.pi / 2))
        add(box(w_ + .08, .04, h_ + .08, .01), fr, g, (0, 0, -(h_ + .08) / 2)); m = board.label() if f == "lid" else printed(f, .6)
        add(mesh([(-w_ / 2, -.021, -h_ / 2), (w_ / 2, -.021, -h_ / 2), (w_ / 2, -.021, h_ / 2), (-w_ / 2, -.021, h_ / 2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), m, g)
        frames.append(g)

    shots = [("h", (2.85, .25, 1.75), (-1.5, 4.4, .75), 14), ("m1", (.5, 3.6, 1.55), (-2.5, 26, 1.), 30), ("m2", (.35, 1.75, 1.45), (-.5, 2.45, .82), 36), ("m3", (.3, .7, 1.75), (3.2, 1.65, 2.15), 30),
             ("m4", (.9, 1.6, 1.45), (.35, 2.4, .86), 40), ("m5", (-.1, 2.7, 1.45), (-2.0, 4.6, .75), 30), ("m6", (-.35, 1.7, 1.3), (.15, 2.85, .86), 42), ("m7", (-2.0, .35, 1.7), (3.2, 2.8, 1.95), 16),
             ("m8", (1.9, .3, 1.9), (-3.2, 2.2, 1.5), 16), ("m9", (-.2, 2.9, 1.5), (-2.0, 4.6, .8), 32), ("m10", (-2.0, .22, 1.7), (2.2, 4.0, .85), 14), ("z", (-2.05, .2, 1.75), (2.2, 4.0, .9), 14)]

    def pose(t):
        bought, dying = P.mill(t); b = P.ins(t); s, back = P.sees(t); w_ = P.float(t); late = 1. if P.flash(t) else seg(t, clip.t0("m10"), clip.t0("m10") + 3.)
        az = math.radians(180 + 15 * math.sin(t * TAU / 9.)); el = math.radians(lerp(24, 11, late) + 5 * math.cos(t * TAU / 9.))   # the days going by
        sky.sun_elevation, sky.sun_rotation = el, math.atan2(-math.cos(az), math.sin(az)); sun.rotation_euler = (math.pi / 2 - el, 0, az); sun.data.energy = lerp(12., 8., late); sun.data.color = mix(rgb("fff0dc")[:3], rgb("ffb26a")[:3], late)
        bg.default_value = lerp(.3, .18, late); dl.data.energy = 25 * late; bulb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 30 * late
        for k, g in enumerate(frames):
            on = [bought, b, s][k] if k < 3 else P.biz(t, min(k - 3, 7)) if k < 11 else P.ins2(t, 2); show(g, on > .5)
        for k, tw in enumerate(towers):
            tw.scale.z = max(.001, out(P.biz(t, k)))
        for k, c in enumerate(cash_):
            c.hide_render = P.cash(t)[0] < .2 + .2 * k
        letters_.scale.z = max(.02, P.customers(t)); letters_.hide_render = P.customers(t) < .02; show(sees, s > .5)
        for k, g in enumerate(cabs):
            on = P.on(t, P.t0("m4") + .4 + k * .3, .5) if k < 4 else P.ins2(t, min(2, k - 4)); show(g, on > .01); g.scale.z = max(.01, out(on))
        show(safe, b > .5); door.rotation_euler.z = math.radians(-100 * out(P.on(t, P.c("m5", 1), 1.2)))
        heap(slots, np.zeros((len(slots), 3)), (np.arange(len(slots)) < int(len(slots) * w_ * (b > .5))).astype(np.float32))
        loc, at, lens = glide(t, clip, shots, 2., .06); shoot(loc, at, lens, 3.2 if lens < 30 else 2.4)
    return pose
