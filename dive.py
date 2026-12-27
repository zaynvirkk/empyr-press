"""A plan on a lamp-lit cork board at night, red thread between the papers, written by hand (paper.py), with a photograph pinned up
beside each deal, and every photograph a way in: when the voice reaches a place the camera flies down into its photo and lands, in
one unbroken move, in the real place at full size, then pulls back up out of the photo onto the board. Each photo is a render of its
place from the exact point of entry, shown at the light it was rendered in, so the moment it fills the frame the world behind it takes
over without a seam. The story (clip.story: berkshire, tsmc) gives the papers, the places, what moves across the board and the
camera's way through; this module builds the board, the photographs, the things in flight and the camera."""
import importlib
import sys
from types import SimpleNamespace

from board import BH, BW, corkmat, pinboard
from goods import note
from stage import *
import paper

EXPOSURE, GRADE = -.1, "AgX - Base Contrast"
PW, PH = .1, .1778                          # the photograph's picture, 9:16 like the frame
PZ = .067                                   # its face above the desk
LENS = 30.
FILL = PH * LENS / 36                       # how high above a photo the camera fills the frame with it
CORK, ONCARD = .034, .075                   # the height of a thing lying on the cork, and on a card


def ground(name, c1, c2, scale, rough=.85):
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; nz, rp = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8; l.new(nz.outputs["Fac"], rp.inputs["Fac"])
    rp.color_ramp.elements[0].color = rgb(c1); rp.color_ramp.elements[1].color = rgb(c2); l.new(rp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
    return m


def haze(at, size, density=.0011, color="dfe6ee"):
    m, nd, l = nodes(f"haze{at.x:.0f}"); nd.remove(nd["Principled BSDF"]); v = nd.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = density; v.inputs["Color"].default_value = rgb(color)
    l.new(v.outputs[0], nd["Material Output"].inputs["Volume"]); add(box(size, size, 300, 0), m, None, at + Vector((0, 0, -5)))


def street(W, length, width, along_x=True):
    """A road with pavements either side, centred on W."""
    road, kerb = ground("asphalt", "26282b", "33363a", 3., .7), ground("pave", "8d8a84", "9b978f", 6.)
    if along_x:
        add(box(length, width, .05, 0), road, None, W); [add(box(length, 4, .15, .02), kerb, None, W + Vector((0, s_ * (width / 2 + 2), 0))) for s_ in (-1, 1)]
        for k in range(int(length / 12)):
            add(box(4, .18, .052, 0), solid("lane", "d8d4c8", .6), None, W + Vector((-length / 2 + 6 + k * 12, 0, 0)))
    else:
        add(box(width, length, .05, 0), road, None, W); [add(box(4, length, .15, .02), kerb, None, W + Vector((s_ * (width / 2 + 2), 0, 0))) for s_ in (-1, 1)]


def facade(name, wall, wall2, glass="1c242c", bay=3.4, storey=3.6, gap=.42):
    """A building's skin at full size: a storey-high grid of glass panes set in a wall of its own colour."""
    m, nd, l = nodes(name); p = nd["Principled BSDF"]; bk, tc, sx, cb, ad, nz, mw = (nd.new(k) for k in ("ShaderNodeTexBrick", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeMath", "ShaderNodeTexNoise", "ShaderNodeMix"))
    bk.offset = 0.; bk.inputs["Scale"].default_value = 1.; bk.inputs["Brick Width"].default_value = bay; bk.inputs["Row Height"].default_value = storey; bk.inputs["Mortar Size"].default_value = gap * storey * .5; bk.inputs["Mortar Smooth"].default_value = .05
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs[0], ad.inputs[0]); l.new(sx.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sx.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], bk.inputs["Vector"])
    nz.inputs["Scale"].default_value = .08; mw.data_type = "RGBA"; l.new(nz.outputs["Fac"], mw.inputs["Factor"]); mw.inputs[6].default_value = rgb(wall); mw.inputs[7].default_value = rgb(wall2)
    mc, mr = nd.new("ShaderNodeMix"), nd.new("ShaderNodeMapRange"); mc.data_type = "RGBA"; l.new(bk.outputs["Fac"], mc.inputs["Factor"]); mc.inputs[6].default_value = rgb(glass); l.new(mw.outputs[2], mc.inputs[7]); l.new(mc.outputs[2], p.inputs["Base Color"])
    l.new(bk.outputs["Fac"], mr.inputs["Value"]); mr.inputs["To Min"].default_value = .06; mr.inputs["To Max"].default_value = .85; l.new(mr.outputs[0], p.inputs["Roughness"])
    return m


def blocks(W, rnd, spots, skins, hmin, hmax):
    roof, plant = solid("roof", "55575b", .9, bump=(4, .1)), solid("plant", "8c9096", .5, metal=1.)
    for x, y, w, d in spots:
        h = round(rnd.uniform(hmin, hmax) / 3.6) * 3.6 + 1.2; at = W + Vector((x, y, 0)); add(box(w, d, h, .05), skins[rnd.integers(len(skins))], None, at)
        add(box(w + .5, d + .5, .8, .05), solid("parapet", "8a857c", .8), None, at + Vector((0, 0, h))); add(box(w - .3, d - .3, .05, 0), roof, None, at + Vector((0, 0, h + .2)))
        for _ in range(rnd.integers(1, 4)):   # plant on the roof
            add(box(rnd.uniform(2, 5), rnd.uniform(2, 4), rnd.uniform(1.2, 2.6), .1), plant, None, at + Vector((rnd.uniform(-w / 3, w / 3), rnd.uniform(-d / 3, d / 3), h + .2)))


def cars(W, rnd, lanes, n):
    """Parked and queued cars as a few crowds of one colour each, along lanes [(start, end)]."""
    body = box(4.4, 1.8, 1.0, .25); cab = box(2.3, 1.6, .55, .2); cab.transform(Matrix.Translation((-.2, 0, 1.)))
    for c in ("1c1e22", "d8d8d6", "6b6f74", "7a1c1c", "2c3e50"):
        pts = []
        for _ in range(n // 5):
            a, b = lanes[rnd.integers(len(lanes))]; k = rnd.random(); pts.append((W + Vector(a).lerp(Vector(b), k), math.atan2(b[1] - a[1], b[0] - a[0])))
        put = crowd(f"cars{c}{W.x:.0f}", [(body, solid(f"car{c}", c, .25, coat=.8)), (cab, solid("carglass", "15191d", .08))], len(pts))
        put([tuple(p) for p, _ in pts], [(0, 0, r) for _, r in pts], np.ones(len(pts)))


def flat(w, h):
    return mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])


def kit():
    """What a story sends across the board: a bundle of notes, a loose note, and the heights to lay them at."""
    nm, edge, band = note(), solid("noteedge", "c9d2bd", .7), solid("band", "efe6d2", .6)
    loose = flat(.15, .066)

    def bundle():
        e = empty(); add(box(.15, .066, .011, .0015), edge, e); add(loose, nm, e, (0, 0, .0112)); add(box(.03, .0675, .0114, .001), band, e, (.03, 0, 0))
        return e
    return SimpleNamespace(bundle=bundle, note=lambda: add(loose, nm), CORK=CORK, ONCARD=ONCARD)


def build(clip):
    story = importlib.import_module(clip.story); paper.dress(globals(), story)
    look = sys.modules[__name__]; look.VIEW, look.GRADE, look.EXPOSURE = getattr(story, "VIEW", "AgX"), getattr(story, "GRADE", "AgX - Punchy"), getattr(story, "EXPOSURE", 0.)   # the story's tone map
    P = story.Plot(clip); rnd = np.random.default_rng(41); s = bpy.context.scene; s.camera.data.clip_start = .01; s.camera.data.clip_end = 9000
    w = s.world.node_tree; sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False
    w.links.new(sky.outputs[0], w.nodes["Background"].inputs[0]); w.nodes["Background"].inputs[1].default_value = .45
    L = Vector(story.SUN).normalized(); sky.sun_elevation = math.asin(L.z); sky.sun_rotation = math.atan2(L.y, L.x)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun)
    sun.data.energy, sun.data.angle, sun.data.color = 3.6, math.radians(1.5), rgb("ffecd2")[:3]; sun.rotation_euler = L.to_track_quat("Z", "Y").to_euler()

    # the desk and the board, lying flat; the papers from the shared board, a photograph by each place
    add(box(6, 6, .05, .004), solid("desk", "d9ccb6", .45, bump=(30, .03)), None, (0, 0, -.05))
    add(box(BW, BH, .02, .002), corkmat(), None, (0, 0, .012)); oak = solid("oak", "9a6a3e", .45, coat=.3, bump=(40, .1))
    for x, y, w_, d_ in ((0, BH / 2 + .02, BW + .08, .045), (0, -BH / 2 - .02, BW + .08, .045), (-BW / 2 - .02, 0, .045, BH), (BW / 2 + .02, 0, .045, BH)):
        add(box(w_, d_, .05, .005), oak, None, (x, y, 0))
    C = clip.cue   # the named moments, shared with the sound
    pose_board, cards = pinboard(clip, P, rnd, empty(None, (0, 0, .03), (-math.pi / 2, 0, 0)), False, story.up(clip, C), story)
    white, red = solid("border", "f3f1ea", .6), solid("pinred2", "c8102e", .25, coat=1.)
    pin = join((ball(.011, (1, 1, .8), 16), (0, 0, .012)), (rod(.0035, .012, .001, 12), (0, 0, 0)))
    pics, frames, PINNED = {}, {}, story.pinned(C)
    for name, (x, y, r) in story.PHOTOS.items():
        e = empty(None, (x, y, PZ), (0, 0, r)); bd = .009
        for bx, by, bw, bh in ((0, PH / 2 + bd / 2, PW + 2 * bd, bd), (0, -PH / 2 - 1.6 * bd, PW + 2 * bd, 3.2 * bd), (-PW / 2 - bd / 2, 0, bd, PH), (PW / 2 + bd / 2, 0, bd, PH)):
            add(box(bw, bh, .0015, 0), white, e, (bx, by, -.0015))
        m, nd, l = nodes(f"pic_{name}"); nd.remove(nd["Principled BSDF"]); tex, em = nd.new("ShaderNodeTexImage"), nd.new("ShaderNodeEmission")
        l.new(tex.outputs["Color"], em.inputs["Color"]); l.new(em.outputs[0], nd["Material Output"].inputs["Surface"])
        add(flat(PW, PH), m, e)
        add(pin, red, e, (0, PH / 2 + .004, 0)); pics[name] = tex; frames[name] = e
    fill = {n: (Vector((x, y, PZ + FILL)), Quaternion((0, 0, 1), r)) for n, (x, y, r) in story.PHOTOS.items()}

    money = story.money(clip, C, rnd, kit())   # [(object, [(t, (x, y, z), yaw), ...])]: flown between its keys, hidden before the first and after a None

    def fly(t):
        for o, keys in money:
            live = [k for k in keys if k is not None]
            on = t >= keys[0][0] and not (keys[-1] is None and t >= live[-1][0])
            show(o, on)
            if not on:
                continue
            i = max(j for j, k in enumerate(live) if k[0] <= t); a = live[i]
            if i + 1 < len(live):
                b = live[i + 1]; k = io(seg(t, a[0], b[0])); A, B = Vector(a[1]), Vector(b[1]); d = (B - A).xy.length
                at = A.lerp(B, k) + Vector((0, 0, (.03 + .12 * d) * math.sin(math.pi * k) if d > .05 else 0)); yaw = lerp(a[2], b[2], k)
            else:
                at, yaw = Vector(a[1]), a[2]
            o.location = at; o.rotation_euler = (0, 0, yaw)

    before = set(bpy.data.objects)
    places = story.worlds(clip, P, rnd, C)   # builds every place and returns its state at time t
    if hasattr(story, "WSUN"):   # the places under a sun of their own, the board under its own: each lights only its side
        d, col, power, spread = story.WSUN; ws = bpy.data.objects.new("wsun", bpy.data.lights.new("wsun", "SUN")); s.collection.objects.link(ws); ws.data.cycles.is_caustics_light = True
        ws.data.energy, ws.data.angle, ws.data.color = power, math.radians(spread), rgb(col)[:3]; ws.rotation_euler = Vector(d).normalized().to_track_quat("Z", "Y").to_euler()
        side = {True: bpy.data.collections.new("litworld"), False: bpy.data.collections.new("litboard")}; placed = set(bpy.data.objects) - before
        for o in bpy.data.objects:
            if o.type != "LIGHT":
                side[o in placed].objects.link(o)
        ws.light_linking.receiver_collection = side[True]; sun.light_linking.receiver_collection = side[False]
    elif getattr(story, "OWN_SUNS", False):   # each place lights itself (plan.py): the board's sun lights the board alone
        board_ = bpy.data.collections.new("litboard"); placed = set(bpy.data.objects) - before
        for o in bpy.data.objects:
            if o.type != "LIGHT" and o not in placed:
                board_.objects.link(o)
        sun.light_linking.receiver_collection = board_
    finish = ()
    if hasattr(story, "FINISH"):   # the places' own finish, baked into their photographs too: a glow round the brightest light, then a grade
        f = story.FINISH; s.use_nodes = True; tr = s.node_tree; tr.nodes.clear()
        rl, gl, cb, co = (tr.nodes.new(k) for k in ("CompositorNodeRLayers", "CompositorNodeGlare", "CompositorNodeColorBalance", "CompositorNodeComposite"))
        gl.glare_type, gl.quality, gl.threshold, gl.size = "FOG_GLOW", "HIGH", f["glow"], f["size"]
        cb.correction_method = "LIFT_GAMMA_GAIN"; cb.lift, cb.gamma, cb.gain = f["lift"], f["gamma"], f["gain"]
        tr.links.new(rl.outputs["Image"], gl.inputs["Image"]); tr.links.new(gl.outputs["Image"], cb.inputs["Image"]); tr.links.new(cb.outputs["Image"], co.inputs["Image"]); finish = (gl, cb)
    FOCUS = getattr(story, "FOCUS", {})

    def lens(c, name, loc, q):   # depth of field in a place: focused on its own point, at its own aperture
        c.data.dof.use_dof = name in FOCUS
        if name in FOCUS:
            at, f = FOCUS[name]; c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = max(.1, (story.WORLD[name] + Vector(at) - loc).dot(q @ Vector((0, 0, -1))))
        for n in finish:
            n.mute = name == "b"

    # the camera: board poses and world poses, cutting only where a photo fills the frame
    look = lambda loc, at: (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y")
    def b(t, loc, at, lens=32., e="io"):
        return (t, "b", Vector(loc), look(loc, at), lens, e, Vector(at))
    def wd(t, name, loc, at, lens=LENS, e="io"):
        W = story.WORLD[name]
        return (t, name, W + Vector(loc), look(W + Vector(loc), W + Vector(at)), lens, e, None)
    def v(t, cx, cy, w, e="io", tilt=22):   # a board shot from above: its centre and the width it shows
        d = w / .67; k = math.radians(tilt)
        return b(t, (cx, cy - d * math.sin(k), .03 + d * math.cos(k)), (cx, cy, .03), 30., e)
    def into(t, name):   # the board pose that fills the frame with this photo
        return (t, "b", fill[name][0], fill[name][1], LENS, "in", Vector(story.PHOTOS[name][:2] + (PZ,)))
    entry = lambda t, n, e: wd(t, n, *story.ENTRY[n], LENS, e)
    K = story.keys(clip, C, SimpleNamespace(v=v, wd=wd, into=into, entry=entry))
    ease = {"io": io, "in": lambda k: k ** 2.2, "out": lambda k: 1 - (1 - k) ** 2.2}

    def camera(t):
        i = max(j for j, k in enumerate(K) if k[0] <= t) if t >= K[0][0] else 0; a = K[i]; c = s.camera
        if i + 1 < len(K) and K[i + 1][1] == a[1]:
            z = K[i + 1]; k = ease[z[5]](seg(t, a[0], z[0])); loc, q, mm = a[2].lerp(z[2], k), a[3].slerp(z[3], k), lerp(a[4], z[4], k)
            at = a[6].lerp(z[6], k) if a[6] is not None and z[6] is not None else None
        else:
            loc, q, mm, at = a[2], a[3], a[4], a[6]
        c.location = loc; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = q; c.data.lens = mm
        if a[1] == "b":
            c.data.dof.use_dof = True
            for n in finish:
                n.mute = True
        else:
            lens(c, a[1], loc, q)
        if at is not None:
            c.data.dof.aperture_fstop = 4.; c.data.dof.focus_distance = max(.02, (at - loc).dot(q @ Vector((0, 0, -1))))

    # the photographs: each place rendered from its point of entry, at the moment the camera passes through it
    SNAPS = story.snaps(clip, C)
    shots = {}

    def snaps():
        r = s.render; fmt = r.image_settings.file_format; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"
        for name, use in SNAPS.items():
            for j, (_, at) in enumerate(use):
                f = ROOT / f"dive_{name}{j}.exr"  # the press renders them once and hands them to every share
                if not f.exists():
                    places(at); e = entry(at, name, "io"); c = s.camera; c.location = e[2]; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = e[3]; c.data.lens = LENS; lens(c, name, e[2], e[3])
                    r.filepath = str(f); bpy.ops.render.render(write_still=True)
                shots[name, j] = bpy.data.images.load(str(f))
        r.image_settings.file_format = fmt

    def pose(t):
        if not shots:
            snaps()
        pose_board(t); places(t); fly(t)
        for name, e in frames.items():   # a photo goes up like the papers: dropped onto the cork as it is pinned
            on = seg(t, PINNED[name], PINNED[name] + .8)
            for o in e.children:
                o.hide_render = on < .01
            e.location.z = PZ + .25 * (1 - out(on))
        for name, use in SNAPS.items():
            pics[name].image = shots[name, max(j for j, (since, _) in enumerate(use) if t >= since)]
        camera(t)
    return pose
