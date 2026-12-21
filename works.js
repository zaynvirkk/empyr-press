/* Money passing through, as a machine on a studio floor: ivory pieces, red parts and real gold coins under one soft key light. A mill drops
its coins down a drain until a red gate turns them; customers toss coins into an insurer; the coins pile up in a glass tank and leave it to
buy businesses that send more back. Each move adds one piece and the coins find their way through it. Calm by rule: one slow camera that
never cuts, one piece in focus at a time, no flashes. */
import { THREE, V, stage, tag, meter, count, band } from "./glk.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
await document.fonts.load('900 120px "Public Sans"');
const S = stage({ bg: 0x0b0a09, fov: 40, exposure: .95, bloom: [.18, .4, .9], dof: [.00012, .004], warm: () => .6 }), { sc, cam, gl, lens } = S;
const b0 = (id) => B(id).t0, w = (id, n) => word(id, n), rnd = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const LABELS = ["BUY THE MILL", "TAKE THE CASH", "BUY INSURANCE", "SEE THE GAP", "INVEST THE FLOAT", "BUY CASH MACHINES", "REPEAT", "GROW THE FLOAT", "$171 BILLION", "A TRILLION"];

// the studio: an environment for reflections, one warm key with soft shadows, a cool rim, a dark seamless floor
gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const pm = new THREE.PMREMGenerator(gl); sc.environment = pm.fromScene(new RoomEnvironment(), .04).texture; sc.environmentIntensity = .35;
const key = new THREE.DirectionalLight(0xffe2c4, 2.4); key.position.set(-40, 70, 45); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; key.shadow.bias = -.0004;
Object.assign(key.shadow.camera, { left: -80, right: 80, top: 80, bottom: -80, near: 10, far: 220 }); sc.add(key);
const rim = new THREE.DirectionalLight(0x9fb4ff, .7); rim.position.set(50, 30, -60); sc.add(rim); sc.add(new THREE.HemisphereLight(0xfff1e0, 0x0b0a09, .25));
const floorM = new THREE.MeshStandardMaterial({ color: 0x1a1714, roughness: .62, metalness: 0 }), floor = new THREE.Mesh(new THREE.CircleGeometry(400, 96).rotateX(-Math.PI / 2), floorM); floor.receiveShadow = true; sc.add(floor);
sc.fog = new THREE.Fog(0x0b0a09, 160, 330);

const IVORY = new THREE.MeshStandardMaterial({ color: 0xe8dfcf, roughness: .42 }), RED = new THREE.MeshStandardMaterial({ color: 0xd2321a, roughness: .32 }), DARK = new THREE.MeshStandardMaterial({ color: 0x050403, roughness: .9 });
const GLASS = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .04, transmission: 1, thickness: .6, ior: 1.45, transparent: true, opacity: .32, envMapIntensity: 1.2, side: THREE.DoubleSide, depthWrite: false });
const mesh = (geo, mat, p, grp) => { const m = new THREE.Mesh(geo, mat); m.position.copy(p ?? V(0, 0, 0)); m.castShadow = m.receiveShadow = true; (grp ?? sc).add(m); return m; };
const piece = (p) => { const g = new THREE.Group(); g.position.copy(p); sc.add(g); return g; };

// the pieces
const MILLP = V(-34, 0, 16), INSP = V(0, 0, 4), TANKP = V(22, 0, -10), SEESP = V(-10, 0, -26), DRAINP = V(-34, 0, 32);
const mill = piece(MILLP); mesh(new THREE.BoxGeometry(20, 7, 11).translate(0, 3.5, 0), IVORY, null, mill);
for (let k = 0; k < 4; k++) { const sh = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(5, 0), new THREE.Vector2(5, 3.2)]); mesh(new THREE.ExtrudeGeometry(sh, { depth: 11, bevelEnabled: false }).translate(-10 + k * 5, 7, -5.5), IVORY, null, mill); }
mesh(new THREE.CylinderGeometry(1, 1.3, 15, 24).translate(7, 7.5, -3), IVORY, null, mill); mesh(new THREE.BoxGeometry(6, 4.5, .4).translate(-2, 2.25, 5.6), DARK, null, mill);
const drain = piece(DRAINP); mesh(new THREE.TorusGeometry(4, .7, 16, 48).rotateX(Math.PI / 2).translate(0, .3, 0), IVORY, null, drain); mesh(new THREE.CircleGeometry(4, 48).rotateX(-Math.PI / 2).translate(0, .06, 0), DARK, null, drain);
const gate = piece(DRAINP.clone().add(V(0, 0, -5))); const flap = mesh(new THREE.BoxGeometry(10, .6, 7).translate(0, 0, 3.5), RED, V(0, .8, 0), gate);
const ins = piece(INSP); mesh(new THREE.CylinderGeometry(6, 6.6, 24, 48).translate(0, 12, 0), IVORY, null, ins); mesh(new THREE.CylinderGeometry(6.7, 6.7, 2, 48).translate(0, 18, 0), RED, null, ins);
mesh(new THREE.TorusGeometry(4.4, .5, 12, 40).rotateX(Math.PI / 2).translate(0, 24.2, 0), IVORY, null, ins);
const CUST = [...Array(8)].map((_, k) => { const a = k / 8 * TAU + .3, p = INSP.clone().add(V(Math.cos(a) * 19, 0, Math.sin(a) * 19)); const c = piece(p); mesh(new THREE.CylinderGeometry(1.4, 1.8, 4 + rnd(k, 1) * 3, 24).translate(0, 2.5, 0), IVORY, null, c); return c; });
const tank = piece(TANKP), TANKH = 22; mesh(new THREE.CylinderGeometry(7, 7, TANKH, 64, 1, true).translate(0, TANKH / 2, 0), GLASS, null, tank).castShadow = false;
mesh(new THREE.CylinderGeometry(7.6, 7.6, 1.2, 64).translate(0, .6, 0), IVORY, null, tank); mesh(new THREE.TorusGeometry(7, .35, 12, 64).rotateX(Math.PI / 2).translate(0, TANKH, 0), IVORY, null, tank);
const sees = piece(SEESP); mesh(new THREE.BoxGeometry(9, 6, 7).translate(0, 3, 0), IVORY, null, sees); mesh(new THREE.ConeGeometry(6.6, 3.6, 4).rotateY(Math.PI / 4).translate(0, 7.8, 0), RED, null, sees);
const BIZP = [V(44, 0, -34), V(52, 0, -14), V(46, 0, 8), V(30, 0, -40), V(8, 0, -46)], biz = BIZP.map((p, k) => { const g = piece(p), h = 6 + rnd(k, 2) * 9; mesh(new THREE.BoxGeometry(6, h, 6).translate(0, h / 2, 0), IVORY, null, g); mesh(new THREE.BoxGeometry(6.2, .8, 6.2).translate(0, h * .7, 0), RED, null, g); return g; });
const INS2P = [V(-26, 0, -12), V(10, 0, 30)], ins2 = INS2P.map((p) => { const g = piece(p); mesh(new THREE.CylinderGeometry(4.4, 4.8, 17, 40).translate(0, 8.5, 0), IVORY, null, g); mesh(new THREE.CylinderGeometry(4.9, 4.9, 1.5, 40).translate(0, 12.5, 0), RED, null, g); return g; });

// the gold: coins in flight along hops, and a pile that rises in the tank
const COINS = 1400, coin = new THREE.InstancedMesh(new THREE.CylinderGeometry(.9, .9, .26, 28), new THREE.MeshStandardMaterial({ color: 0xffbf62, metalness: 1, roughness: .26, envMapIntensity: 2.2 }), COINS);
coin.castShadow = true; coin.instanceMatrix.setUsage(THREE.DynamicDrawUsage); sc.add(coin); const STACK = 800, pile = new THREE.InstancedMesh(coin.geometry, coin.material, STACK); pile.castShadow = true; sc.add(pile);
const streams = []; let used = 0;
const hop = (a, b, h, n, on, rate = .4, fall = 0) => { streams.push({ a, b, h, n, on, rate, fall, i0: used }); used += n; };
const top = (g, y) => g.position.clone().add(V(0, y, 0)), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), ONE = V(1, 1, 1), HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
const on = (t0, d = .8) => (t) => seg(t, t0(), t0() + d), off = (t0, d = .6) => (t) => 1 - seg(t, t0(), t0() + d), both = (a, b) => (t) => Math.min(a(t), b(t));
const millOut = MILLP.clone().add(V(-2, 1.4, 6.4));
hop(millOut, DRAINP.clone().add(V(0, .4, 0)), 4, 34, both(on(() => 0), off(() => w("m2", 6))), .55, 1);
hop(millOut, top(ins, 24.6), 12, 34, on(() => w("m2", 6)), .42);
CUST.forEach((c, k) => hop(top(c, 7), top(ins, 24.6), 6, 9, on(() => w("m4", 1) + k * .08), .5));
hop(INSP.clone().add(V(4, 1, 5)), V(14, .5, 24), 2, 6, on(() => w("m4", 5)), .08);
hop(top(ins, 20), top(tank, TANKH + 1), 7, 30, on(() => w("m5", 2)), .45);
hop(top(tank, TANKH + 1), top(sees, 9), 9, 22, (t) => seg(t, w("m6", 2), w("m6", 3)) * (1 - seg(t, w("m6", 9), w("m6", 10))), .5);
hop(top(sees, 9), top(tank, TANKH + 1), 8, 24, on(() => w("m6", 15)), .42);
biz.forEach((g, k) => { hop(top(tank, TANKH + 1), top(g, 15), 10, 10, on(() => w("m7", 2) + k * .25), .38); hop(top(g, 15), top(tank, TANKH + 1), 9, 12, on(() => w("m7", 4) + k * .25), .42); });
ins2.forEach((g, k) => hop(top(g, 17.5), top(tank, TANKH + 1), 8, 18, on(() => w("m8", 1) + k * .3), .45));
for (let k = 0; k < 10; k++) hop(V(Math.cos(k) * 70, 0, Math.sin(k) * 70).add(V(0, 4, 0)), top(ins2[k % 2], 17.5), 7, 6, on(() => w("m8", 1) + k * .05), .4);

let flash = 0;
const appear = (g, t0) => (t) => { const k = flash ? 1 : io(seg(t, t0(), t0() + .9)); g.visible = k > 0; g.scale.set(1, Math.max(.001, k), 1); g.position.y = 0; };
const SHOW = [[mill, () => -1], [drain, () => -1], [gate, () => b0("m2") - .2], [ins, () => b0("m3") - .1], ...CUST.map((c, k) => [c, () => b0("m4") + k * .06]), [tank, () => b0("m5") - .1], [sees, () => b0("m6") - .1],
  ...biz.map((g, k) => [g, () => b0("m7") + k * .2]), ...ins2.map((g, k) => [g, () => b0("m8") + k * .25])].map(([g, t0]) => appear(g, t0));
function coins(t) {
  for (const s of streams) { const k = flash ? 1 : s.on(t); for (let j = 0; j < s.n; j++) { const i = s.i0 + j, u = (rnd(i, 3) + t * s.rate) % 1, live = rnd(i, 4) < k;
    if (!live) { coin.setMatrixAt(i, HIDE); continue; } const p = s.a.clone().lerp(s.b, u); p.y += Math.sin(u * Math.PI) * s.h; if (s.fall && u > .85) p.y -= (u - .85) * 40;
    Q.setFromEuler(E.set(t * 4 + i, i, t * 3 + i * .7)); M.compose(p, Q, ONE); coin.setMatrixAt(i, M); } }
  for (let i = used; i < COINS; i++) coin.setMatrixAt(i, HIDE); coin.instanceMatrix.needsUpdate = true;
  const level = flash ? 1 : seg(t, w("m5", 2), b1("m5")) * .25 + seg(t, w("m6", 15), b1("m6")) * .1 + seg(t, w("m7", 4), b1("m7")) * .2 + seg(t, w("m8", 1), b1("m8")) * .2 + seg(t, b0("m9"), w("m9", 10)) * .25;
  const per = 40, rows = Math.floor(STACK / per); for (let i = 0; i < STACK; i++) { const r = Math.floor(i / per), c = i % per, show = r < level * rows;
    if (!show) { pile.setMatrixAt(i, HIDE); continue; } const a = c / per * TAU + r * .37, rad = (c % 3) * 2 + 1 + rnd(i, 5) * 1.2; Q.setFromEuler(E.set((rnd(i, 6) - .5) * .5, 0, (rnd(i, 7) - .5) * .5));
    M.compose(TANKP.clone().add(V(Math.cos(a) * rad, 1.4 + r * (TANKH - 2) / rows, Math.sin(a) * rad)), Q, ONE); pile.setMatrixAt(i, M); } pile.instanceMatrix.needsUpdate = true;
}
const b1 = (id) => B(id).t1;

// one camera that glides between framings, never cutting: [from, position, target]
const F = (p, d, az, el, ty = 8) => [p.clone().add(V(Math.sin(az) * d * Math.cos(el), ty + d * Math.sin(el), Math.cos(az) * d * Math.cos(el))), p.clone().add(V(0, ty, 0))];
let KEYS = null;
const keys = () => KEYS || (KEYS = [[0, ...F(V(4, 0, -4), 150, .35, .5, 4)], [w("h", 6), ...F(V(6, 0, -6), 132, .55, .42, 6)], [b0("m1") - .3, ...F(MILLP.clone().add(V(0, 0, 8)), 84, -.25, .32, 5)],
  [b0("m2") - .3, ...F(DRAINP.clone().add(V(2, 0, -8)), 80, .35, .5, 3)], [b0("m3") - .3, ...F(V(-6, 0, 6), 96, -.15, .32, 10)], [b0("m4") - .3, ...F(INSP, 108, .45, .42, 8)], [b0("m5") - .3, ...F(V(12, 0, -4), 94, .7, .3, 10)],
  [b0("m6") - .3, ...F(V(8, 0, -18), 104, .25, .34, 8)], [b0("m7") - .3, ...F(V(30, 0, -18), 112, .85, .4, 6)], [b0("m8") - .3, ...F(V(2, 0, 2), 128, -.35, .45, 6)], [b0("m9") - .3, ...F(TANKP, 82, .5, .24, 12)],
  [b0("m10") - .3, ...F(V(8, 0, -6), 168, .2, .55, 4)], [b0("z") - .3, ...F(V(8, 0, -6), 190, -.1, .62, 4)]]);
function glide(t) {
  const K = keys(); let i = K.findLastIndex((k) => t >= k[0]); if (i < 0) i = 0; const [t0, p, q] = K[i], [, p0, q0] = K[Math.max(0, i - 1)], u = i ? io(seg(t, t0, t0 + 1.8)) : 1;
  const pos = p0.clone().lerp(p, u), at = q0.clone().lerp(q, u), drift = .06 * Math.sin(t * .17), r = pos.clone().sub(at); r.applyAxisAngle(V(0, 1, 0), drift + (t - t0) * .006);
  cam.position.copy(at).add(r.multiplyScalar(1 - .05 * seg(t, t0 + 1.8, t0 + 8))); cam.lookAt(at); if (lens) lens.uniforms.focus.value = cam.position.distanceTo(at);
}

const SUB = [["1965 · LOSING MONEY", "m1", 3], ["NOT ONE MORE DOLLAR IN", "m2", 7], ["1967 · AN INSURER", "m3", 6], ["PAID TODAY · CLAIMS YEARS LATER", "m4", 3], ["THE FLOAT", "m5", 9], ["1972 · $25 MILLION", "m6", 5],
  ["PROFITS BUY THE NEXT", "m7", 2], ["NEVER BORROWED", "m8", 9], ["THE FLOAT, 2024", "m9", 4], ["BERKSHIRE HATHAWAY", "m10", 1]];
scene = (t) => {
  flash = t < b0("m1") - .3 ? 1 : 0; SHOW.forEach((f) => f(t)); flap.rotation.x = -(flash ? 1 : io(seg(t, w("m2", 6), w("m2", 6) + .7))) * 1.25;
  coins(t); glide(t); S.draw(t);
  const cur = SUB.findLastIndex(([, id]) => t >= b0(id)); if (cur >= 0 && t < b0("z")) { const [s, id, n] = SUB[cur]; tag(540, 1640, s, seg(t, w(id, n), w(id, n) + .5) * (1 - seg(t, b1(id), b1(id) + .3)), { px: 40, col: "#ffd9b0" }); }
  if (t > b0("m3") && t < b1("m3") + .3) band(1440, 1620, 1 - seg(t, b1("m3"), b1("m3") + .3)), count(t, w("m3", 9), w("m3", 13), 8.6e6, 540, 1540, 96, "#ffe1bd", 1 - seg(t, b1("m3"), b1("m3") + .3));
  if (t > b0("m9") && t < b1("m9") + .3) band(1440, 1620, 1 - seg(t, b1("m9"), b1("m9") + .3)), count(t, w("m9", 1), w("m9", 11), 171e9, 540, 1540, 92, "#ffe1bd", 1 - seg(t, b1("m9"), b1("m9") + .3));
  meter(t, LABELS);
};
window.ready = Promise.resolve();
