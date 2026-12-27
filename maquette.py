"""Berkshire as an architect's white model of a town on a dark table: everything is the same plain white, so what he owns shows
by lighting up warm from inside. The money runs between buildings as thin gold threads; the float is a glass tank at the
insurer's door filling with gold. At the end most of the town is lit."""
from stage import *

EXPOSURE, GRADE = 0., "AgX - Punchy"
rng = np.random.default_rng(11)
C = .1  # one town block
MILL, INS, TANK, SEES = (.42, .12), (0., .06), (.0, -.12), (-.42, -.12)
BIZ = [(-.2, .3), (.2, .4), (.32, -.22), (-.1, -.33), (-.32, .12), (.1, .25), (-.42, .38), (.42, -.42)]
INS2 = [(.26, .2), (-.24, -.24), (.12, -.4)]
SPECIAL = [MILL, INS, TANK, SEES] + BIZ + INS2


def build(clip):
    t0, t1, c = clip.t0, clip.t1, clip.wd
    glare(1.4, 6); world("050506", .25)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.scene.collection.objects.link(sun); sun.data.angle, sun.data.energy, sun.data.color = .02, 1.9, rgb("ffe2c2")[:3]; sun.rotation_euler = Vector((-.9, .45, -.22)).to_track_quat("-Z", "Y").to_euler()
    area(3, "dfe8ff", 2.5, 2.5, (.2, -.4, 1.6), (0, 0, 0))
    add(mesh([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)]), solid("table", "1b1512", .38, bump=(60, .08)))
    m, n, l = nodes("model"); p = n["Principled BSDF"]; p.inputs["Base Color"].default_value = rgb("ddd6ca"); p.inputs["Roughness"].default_value = .62; p.inputs["Subsurface Weight"].default_value = .15; p.inputs["Subsurface Scale"].default_value = .01
    l.new(n.new("ShaderNodeObjectInfo").outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 2.2; model = m
    gold, glass, liquid, red = solid("gold", "e0a83c", .2, 1., glow=1.5), solid("glass", "ffffff", .02), solid("liquid", "ff9a1a", .15, .6, glow=2.5), solid("awning", "c8281a", .55)
    gp = glass.node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.; gp.inputs["IOR"].default_value = 1.45
    for k in (gold, liquid):
        k.cycles.emission_sampling = "NONE"
    add(box(1.24, 1.24, .012, .002), model, None, (0, 0, 0)).color = (0, 0, 0, 1)  # the board
    Z0 = .012
    lit = {}  # name -> object whose colour says how lit it is

    # ---- the plain town: a few blocks in each square, taller toward the middle
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, y = i * C + .0, j * C + .0
            if any(abs(x - a) < .06 and abs(y - b) < .06 for a, b in SPECIAL):
                continue
            mid = math.exp(-(x * x + y * y) / .18)
            for _ in range(int(rng.integers(1, 4))):
                w, d = rng.uniform(.025, .045), rng.uniform(.025, .045); h = rng.uniform(.012, .03) + rng.uniform(0, .09) * mid ** 1.5
                o = add(box(w, d, h, .0015), model, None, (x + rng.uniform(-.022, .022), y + rng.uniform(-.022, .022), Z0)); o.color = (0, 0, 0, 1)
                lit.setdefault("town", []).append((o, math.hypot(x, y) + rng.uniform(0, .25)))

    def obj(me, at, z=0., name=None, mat=None):
        o = add(me, mat or model, None, (at[0], at[1], Z0 + z)); o.color = (0, 0, 0, 1)
        if name:
            lit.setdefault(name, []).append((o, 0))
        return o

    # ---- the mill: long, saw-tooth roof, a chimney
    obj(box(.08, .035, .022, .0015), MILL, name="mill")
    for k in range(4):
        obj(join((lathe([(.012, 0), (0, .012)], 4), Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Scale(1, 4))), (MILL[0] - .03 + k * .02, MILL[1]), .022, "mill")
    obj(rod(.004, .055, .001), (MILL[0] + .03, MILL[1] + .01), 0, "mill")

    # ---- the insurer: a temple
    def temple(at, s, name):
        obj(box(.07 * s, .05 * s, .006 * s, .001), at, 0, name); obj(box(.06 * s, .042 * s, .004 * s, .001), at, .03 * s, name)
        for k in range(6):
            obj(rod(.0035 * s, .024 * s, .0008), (at[0] - .025 * s + k * .01 * s, at[1] - .016 * s), .006 * s, name)
        obj(box(.058 * s, .03 * s, .024 * s, .001), (at[0], at[1] + .004 * s), .006 * s, name)
        obj(box(.062 * s, .046 * s, .012 * s, .001, top=(.062 * s, .002)), at, .034 * s, name)
    temple(INS, 1.25, "ins")
    for j, at in enumerate(INS2):
        temple(at, .8, f"ins{j}")

    # ---- the float: a glass tank at the insurer's door
    tank = obj(rod(.034, .075, .002, 64), TANK, 0, None, glass); fill = add(rod(.031, .072, .002, 64), liquid, None, (TANK[0], TANK[1], Z0 + .002))
    obj(rod(.037, .004, .001, 64), TANK, .075, "tank")

    # ---- See's: a little shop with a striped awning
    obj(box(.05, .035, .028, .0015), SEES, 0, "sees")
    for k in range(7):
        add(box(.0071, .016, .002, 0), red if k % 2 == 0 else model, None, (SEES[0] - .0213 + k * .0071, SEES[1] - .024, Z0 + .022), (-.45, 0, 0)).color = (0, 0, 0, 1)

    # ---- the businesses he buys: towers that rise out of the board
    biz = [obj(box(.04, .04, rng.uniform(.08, .16), .0015), at, 0, f"biz{k}") for k, at in enumerate(BIZ)]

    # ---- the money: thin gold threads between buildings, drawn as they are said
    def thread(a, b, lift, za=.03, zb=.03):
        cu = bpy.data.curves.new("thread", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .0012, 4; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        pa, pb = Vector((a[0], a[1], Z0 + za)), Vector((b[0], b[1], Z0 + zb)); mid = (pa + pb) / 2 + Vector((0, 0, lift))
        for q, v in zip(sp.bezier_points, (pa, mid, pb)):
            q.co = v; q.handle_left_type = q.handle_right_type = "AUTO"
        o = bpy.data.objects.new("thread", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(gold); cu.bevel_factor_end = 0
        return cu
    TH = {"mill": thread(MILL, INS, .12, .03, .05), "tank": thread(INS, TANK, .04, .05, .08), "sees": thread(TANK, SEES, .14, .08, .03), "back": thread(SEES, INS, .2, .03, .06)}
    TH |= {f"biz{k}": thread(TANK, at, .08 + .05 * rng.uniform(), .08, .1) for k, at in enumerate(BIZ)}
    TH |= {f"ins{j}": thread(at, TANK, .07, .03, .08) for j, at in enumerate(INS2)}

    W = rgb("ff8424")

    def glow(name, k):
        for o, _ in lit[name]:
            o.color = (W[0] * k, W[1] * k, W[2] * k, 1)

    def pose(t):
        flash = t < t0("m1")
        on = lambda a, d=.8: 1. if flash else seg(t, a, a + d)
        glow("mill", (1 - seg(t, c("m1", 6), c("m1", 9)) * .85) * on(c("m1", 2)) if not flash else 1)
        glow("ins", on(c("m3", 4))); glow("sees", on(c("m6", 1))); glow("tank", on(c("m5", 2)))
        for k in range(len(BIZ)):
            g = on(c("m7", 2) + k * .35); glow(f"biz{k}", g); biz[k].scale.z = max(.001, out(g))
        for j in range(len(INS2)):
            glow(f"ins{j}", on(c("m8", j * 2)))
        town = 1. if flash else seg(t, t0("m10"), t0("m10") + 3.)
        for o, r in lit["town"]:
            k = seg(town * 1.5, r, r + .25) * (.55 if not flash else .7); o.color = (W[0] * k, W[1] * k, W[2] * k, 1)
        draw = {"mill": on(c("m2", 5), 1.6), "tank": on(c("m5", 3), 1.), "sees": on(c("m6", 2), 1.4), "back": on(c("m6", 12), 1.4)}
        draw |= {f"biz{k}": on(c("m7", 2) + k * .35 + .3, 1.) for k in range(len(BIZ))} | {f"ins{j}": on(c("m8", j * 2) + .3, 1.) for j in range(len(INS2))}
        for k, cu in TH.items():
            cu.bevel_factor_end = draw[k]
        lvl = 1. if flash else .15 * seg(t, c("m4", 3), t1("m4")) + .35 * seg(t, c("m5", 2), t1("m5")) + .5 * seg(t, t0("m8"), c("m9", 10))
        fill.scale.z = max(.002, lvl)

        # the camera: low over the board, near the move being told
        shots = [(0., (.62, -.78, .2), (.0, .05, .03), 38), (t0("m1"), (.6, -.06, .1), MILL + (.025,), 60), (t0("m2"), (.44, -.38, .14), ((MILL[0] + INS[0]) / 2, .1, .04), 45),
                 (t0("m3"), (.08, -.2, .13), INS + (.03,), 60), (t0("m4"), (-.16, -.3, .11), INS + (.03,), 50), (t0("m5"), (.12, -.3, .07), TANK + (.04,), 60),
                 (t0("m6"), (-.36, -.34, .07), SEES + (.02,), 60), (t0("m7"), (.0, -.75, .3), (0, .05, .03), 40), (t0("m8"), (.55, -.6, .28), (0, 0, .03), 40),
                 (t0("m9"), (.1, -.26, .1), TANK + (.05,), 55), (t0("m10"), (-.7, -.8, .4), (0, .05, .02), 35), (t0("z"), (-.9, -.5, .55), (0, 0, .0), 35)]
        i = max(k for k, s in enumerate(shots) if t >= s[0]); a = shots[i]; b = shots[min(i + 1, len(shots) - 1)]
        k = io(seg(t, a[0], a[0] + 1.8)) if i else 1.; p = shots[max(i - 1, 0)]
        loc, at, lens = mix(p[1], a[1], k), mix(p[2], a[2], k), lerp(p[3], a[3], k)
        drift = seg(t, a[0], b[0] if b[0] > a[0] else clip.card) * .06; loc = (loc[0] * (1 + drift * .3), loc[1] * (1 + drift), loc[2])
        shoot(loc, at, lens, 11.)
    return pose
