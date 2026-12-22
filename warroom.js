/* The war room: the whole town is a model on a big table in a dark room, and he stands over it like a player over a board, placing
each business. The camera starts over his shoulder, dives into the model where the story plays at street level, and climbs back
out at the end to show him standing over the empire he built. */
import { THREE } from "./glk.js";
import { world } from "./world.js";
const SC = 1 / 60, TOP = .92;
let giant, acts = [];
world({ bg: 0x050506, fog: 0, scale: SC, at: [-10 * SC, TOP, 10 * SC], ground: [212, 112, 10, -10], near: .004, exposure: 1.1, bloom: [.6, .5, .55], dof: [.012, .014], wideBlur: .35, ao: .9, warm: .35, vig: .7, env: .12, rough: .8, flat: false, trees: false, night: 1, goldGlow: .45,
  sun: [0x8ea8ff, .35], sunDir: [-.5, .9, .6], sky: [0x2a3040, 0x070708, .35], people: "figure", smokeA: .35,
  dress: (m, hero) => new THREE.MeshPhysicalMaterial({ color: hero ? 0xc8321e : 0xaab6c4, roughness: .32, clearcoat: .7, clearcoatRoughness: .25 }),
  pal: { ground: 0x1f2a22, road: 0x2b2e35, lamp: 0xffc37a, metal: 0x2c2f36, leaf: 0x1f2a22, wood: 0x4b2f1f, brick: 0x6a3a2a, roof: 0x23262c, window: 0xffa850, warm: 0xffb070,
    signFg: "#f6ead6", signBg: 0x15171b, boardBg: "#14161a", boardInk: "#e9e2d4", stone: 0x9a958b, shop: 0xd9d0c0, trim: 0x2a2320, awningA: 0xc8321e, awningB: 0xe9e2d4,
    candy: ["#7a3b2a", "#e9e2d4", "#c8321e", "#e7b8a8", "#3a2a22"], loco: 0x1e2a33, store: 0x3e4b5a, dark: 0x17181b, gold: 0xffb547, goldCss: "#ffc46a", goldHex: 0xffb547, glassy: 0x324458, glass: 0x9fb8d6 },
  setup: ({ THREE, sc, box }) => { // the room: a dark floor and wall, a long wooden table, one lamp hanging over it
    const mat = (c, r = .8, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
    const add = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; o.userData.noEdge = true; sc.add(o); return o; };
    add(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), mat(0x15110e, .7), 0, 0, 0);
    add(new THREE.PlaneGeometry(30, 8), mat(0x0d0d0f, .9), 0, 4, -3.5);
    const wood = mat(0x3a2416, .55); add(new THREE.BoxGeometry(3.9, .07, 2.2), wood, 0, TOP - .036, 0);
    for (const [x, z] of [[-1.85, -1], [1.85, -1], [-1.85, 1], [1.85, 1]]) add(new THREE.BoxGeometry(.09, TOP - .07, .09), wood, x, (TOP - .07) / 2, z);
    for (const [w, d, x, z] of [[3.9, .05, 0, -1.08], [3.9, .05, 0, 1.08], [.05, 2.2, -1.93, 0], [.05, 2.2, 1.93, 0]]) add(new THREE.BoxGeometry(w, .05, d), wood, x, TOP + .01, z);
    add(new THREE.ConeGeometry(.32, .26, 32, 1, true), mat(0x1a1a1c, .4, .6), 0, 2.75, 0).material.side = THREE.DoubleSide;
    add(new THREE.CylinderGeometry(.006, .006, 2, 6), mat(0x111111), 0, 3.9, 0);
    const bulb = add(new THREE.SphereGeometry(.07, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffe2b8).multiplyScalar(3) }), 0, 2.66, 0); bulb.castShadow = false;
    const spot = new THREE.SpotLight(0xffd8a8, 26, 0, .78, .55, 2); spot.position.set(0, 2.64, 0); spot.target.position.set(0, TOP, 0); spot.castShadow = true; spot.shadow.mapSize.set(2048, 2048); spot.shadow.bias = -.0002; spot.shadow.camera.near = .5; spot.shadow.camera.far = 4; sc.add(spot, spot.target);
  },
  cast: ({ person, hero, sc }) => { giant = person(hero, true, sc); },
  tick: (t, { b0, w }) => { if (!acts.length) acts = [w("m3", 4), b0("m6"), w("m7", 2), w("m7", 6), w("m8", 0)]; const a = [1.1, ...acts].findLast((x) => t >= x && t < x + giant.len("act")); if (a !== undefined) giant.pose("act", t - a, .12, 1.42, Math.PI, true); else giant.pose(t > b0("m10") ? "talk" : "idle", t, .12, 1.42, Math.PI); },
  keys: (k, { K, V, w, b0 }) => { const room = (t, p, q, d) => K(t, V(...p), V(...q), d, true); const ks = k.slice();
    ks[0] = room(0, [-1.45, 1.75, 2.2], [-.35, .97, .05], 1); ks[1] = room(w("h", 7) - .15, [.25, 3.25, 2.0], [0, TOP, -.05], 1.7);
    const at = (t) => ks.findIndex((x) => x[0] === t);
    ks[at(b0("m10"))] = room(b0("m10"), [1.95, 2.05, 2.7], [0, .95, -.05], 2.2); ks[at(b0("z"))] = room(b0("z"), [-1.7, 1.6, 2.35], [-.1, 1.0, 0], 2.2);
    ks[ks.length - 1] = room(w("z", 7), [-.42, 1.22, 1.3], [-.17, 1.06, .1], 2.2); return ks; } });
