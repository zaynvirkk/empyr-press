/* Money passing through, told in gold dust: sixty thousand grains of light that flow from one shape to the next, one shape a move. A mill that
leaks red, a coin, a shield, an hourglass, the word FLOAT, a box of candy, a street of businesses, three shields, the float and the trillion;
at the end they spin into a ring, money always moving. Calm by rule: one slow camera that never cuts, one shape on screen, no flashes. */
import { THREE, V, stage, tag, meter } from "./glk.js";
import { MeshSurfaceSampler } from "three/addons/math/MeshSurfaceSampler.js";
await document.fonts.load('900 300px "Public Sans"');
const S = stage({ bg: 0x030202, fov: 34, exposure: 1, bloom: [.35, .5, .62], mirror: true, mirrorTint: 0x3a3634, dof: [.00018, .006], warm: () => .75 }), { sc, cam, lens } = S;
const b0 = (id) => B(id).t0, w = (id, n) => word(id, n);
const LABELS = ["BUY THE MILL", "TAKE THE CASH", "BUY INSURANCE", "SEE THE GAP", "INVEST THE FLOAT", "BUY CASH MACHINES", "REPEAT", "GROW THE FLOAT", "$171 BILLION", "A TRILLION"];
const N = 60000, rng = (() => { let a = 7; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let x = Math.imul(a ^ a >>> 15, 1 | a); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; })();

// the shapes, each N points
function parts(list, y0 = 0) { // [geometry, weight] pieces sampled over their surface, each in proportion to its area times its weight
  const ss = list.map(([geo, wt]) => { const s = new MeshSurfaceSampler(new THREE.Mesh(geo)); s.setRandomGenerator(rng); s.build(); return [s, s.distribution.at(-1) * (wt ?? 1)]; });
  const total = ss.reduce((a, [, w]) => a + w, 0), out = new Float32Array(N * 3), p = new THREE.Vector3(); let i = 0;
  ss.forEach(([s, wt], k) => { const n = k === ss.length - 1 ? N - i : Math.round(N * wt / total); for (let j = 0; j < n; j++, i++) { s.sample(p); out.set([p.x, p.y + y0, p.z], i * 3); } });
  return out;
}
function words(text, wd, y0 = 3) { // points filling a word, with a little depth
  const c = document.createElement("canvas"), rows = text.split("\n"); c.width = 1024; c.height = 300 * rows.length; const x = c.getContext("2d");
  x.fillStyle = "#fff"; x.textAlign = "center"; x.textBaseline = "middle"; rows.forEach((r, i) => { let f = 280; x.font = `900 ${f}px "Public Sans"`; while (x.measureText(r).width > 990) { f -= 8; x.font = `900 ${f}px "Public Sans"`; } x.fillText(r, 512, 150 + i * 300); });
  const d = x.getImageData(0, 0, c.width, c.height).data, hit = []; for (let k = 0; k < d.length; k += 4 * 2) if (d[k + 3] > 140) hit.push(k / 4);
  const out = new Float32Array(N * 3), s = wd / 1024; for (let i = 0; i < N; i++) { const q = hit[Math.floor(rng() * hit.length)], px = q % c.width + rng(), py = Math.floor(q / c.width) + rng();
    out.set([(px - 512) * s, (c.height - py) * s + y0, (rng() - .5) * 2.4], i * 3); } return out;
}
const tri = () => { const sh = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(5.4, 0), new THREE.Vector2(5.4, 3.6)]); return sh; };
const MILL = parts([[new THREE.BoxGeometry(30, 9, 14).translate(0, 4.5, 0)], ...[0, 1, 2, 3, 4].map((k) => [new THREE.ExtrudeGeometry(tri(), { depth: 14, bevelEnabled: false }).translate(-15 + k * 6, 9, -7)]),
  [new THREE.CylinderGeometry(1.2, 1.6, 22, 24).translate(11, 11, -3)]]);
const COIN = parts([[new THREE.CylinderGeometry(13, 13, 2.4, 96).rotateX(Math.PI / 2).translate(0, 15, 0)], [new THREE.TorusGeometry(10.5, .5, 12, 96).translate(0, 15, 1.4), 3], [new THREE.TorusGeometry(10.5, .5, 12, 96).translate(0, 15, -1.4), 3]]);
const shieldGeo = (x, s = 1) => { const sh = new THREE.Shape(); sh.moveTo(0, 12); sh.quadraticCurveTo(6, 12, 10, 14); sh.lineTo(10, 3); sh.quadraticCurveTo(10, -8, 0, -13); sh.quadraticCurveTo(-10, -8, -10, 3); sh.lineTo(-10, 14); sh.quadraticCurveTo(-6, 12, 0, 12);
  return new THREE.ExtrudeGeometry(sh, { depth: 3, bevelEnabled: true, bevelSize: .6, bevelThickness: .6, bevelSegments: 3 }).translate(0, 0, -1.5).scale(s, s, s).translate(x, 14 * s + 1, 0); };
const SHIELD = parts([[shieldGeo(0)]]);
const glass = [[0, 0], [9, 0], [9, 1], [8.6, 3], [6.5, 8], [2.5, 12.2], [1, 14], [2.5, 15.8], [6.5, 20], [8.6, 25], [9, 27], [9, 28], [0, 28]].map(([x, y]) => new THREE.Vector2(x, y));
const HOUR = parts([[new THREE.LatheGeometry(glass, 64), 1], [new THREE.ConeGeometry(7, 7, 48).rotateX(Math.PI).translate(0, 22, 0), 1.4], [new THREE.ConeGeometry(8, 6, 48).translate(0, 3, 0), 1.8]], 0);
const FLOAT = words("FLOAT", 34, 6);
const BOX = parts([[new THREE.BoxGeometry(22, 11, 16).translate(0, 5.5, 0), 1], [new THREE.BoxGeometry(2.4, 11.4, 16.4).translate(0, 5.5, 0), 1.2], [new THREE.BoxGeometry(22.4, 11.4, 2.4).translate(0, 5.5, 0), 1.2],
  [new THREE.TorusGeometry(3, .9, 12, 40).scale(1, .6, 1).translate(-3, 12.4, 0), 2], [new THREE.TorusGeometry(3, .9, 12, 40).scale(1, .6, 1).translate(3, 12.4, 0), 2]]);
const TOWERS = parts([[-14, -8, 9], [-4, -9, 17], [7, -8, 12], [15, -6, 7], [-12, 5, 13], [0, 5, 22], [12, 6, 15], [-3, 16, 10], [10, 17, 8]].map(([x, z, h]) => [new THREE.BoxGeometry(6, h, 6).translate(x, h / 2, z)]));
const SHIELDS = parts([[shieldGeo(-15, .62)], [shieldGeo(0, .78)], [shieldGeo(15, .62)]]);
const B171 = words("$171\nBILLION", 32, 2), T1 = words("$1\nTRILLION", 34, 2);
const RING = (() => { const out = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const a = rng() * TAU, r = 10 + Math.pow(rng(), 1.6) * 17, h = (rng() - .5) * (1.2 + (r - 10) * .08);
  out.set([Math.cos(a) * r, 14 + h, Math.sin(a) * r], i * 3); } return out; })();
const DUST = (() => { const out = new Float32Array(N * 3); for (let i = 0; i < N; i++) out.set([(rng() - .5) * 160, rng() * 70, (rng() - .5) * 160], i * 3); return out; })();

// the grains: each moves from where it was to where it is going, late or early by its own seed, and swirls a little on the way
const geo = new THREE.BufferGeometry(), A = new THREE.BufferAttribute(new Float32Array(N * 3), 3), Bt = new THREE.BufferAttribute(new Float32Array(N * 3), 3), seed = new Float32Array(N);
for (let i = 0; i < N; i++) seed[i] = rng(); geo.setAttribute("position", A); geo.setAttribute("to", Bt); geo.setAttribute("seed", new THREE.BufferAttribute(seed, 1));
const U = { k: { value: 0 }, time: { value: 0 }, leak: { value: 0 }, flow: { value: 0 }, bob: { value: 0 }, spin: { value: 0 }, size: { value: 1.05 } };
const pts = new THREE.Points(geo, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `attribute vec3 to; attribute float seed; uniform float k, time, leak, flow, bob, spin, size; varying vec3 vC; varying float vA;
    void main(){ float e = clamp((k * 1.45 - seed * .45), 0., 1.); e = e * e * (3. - 2. * e); vec3 p = mix(position, to, e);
      float swirl = sin(e * 3.14159); p += vec3(sin(seed * 91. + time * .9), cos(seed * 37. + time * 1.1) * .6 + .5, sin(seed * 53. + time * .7)) * swirl * 9.;
      p += vec3(sin(time * 1.7 + seed * 40.), cos(time * 1.3 + seed * 70.), sin(time * 1.1 + seed * 20.)) * .12;
      p.y += sin(time * 1.4 + p.x * .12) * bob * .9;
      float a = time * .35 * (.6 + seed) * spin; p.xz = mat2(cos(a), -sin(a), sin(a), cos(a)) * p.xz;
      float lk = step(seed, .07) * leak; float f = fract(time * .35 + seed * 13.); p.y -= lk * f * 26.; p.x += lk * sin(seed * 300.) * f * 3.;
      float st = step(seed, .1) * flow; float g = fract(time * .45 + seed * 9.); p = mix(p, vec3(sin(seed * 500.) * .45, 14. - g * 8., cos(seed * 500.) * .45), st);
      vec3 gold = mix(vec3(1., .58, .2), vec3(1., .93, .78), pow(fract(seed * 7.13), 3.)); vC = mix(gold, vec3(1., .2, .08), lk); vA = mix(1., 1. - f, lk);
      vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv; gl_PointSize = size * (.6 + .8 * fract(seed * 3.7)) * 380. / -mv.z; }`,
  fragmentShader: `varying vec3 vC; varying float vA; void main(){ float d = length(gl_PointCoord - .5) * 2.; float a = smoothstep(1., .2, d); gl_FragColor = vec4(vC * .3, a * vA); }` }));
pts.frustumCulled = false; sc.add(pts);
const haze = new THREE.Mesh(new THREE.CircleGeometry(70, 64).rotateX(-Math.PI / 2).translate(0, .02, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `varying vec2 vU; void main(){ vU = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
  fragmentShader: `varying vec2 vU; void main(){ float d = length(vU) / 70.; gl_FragColor = vec4(vec3(1., .55, .22) * .05 * pow(1. - d, 2.), 1.); }` })); sc.add(haze);

// the plan: which shape, from when, framed how far away
let PLAN = null;
const plan = () => PLAN || (PLAN = [[0, MILL, 112, 12, 1], [w("h", 7) - .3, T1, 112, 13, 0], [b0("m1") - .35, MILL, 108, 11, 1], [b0("m2") - .35, COIN, 96, 15, 0], [b0("m3") - .35, SHIELD, 92, 14, 0], [b0("m4") - .35, HOUR, 98, 14, 1],
  [b0("m5") - .35, FLOAT, 106, 12, 0], [b0("m6") - .35, BOX, 112, 8, 1], [b0("m7") - .35, TOWERS, 112, 11, 1], [b0("m8") - .35, SHIELDS, 126, 13, 0], [b0("m9") - .35, B171, 108, 12, 0], [b0("m10") - .35, T1, 112, 13, 0], [b0("z") - .2, RING, 128, 16, 1]]);
const SUB = { [2]: "1965 · LOSING MONEY", [3]: "NOT ONE MORE DOLLAR IN", [4]: "1967 · $8.6 MILLION", [5]: "PAID TODAY · CLAIMS YEARS LATER", [6]: "THE MONEY IN BETWEEN", [7]: "1972 · $25 MILLION", [8]: "PROFITS BUY THE NEXT", [9]: "NEVER BORROWED", [10]: "THE FLOAT, 2024", [11]: "BERKSHIRE HATHAWAY" };
let shown = -1, MORPH = 1.5;
scene = (t) => {
  const P = plan(), i = Math.max(0, P.findLastIndex((p) => t >= p[0])), [t0, to, dist, ty] = P[i], from = i ? P[i - 1][1] : DUST;
  if (shown !== i) { A.array.set(from); Bt.array.set(to); A.needsUpdate = Bt.needsUpdate = true; shown = i; }
  const k = seg(t, t0, t0 + MORPH); U.k.value = k; U.time.value = t;
  U.leak.value = to === MILL ? seg(t, t0 + 1, t0 + 1.6) : 0; U.flow.value = to === HOUR ? seg(t, t0 + 1.2, t0 + 1.8) : 0; U.bob.value = to === FLOAT ? seg(t, t0 + 1, t0 + 2) : 0; U.spin.value = to === RING ? seg(t, t0 + .6, t0 + 2.4) : 0;
  const [, , d0, y0, r0] = i ? P[i - 1] : P[0], u = io(seg(t, t0, t0 + 1.8)), d = lerp(d0, dist, u), y = lerp(y0, ty, u), turn = lerp(r0, P[i][4], u), a = (.12 + .5 * turn) * Math.sin(t * .13), lift = .2 + .05 * Math.sin(t * .2);
  cam.position.set(Math.sin(a) * d, y + d * lift, Math.cos(a) * d); cam.lookAt(0, y, 0); if (lens) lens.uniforms.focus.value = d;
  S.draw(t);
  const sub = SUB[i]; if (sub) tag(540, 1640, sub, seg(t, t0 + .9, t0 + 1.5) * (1 - seg(t, P[i + 1]?.[0] ?? 1e9, (P[i + 1]?.[0] ?? 1e9) + .3)), { px: 40, col: "#ffd9b0" });
  meter(t, LABELS);
};
window.ready = Promise.resolve();
