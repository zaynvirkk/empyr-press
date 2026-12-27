"""The stage every modelled look stands on: shapes, materials, light, camera and the render loop (Blender's own Python).

Run by press/work.py on a GitHub Actions machine:  python stage.py DIR <look> '[[first, last], ...]' SCALE SAMPLES   # DIR/pic/00000.png
A look is a module with build(clip) returning pose(t), and optionally HOLD (frames a picture is held, for stop motion), EXPOSURE, VIEW and GRADE."""
import importlib
import importlib.util
import json
import math
import os
import random
import shutil
import sys
from pathlib import Path

ACES = """  - !<ColorSpace>
    name: ACES sRGB
    family: ACES
    equalitygroup:
    bitdepth: 32f
    description: |
      ACES 1.0 SDR video output for an sRGB display
    isdata: false
    from_scene_reference: !<GroupTransform>
      children:
        - !<ColorSpaceTransform> {src: Linear CIE-XYZ E, dst: ACES2065-1}
        - !<BuiltinTransform> {style: "ACES-OUTPUT - ACES2065-1_to_CIE-XYZ-D65 - SDR-VIDEO_1.0"}
        - !<BuiltinTransform> {style: "DISPLAY - CIE-XYZ-D65_to_sRGB"}

"""


def colour():
    """Blender 4.2 ships no ACES view: a copy of its colour config beside the original, with ACES added to the sRGB display, read
    through OCIO before Blender starts. Every view Blender has stays as it is."""
    src = next(Path(importlib.util.find_spec("bpy").submodule_search_locations[0]).glob("*/datafiles/colormanagement/config.ocio"))
    t = src.read_text()
    for a, b in (("    - !<View> {name: AgX, colorspace: AgX Base sRGB}\n", "    - !<View> {name: AgX, colorspace: AgX Base sRGB}\n    - !<View> {name: ACES, colorspace: ACES sRGB}\n"),
                 ("active_views: [Standard, Khronos PBR Neutral, AgX,", "active_views: [Standard, Khronos PBR Neutral, AgX, ACES,"), ("\ncolorspaces:\n", "\ncolorspaces:\n" + ACES)):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    dst = src.with_name("config_aces.ocio"); dst.write_text(t); os.environ["OCIO"] = str(dst)


if __name__ == "__main__":
    colour()

import bpy  # first: it makes bmesh and mathutils importable
import numpy as np
import bmesh
from mathutils import Matrix, Quaternion, Vector, noise

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
TAU = 2 * math.pi
cl = lambda x, a=0., b=1.: min(b, max(a, x))
seg = lambda t, a, b: cl((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
io = lambda k: k * k * k * (k * (k * 6 - 15) + 10)
out = lambda k: 1 - (1 - k) ** 3
mix = lambda a, b, k: tuple(lerp(x, y, k) for x, y in zip(a, b))
bounce = lambda t, f=3., d=6.: 0. if t <= 0 else 1 - math.exp(-d * t) * math.cos(TAU * f * t)


class Clip:
    """When each line starts and ends, when its words are said, and how loud everybody is."""
    def __init__(self):
        r = json.loads((ROOT / "clip.json").read_text()); b = {x["id"]: x for x in r["beats"]}
        self.card, self.fps, self._a, self.cue = r["card"], r["fps"], r["amp"], r["cues"]
        self.story = r.get("story")   # the story a look shared by several tells (dive.py)
        self.t0, self.t1, self.wd = (lambda i: b[i]["t0"]), (lambda i: b[i]["t1"]), (lambda i, n: b[i]["said"][n])

    def amp(self, who, t):
        a = self._a[who]
        return a[int(cl(t * self.fps, 0, len(a) - 1))]


def rgb(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v] + [1]


# ---- materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def solid(name, color=None, rough=.4, metal=0., coat=0., glow=0., bump=None, spec=.5, soft=0.):
    """color None: each object brings its own (paint()). bump: (scale, strength). soft: light scatters under the skin."""
    m, n, l = nodes(name); p = n["Principled BSDF"]; s = p.inputs
    s["Roughness"].default_value = rough; s["Metallic"].default_value = metal; s["Coat Weight"].default_value = coat; s["Specular IOR Level"].default_value = spec
    if color:
        s["Base Color"].default_value = rgb(color)
    else:
        l.new(n.new("ShaderNodeObjectInfo").outputs["Color"], s["Base Color"])
    if soft:
        s["Subsurface Weight"].default_value = soft; s["Subsurface Scale"].default_value = .2
    if glow:
        s["Emission Color"].default_value = rgb(color); s["Emission Strength"].default_value = glow
    if bump:
        tc, tx, bp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        tx.inputs["Scale"].default_value = bump[0]; tx.inputs["Detail"].default_value = 5; bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = .05
        l.new(tc.outputs["Object"], tx.inputs["Vector"]); l.new(tx.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], s["Normal"])
    return m


def printed(file, rough=.4, glow=0.):
    if not (ROOT / file).exists():
        import prints
        prints.draw(file, ROOT)
    m, n, l = nodes(file); p = n["Principled BSDF"]; im = n.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(ROOT / file)); im.extension = "EXTEND"
    p.inputs["Roughness"].default_value = rough; l.new(im.outputs[0], p.inputs["Base Color"]); l.new(im.outputs[1], p.inputs["Alpha"])
    if glow:
        l.new(im.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    return m


# ---- shapes
def add(me, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), color=None, smooth=False, sharp=35, name="o"):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m and not me.materials:
        me.materials.append(m)
    if smooth and hasattr(me, "polygons"):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
    if color:
        o.color = rgb(color)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return o


def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    return add(None, None, parent, loc, rot, name="e")


def mesh(v, f, uv=None):
    me = bpy.data.meshes.new("m"); me.from_pydata([tuple(p) for p in v], [], f); me.update()
    if uv:
        lay = me.uv_layers.new()
        for lp in me.loops:
            lay.data[lp.index].uv = uv[lp.vertex_index]
    return me


def made(fn):
    bm = bmesh.new(); fn(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free()
    return me


def join(*parts):
    """Several meshes as one: (mesh, (x, y, z)) or (mesh, matrix)."""
    def f(bm):
        for me, at in parts:
            n = len(bm.verts); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.transform(bm, matrix=at if isinstance(at, Matrix) else Matrix.Translation(at), verts=bm.verts[n:])
    return made(f)


def box(w, d, h, edge=.04, corner=None, segs=3, top=None):
    """A block standing on z = 0, its edges softened. corner: a bigger radius for the upright edges. top: (w, d) when it tapers."""
    def f(bm):
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
        if top:
            for v in bm.verts:
                if v.co.z > h / 2:
                    v.co.x *= top[0] / w; v.co.y *= top[1] / d
        if corner:
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > h * .5], offset=corner, segments=10, profile=.5, affect="EDGES")
            rim = [e for e in bm.edges if len(e.link_faces) == 2 and any(abs(x.normal.z) > .9 for x in e.link_faces) and not all(abs(x.normal.z) > .9 for x in e.link_faces)]
            bmesh.ops.bevel(bm, geom=rim, offset=edge, segments=max(segs, 4), profile=.5, affect="EDGES")
        elif edge:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=edge, segments=segs, profile=.5, affect="EDGES")
    return made(f)


def lathe(prof, n=48):
    """Turned: (radius, height) pairs from the bottom up."""
    k = len(prof); v = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n) for r, z in prof]
    me = mesh(v, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)])
    return made(lambda bm: (bm.from_mesh(me), bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)))


def rod(r, h, edge=.03, n=32):
    return lathe([(0, 0), (r - edge, 0), (r - edge * .3, edge * .3), (r, edge), (r, h - edge), (r - edge * .3, h - edge * .3), (r - edge, h), (0, h)], n)


def ball(r=1., s=(1, 1, 1), u=40):
    return made(lambda bm: (bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=u // 2, radius=r), bmesh.ops.scale(bm, vec=s, verts=bm.verts)))


def tube(pts, r, n=16, taper=None):
    """A round limb along the points, closed at both ends."""
    P = [Vector(p) for p in pts]; fine = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        fine += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [k / 8 for k in range(8)]]
    fine.append(P[-1]); v, f, side = [], [], None
    for i, p in enumerate(fine):
        z = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized(); side = (side - z * side.dot(z)).normalized() if side else z.orthogonal().normalized(); up = z.cross(side); q = i / (len(fine) - 1); w = r * (lerp(1, taper, q) if taper else 1)
        v += [p + (side * math.cos(TAU * k / n) + up * math.sin(TAU * k / n)) * w for k in range(n)]
    for i in range(len(fine) - 1):
        f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    for e, p, s in ((0, fine[0], r), (len(fine) - 1, fine[-1], r * (taper or 1))):  # rounded ends
        z = (fine[1] - fine[0]).normalized() * -1 if e == 0 else (fine[-1] - fine[-2]).normalized(); last = e * n
        for j in (1, 2, 3):
            a = math.pi / 2 * j / 4; base = len(v); v += [p + (v[e * n + k] - p) * math.cos(a) + z * s * math.sin(a) for k in range(n)]
            f += [(last + k, last + (k + 1) % n, base + (k + 1) % n, base + k) for k in range(n)]; last = base
        v.append(p + z * s); f += [(last + k, last + (k + 1) % n, len(v) - 1) for k in range(n)]
    return made(lambda bm: bm.from_mesh(mesh(v, f)))


def sheet(w, h, up=True):
    """A flat print. up: standing, facing the camera; else lying on its back."""
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return mesh([(x, 0, y) if up else (x, y, 0) for x, y in c], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])


def letters(s, size=1., deep=.1, edge=.015):
    """Standing type, centred, its foot on z = 0."""
    c = bpy.data.curves.new("t", "FONT"); c.body, c.size, c.extrude, c.bevel_depth, c.bevel_resolution, c.align_x = s, size, deep, edge, 3, "CENTER"; c.font = bpy.data.fonts.load(str(ROOT / "black.ttf"), check_existing=True)
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return me


def fuzz(o, n, length, curl=.02, thick=.006):
    """Short wool over an object."""
    o.modifiers.new("wool", "PARTICLE_SYSTEM"); p = o.particle_systems[-1].settings; p.type, p.count, p.hair_length, p.hair_step, p.display_step, p.render_step = "HAIR", n, length, 3, 3, 3
    p.child_type, p.rendered_child_count, p.child_length, p.roughness_1, p.roughness_endpoint, p.roughness_2 = "INTERPOLATED", 14, 1., length * .5, length * .4, length * .3; p.kink, p.kink_amplitude, p.kink_frequency = "CURL", curl, 2.; p.root_radius, p.tip_radius, p.radius_scale = 1., .35, thick
    return o


def crowd(name, parts, n):
    """One shape drawn n times, each copy with its own place, turn and size: returns put(xyz, turn, size)."""
    col = bpy.data.collections.new(name)
    for me, m in parts:
        me = me.copy(); me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o)  # its own copy, so one shape can wear several materials
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go, put, ci, rot, size = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeInstanceOnPoints"), N.new("GeometryNodeCollectionInfo"), N.new("GeometryNodeInputNamedAttribute"), N.new("GeometryNodeInputNamedAttribute")
    ci.inputs["Collection"].default_value = col; ci.inputs["Reset Children"].default_value = True; rot.data_type, size.data_type = "FLOAT_VECTOR", "FLOAT"; rot.inputs["Name"].default_value, size.inputs["Name"].default_value = "rot", "size"
    L.new(gi.outputs[0], put.inputs["Points"]); L.new(ci.outputs[0], put.inputs["Instance"]); L.new(rot.outputs["Attribute"], put.inputs["Rotation"]); L.new(size.outputs["Attribute"], put.inputs["Scale"]); L.new(put.outputs[0], go.inputs[0])
    pm = bpy.data.meshes.new(name); pm.vertices.add(n); pm.attributes.new("rot", "FLOAT_VECTOR", "POINT"); pm.attributes.new("size", "FLOAT", "POINT"); o = bpy.data.objects.new(name, pm); bpy.context.scene.collection.objects.link(o); o.modifiers.new("crowd", "NODES").node_group = ng

    def put_(xyz, turn, size_):
        pm.vertices.foreach_set("co", np.asarray(xyz, np.float32).ravel()); pm.attributes["rot"].data.foreach_set("vector", np.asarray(turn, np.float32).ravel()); pm.attributes["size"].data.foreach_set("value", np.asarray(size_, np.float32)); pm.update()
    put_.obj = o
    return put_


# ---- light and camera
def area(power, color, w, h, loc, at):
    l = bpy.data.lights.new("a", "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", w, h, power, rgb(color)[:3]
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; aim(o, loc, at)
    return o


def lamp(power, color, r, loc, parent=None):
    l = bpy.data.lights.new("p", "POINT"); l.energy, l.color, l.shadow_soft_size = power, rgb(color)[:3], r
    o = bpy.data.objects.new("p", l); bpy.context.scene.collection.objects.link(o); o.parent, o.location = parent, loc
    return o


def spot(power, color, deg, r, loc, at):
    l = bpy.data.lights.new("s", "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = power, rgb(color)[:3], r, math.radians(deg), .35
    o = bpy.data.objects.new("s", l); bpy.context.scene.collection.objects.link(o); aim(o, loc, at)
    return o


def aim(o, loc, at):
    o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def shoot(loc, at, lens=60, f=2., focus=None, roll=0.):
    c = bpy.context.scene.camera; c.location = loc; q = ((Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_quaternion(); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = q
    c.data.lens = lens; c.data.dof.aperture_fstop = f; c.data.dof.focus_distance = max(.1, (Vector(focus or at) - Vector(loc)).dot(q @ Vector((0, 0, -1))))


def glide(t, clip, shots, ease=1.8, drift=.06):
    """The camera through shots [(beat id, loc, at, lens)]: each eases in from the last over ease seconds, then creeps closer."""
    T = [0. if b == "h" else clip.t0(b) for b, *_ in shots]; i = max(k for k, x in enumerate(T) if t >= x); pr = shots[max(i - 1, 0)]; a = shots[i]
    k = io(seg(t, T[i], T[i] + ease)) if i else 1.; end = T[i + 1] if i + 1 < len(T) else clip.card
    loc, at = Vector(mix(pr[1], a[1], k)), Vector(mix(pr[2], a[2], k)); loc = at + (loc - at) * (1 - drift * seg(t, T[i], end))
    return loc, at, lerp(pr[3], a[3], k)


def world(color, strength=1.):
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = rgb(color); b.inputs[1].default_value = strength


def glare(threshold=1.2, size=8):
    """A soft glow around whatever is brighter than threshold."""
    sc = bpy.context.scene; sc.use_nodes = True; tr = sc.node_tree; tr.nodes.clear(); rl, g, co = tr.nodes.new("CompositorNodeRLayers"), tr.nodes.new("CompositorNodeGlare"), tr.nodes.new("CompositorNodeComposite")
    g.glare_type, g.quality, g.threshold, g.size = "FOG_GLOW", "HIGH", threshold, size; tr.links.new(rl.outputs["Image"], g.inputs["Image"]); tr.links.new(g.outputs["Image"], co.inputs["Image"])


def show(root, on):
    root.hide_render = not on
    for c in root.children_recursive:
        c.hide_render = not on


def main():
    look, spans, scale, samples = sys.argv[2], json.loads(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module="cycles")
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; s.render.threads_mode = "AUTO"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 8, 4, 4, 8, 12; c.sample_clamp_indirect = 5; s.render.use_persistent_data = True; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, scale; s.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.dof.use_dof = True; cam.data.clip_start = .05; cam.data.clip_end = 2000
    s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
    sys.path.insert(0, str(Path(__file__).parent)); sys.modules["stage"] = sys.modules["__main__"]
    cast = importlib.import_module(look); clip = Clip(); pose = cast.build(clip)
    s.view_settings.view_transform = getattr(cast, "VIEW", "AgX"); s.view_settings.look = getattr(cast, "GRADE", "AgX - Punchy"); s.view_settings.exposure = getattr(cast, "EXPOSURE", 0.)
    hold, dst = getattr(cast, "HOLD", 1), ROOT / "pic"; dst.mkdir(exist_ok=True)
    if not spans:  # no frames: one pose makes the look's own pictures (dive's photographs) as EXR files in ROOT
        pose(0.)
    for k in [k for a, b in spans for k in range(a, b)]:
        f, first = dst / f"{k:05d}.png", dst / f"{k - k % hold:05d}.png"
        if k % hold and first.exists():
            shutil.copy(first, f); continue
        pose((k - k % hold) / clip.fps); s.render.filepath = str(f); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
