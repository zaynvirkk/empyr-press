"""Berkshire planned on a white studio wall in morning sun. Each move goes up on a coloured sticky note and is written on it as it
is told; the diagram is drawn on the wall round them in black and red marker, under the moving shadows of leaves."""
from board import paper
from plot import Buffett
from stage import *
from wallkit import FC, KEY, MOVES, TEXT, drawn, plan, reveal, ribbon, sheet_on, shots, steps, writing

EXPOSURE, GRADE = -.35, "AgX - Medium High Contrast"
NOTES = ("f4a3bd", "f8a35c", "92c6ef", "a6d99c")          # pink, orange, blue, green


def build(clip):
    P = Buffett(clip); rnd = np.random.default_rng(13); world("dfe6ee", .45)
    L = Vector((1., -.8, .7)).normalized()
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 4.5, math.radians(2.5), rgb("fff1dc")[:3]
    sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()
    leaf, frame = solid("leaf", "202a1c", .8), solid("frame", "202020", .8)
    leaves = []
    for b in range(9):     # a plant by the window, unseen: only its shadow falls on the wall, and it stirs
        root = Vector((rnd.uniform(.3, 3.6), 0, rnd.uniform(1.2, 3.2))); d = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-.4, .6))).normalized()
        for k in range(14):
            p_ = root + d * (k * .07) + Vector((rnd.normal(0, .06), 0, rnd.normal(0, .06))) + L * rnd.uniform(.9, 1.3)
            o = add(ball(.11, (1, .02, .36), 10), leaf, None, p_, (rnd.uniform(-.5, .5), rnd.uniform(0, math.pi), rnd.uniform(-.5, .5))); o.visible_camera = o.visible_glossy = False; leaves.append((o, Vector(p_), b + rnd.uniform(0, .6)))
    for k in range(2):     # the window's bars
        for o in (add(box(.07, .07, 5, 0), frame, None, Vector((-2.2 + k * 2.4, 0, -.5)) + L * 2.6), add(box(5, .07, .07, 0), frame, None, Vector((0, 0, 1.2 + k * 1.6)) + L * 2.6)):
            o.visible_camera = o.visible_glossy = False
    area(70, "ffffff", 3, 2, (0, -3.2, 2.2), (0, 0, 1.8)).visible_glossy = False
    add(box(12, .2, 4.2, 0), solid("paint", "f1efea", .45, bump=(40, .03)), None, (0, .1, 0)); add(box(12, 6, .1, 0), solid("concrete", "bdb8af", .55, bump=(30, .05)), None, (0, -3, -.1))
    add(box(12, .03, .1, .004), solid("skirt", "e8e5df", .4), None, (0, -.015, 0))

    ink, red = (28, 28, 32), (206, 32, 36)
    black, redm = drawn("bmarker", "1d1f22", .4), drawn("rmarker", "d0262b", .4)
    notes, strokes = {}, []
    for k, (key, (x0, ztop)) in enumerate(TEXT.items()):
        lines = MOVES[key]; c = NOTES[k % 4]; nz = ztop + .04 - .29
        n = add(paper(.58, .58, .014, rnd.choice((-1, 1))), solid(f"note{k}", c, .75, bump=(500, .04)), None, (x0 + .31, -.006 - k * .0007, nz), (0, rnd.normal(0, .05), 0)); n["y"] = n.location.y
        f = writing(f"sticky_{key}.png", lines, size=92, ink=ink, key=KEY.get(key), accent=red, row=140, width=760); w_ = .54; h = w_ * 140 * len(lines) / 760
        o = sheet_on(reveal(f"s{key}", f, len(lines), .5), w_, h, (0, 0), -.0035); o.parent = n; o.location = (-.005, -.0035, .25 - h / 2)
        notes[key] = (n, o, len(lines))
    card = add(paper(.74, .5, .006, 1), solid("card", "fbfaf6", .7, bump=(500, .03)), None, (FC[0], -.004, FC[1]), (0, -.03, 0)); card["y"] = card.location.y
    f = writing("sticky_float.png", ("FLOAT",), size=200, ink=red, row=260, width=700); o = sheet_on(reveal("sfloat", f, 1, .5), .6, .22, (0, 0), -.0035); o.parent = card; o.location = (.01, -.003, .02)
    notes["m5"] = (card, o, 1)
    plan(lambda beat, a, d, pts, w=.016, r=False, head=0.: strokes.append((beat, a, d, ribbon(pts, w * .7, -.0012, redm if r else black, head))))
    cam = shots(0., 1.45)

    def pose(t):
        for key, (n, o, k) in notes.items():
            on = 1. if t < clip.t0("m1") else P.on(t, clip.t0(key) + .1, .5); n.hide_render = o.hide_render = on < .01; n.location.y = n["y"] - .2 * (1 - out(on))
            o.color = (steps(t, clip, key, k, .6), 0, 0, 1)
        for beat, a, d, o in strokes:
            o.color = ((1.001 if t < clip.t0("m1") else seg(t, clip.t0(beat) + a, clip.t0(beat) + a + d) * 1.001), 0, 0, 1)
        for o, p_, ph in leaves:
            o.location = p_ + Vector((.012 * math.sin(t * 1.3 + ph), 0, .008 * math.sin(t * 1.7 + ph * 1.3)))
        loc, at, lens = glide(t, clip, cam, 1.8, .07); shoot(loc, at, lens, 2.4 if lens < 28 else 1.8)
    return pose
