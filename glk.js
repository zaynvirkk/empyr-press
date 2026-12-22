/* The glow stage shared by the 3D looks: a three.js scene drawn through real bloom (light that spills past bright edges), filmic
tone, and helpers that put words on screen where a point of the world lands. The kit's canvas takes each frame and adds the
voice's captions, the camera hits and the closing card. */
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { Reflector } from "three/addons/objects/Reflector.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { Pass, FullScreenQuad } from "three/addons/postprocessing/Pass.js";
export { THREE };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);

export function stage({ bg = 0x05070d, fov = 40, exposure = 1, bloom = [1.1, .55, .2], mirror = false, mirrorTint = 0x8a919c, fog = 0, warm = () => 0, dof = null, ao = 0, ink = null, sky = null }) {
  // dof: [aperture, max blur], a lens that holds one distance sharp; ao: how dark the soft shadows in corners are; ink: [colour, strength] for drawn outlines; sky: [top, horizon] colours
  const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.setPixelRatio(1); gl.setSize(W, H, false);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = exposure;
  const sc = new THREE.Scene(); sc.background = sky ? skyTex(...sky) : new THREE.Color(bg); if (fog) sc.fog = new THREE.FogExp2(sky ? sky[1] : bg, fog);
  const cam = new THREE.PerspectiveCamera(fov, W / H, .1, 5000); cam.userData.fov = fov;
  if (mirror) { const m = new Reflector(new THREE.PlaneGeometry(4000, 4000), { textureWidth: W / 2, textureHeight: H / 2, color: mirrorTint, clipBias: .003 }); m.rotateX(-Math.PI / 2); m.position.y = -.08; sc.add(m); }
  const comp = new EffectComposer(gl); comp.setPixelRatio(1); comp.setSize(W, H); comp.addPass(new RenderPass(sc, cam));
  const occ = ao && new GTAOPass(sc, cam, W, H); if (occ) { occ.blendIntensity = ao; comp.addPass(occ); }
  if (ink) comp.addPass(new InkPass(sc, cam, ink));
  const lens = dof && new BokehPass(sc, cam, { focus: 40, aperture: dof[0], maxblur: dof[1] }); if (lens) comp.addPass(lens);
  const glow = new UnrealBloomPass(new THREE.Vector2(W, H), ...bloom); comp.addPass(glow); comp.addPass(new OutputPass());
  const proj = (v) => { const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z < 1]; };
  const draw = (t) => { comp.render(); g.drawImage(gl.domElement, 0, 0, W, H); finish(t, warm(t)); };
  return { gl, sc, cam, glow, proj, draw, lens, occ };
}

function skyTex(top, horizon) { // a painted sky: one colour overhead fading to another at the horizon
  const c = document.createElement("canvas"); c.width = 4; c.height = 512; const x = c.getContext("2d"), gr = x.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, "#" + new THREE.Color(top).getHexString()); gr.addColorStop(.62, "#" + new THREE.Color(horizon).getHexString()); gr.addColorStop(1, "#" + new THREE.Color(horizon).getHexString());
  x.fillStyle = gr; x.fillRect(0, 0, 4, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

class InkPass extends Pass { // drawn outlines: wherever the surface turns or one thing stands in front of another, a line of ink
  constructor(sc, cam, [col, k]) {
    super(); this.sc = sc; this.cam = cam; this.nm = new THREE.MeshNormalMaterial();
    this.nt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }); this.nt.depthTexture = new THREE.DepthTexture(W, H, THREE.FloatType);
    this.q = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tN: { value: this.nt.texture }, tD: { value: this.nt.depthTexture }, near: { value: .1 }, far: { value: 1000 }, px: { value: new THREE.Vector2(1.6 / W, 1.6 / H) }, ink: { value: new THREE.Color(col) }, k: { value: k } },
      vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
      fragmentShader: `#include <packing>
        uniform sampler2D tDiffuse, tN, tD; uniform float near, far, k; uniform vec2 px; uniform vec3 ink; varying vec2 vUv;
        float z(vec2 u){ return -perspectiveDepthToViewZ(texture2D(tD, u).x, near, far); }
        vec3 n(vec2 u){ return texture2D(tN, u).xyz * 2. - 1.; }
        void main(){ vec4 c = texture2D(tDiffuse, vUv); float z0 = z(vUv); vec3 n0 = n(vUv); float e = 0.;
          for (int i = 0; i < 4; i++) { vec2 o = (i == 0 ? vec2(1, 0) : i == 1 ? vec2(-1, 0) : i == 2 ? vec2(0, 1) : vec2(0, -1)) * px;
            float zi = z(vUv + o); vec3 ni = n(vUv + o); e = max(e, smoothstep(.025, .06, abs(zi - z0) / min(zi, z0)));
            e = max(e, smoothstep(.3, .6, length(ni - n0))); }
          e *= k * (1. - smoothstep(180., 420., z0)); gl_FragColor = vec4(mix(c.rgb, ink, clamp(e, 0., 1.)), c.a); }` }));
  }
  render(r, wb, rb) {
    const ov = this.sc.overrideMaterial, bg = this.sc.background, cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha();
    this.sc.overrideMaterial = this.nm; this.sc.background = null; r.setRenderTarget(this.nt); r.setClearColor(0x000000, 0); r.clear(); r.render(this.sc, this.cam);
    this.sc.overrideMaterial = ov; this.sc.background = bg; r.setClearColor(cc, ca);
    const u = this.q.material.uniforms; u.tDiffuse.value = rb.texture; u.near.value = this.cam.near; u.far.value = this.cam.far;
    r.setRenderTarget(this.renderToScreen ? null : wb); this.q.render(r);
  }
}

let GRAIN = null;
function finish(t, warm) { // the grade every glow film shares: cold to warm as the plan pays off, and fine grain
  GRAIN ??= (() => { const c = document.createElement("canvas"); c.width = 540; c.height = 960; const x = c.getContext("2d"), im = x.createImageData(540, 960);
    for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (hash(i, 61) - .5) * 90; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } x.putImageData(im, 0, 0); return c; })();
  g.save(); g.globalCompositeOperation = "soft-light"; g.fillStyle = `rgba(${Math.round(lerp(60, 255, warm))},${Math.round(lerp(110, 150, warm))},${Math.round(lerp(220, 70, warm))},.32)`; g.fillRect(0, 0, W, H);
  const f = Math.floor(t * 30); g.globalCompositeOperation = "overlay"; g.globalAlpha = .07; g.drawImage(GRAIN, -Math.floor(hash(f, 62) * 60), -Math.floor(hash(f, 63) * 60), W + 60, H + 60); g.restore();
}

export function shot(cam, keys, t) { // a camera path: keys = [[time, position, target, move seconds]], at least a 1.6 s glide, never a cut. It never stops:
  // each shot keeps pushing slowly in
  let i = keys.findLastIndex((k) => t >= k[0]); if (i < 0) i = 0;
  const [t0, p, q, d0] = keys[i], d = Math.max(1.6, d0), [, p0, q0] = keys[Math.max(0, i - 1)], u = i ? io(seg(t, t0, t0 + d)) : 1, push = .14 * seg(t, t0 + d, t0 + d + 6);
  const at = new THREE.Vector3().lerpVectors(q0, q, u), pos = new THREE.Vector3().lerpVectors(p0, p, u); pos.lerp(at, push);
  cam.position.copy(pos).add(V(Math.sin(t * .37) * .6, Math.sin(t * .29) * .4, 0).multiplyScalar(p.distanceTo(q) * .012)); cam.lookAt(at);
}

export function tag(x, y, text, k, { col = CREAM, px = 46, plate = "rgba(5,7,13,.72)", line = null, weight = 800 } = {}) { // words pinned to a point of the world
  if (k <= 0) return; g.save(); g.globalAlpha *= cl(k * 2); g.font = `${weight} ${px}px "Public Sans"`; g.letterSpacing = "2px"; g.textAlign = "center"; g.textBaseline = "middle";
  const w = g.measureText(text).width + px * .9, h = px * 1.55, s = lerp(.9, 1, out(cl(k))); g.translate(x, y); g.scale(s, s);
  if (line) { g.strokeStyle = col; g.lineWidth = 3; g.beginPath(); g.moveTo(0, h / 2); g.lineTo(0, line); g.stroke(); g.beginPath(); g.arc(0, line, 7, 0, TAU); g.fillStyle = col; g.fill(); }
  if (plate) { g.fillStyle = plate; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, h / 2); g.fill(); g.strokeStyle = col; g.globalAlpha *= .55; g.lineWidth = 2; g.stroke(); g.globalAlpha /= .55; }
  g.fillStyle = col; g.fillText(text, 0, 2); g.restore();
}

export function sprites(n, size, colour, place) { // n glowing points; place(i) gives [x, y, z, seed]; colour per point via the seed
  const geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), seed = new Float32Array(n);
  for (let i = 0; i < n; i++) { const [x, y, z, s] = place(i); pos.set([x, y, z], i * 3); seed[i] = s; }
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("seed", new THREE.BufferAttribute(seed, 1));
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { time: { value: 0 }, size: { value: size }, colour: { value: new THREE.Color(colour) }, shift: { value: new THREE.Vector3() }, fade: { value: 1 } },
    vertexShader: `attribute float seed; uniform float time, size; uniform vec3 shift; varying float vS; void main(){ vS = seed; vec4 mv = modelViewMatrix * vec4(position + shift * (0.95 + 0.1 * fract(seed * 7.3)), 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = min(34.0, size * (0.7 + 0.6 * fract(seed * 3.1)) * (0.8 + 0.2 * sin(time * 9.0 + seed * 40.0)) * 900.0 / -mv.z); }`,
    fragmentShader: `uniform vec3 colour; uniform float fade; varying float vS; void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = smoothstep(1.0, 0.0, d); a = a * a; gl_FragColor = vec4(colour * (0.6 + 1.6 * a), a * fade); }` });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; return pts;
}

const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

export function meter(t, labels) { // the move counter every ten-move film carries: MOVE 04 /10, what the move was, ten pips
  const at = (i) => B(`m${i}`).t0 - .1; let n = 0; for (let i = 1; i <= 10; i++) if (t >= at(i)) n = i; if (!n) return;
  const done = seg(t, B("z").t0, B("z").t0 + .6), punch = out(seg(t, at(n), at(n) + .3)), x0 = 64, y0 = 480;
  g.save(); const sh = g.createRadialGradient(x0 + 120, y0 + 110, 20, x0 + 120, y0 + 110, 330); sh.addColorStop(0, "rgba(0,0,0,.55)"); sh.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = sh; g.fillRect(0, y0 - 200, 560, 560);
  g.textBaseline = "alphabetic"; g.textAlign = "left"; g.fillStyle = "rgba(243,234,216,.7)"; g.font = `800 30px "Public Sans"`; g.letterSpacing = "6px"; g.fillText(done ? "TEN MOVES" : "MOVE", x0, y0);
  g.save(); g.translate(x0, y0 + 112); const s = lerp(1.4, 1, punch); g.scale(s, s); g.letterSpacing = "0px"; g.font = `900 124px "Public Sans"`; g.shadowColor = HOT; g.shadowBlur = 30 * (1 - punch) + 12; g.fillStyle = HOT;
  const num = String(n).padStart(2, "0"); g.fillText(num, 0, 0); const nw = g.measureText(num).width; g.shadowBlur = 0; g.fillStyle = "rgba(243,234,216,.55)"; g.font = `800 44px "Public Sans"`; g.fillText("/10", nw + 10, 0); g.restore();
  g.globalAlpha = punch; g.fillStyle = CREAM; g.font = `800 34px "Public Sans"`; g.letterSpacing = "3px"; g.fillText(done ? "AHEAD" : labels[n - 1], x0, y0 + 168); g.globalAlpha = 1;
  for (let i = 0; i < 10; i++) { const x = x0 + 8 + i * 36, y = y0 + 212, cur = i === n - 1 && !done; g.beginPath(); g.arc(x, y, cur ? 10 : 7, 0, TAU);
    if (i < n || done) { g.shadowColor = cur || done ? HOT : CREAM; g.shadowBlur = cur || done ? 18 : 6; g.fillStyle = cur || done ? HOT : CREAM; g.fill(); g.shadowBlur = 0; } else { g.strokeStyle = "rgba(243,234,216,.3)"; g.lineWidth = 2; g.stroke(); }
    if (i && (i < n || done)) { g.strokeStyle = done ? HOT : "rgba(243,234,216,.5)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x - 29, y); g.lineTo(x - 9, y); g.stroke(); } }
  g.restore();
}

export function paper(x, y, wd, ht, rot, k, draw) { // a sheet of paper laid over the frame
  if (k <= 0) return; g.save(); g.globalAlpha = cl(k * 1.6); g.translate(x, y + (1 - out(cl(k))) * 120); g.rotate(rot);
  g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 50; g.shadowOffsetY = 20; g.fillStyle = "#f3ead8"; g.fillRect(-wd / 2, -ht / 2, wd, ht); g.shadowColor = "transparent";
  g.fillStyle = "rgba(120,90,50,.08)"; for (let i = 0; i < 40; i++) g.fillRect(-wd / 2 + hash(i, 1) * wd, -ht / 2 + hash(i, 2) * ht, 2 + hash(i, 3) * 6, 1);
  g.fillStyle = "#1b1712"; g.textAlign = "center"; g.textBaseline = "alphabetic"; draw(wd, ht); g.restore(); }

export function stamp(x, y, text, k, rot = -.16, px = 150, col = HOT) { // a rubber stamp slammed onto the frame
  if (k <= 0) return; const s = lerp(1.9, 1, out(cl(k * 2.4))); g.save(); g.globalAlpha = cl(k * 3); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  g.font = `900 ${px}px "Public Sans"`; g.textAlign = "center"; g.textBaseline = "middle"; const tw = g.measureText(text).width + px * .4;
  g.strokeStyle = col; g.lineWidth = px * .08; g.strokeRect(-tw / 2, -px * .62, tw, px * 1.24); g.fillStyle = col; g.fillText(text, 0, px * .04); g.restore(); }

export function glowLine(pts, k, col = "255,75,43", width = 1) { // a lit line through screen points, drawn on as k goes 0 to 1
  if (k <= 0 || pts.length < 2) return; const n = Math.max(2, Math.ceil(pts.length * cl(k))); g.save(); g.lineCap = "round"; g.lineJoin = "round";
  for (const [lw, al] of [[20, .12], [8, .35], [3, 1]]) { g.strokeStyle = `rgba(${col},${al})`; g.lineWidth = lw * width; g.beginPath(); pts.slice(0, n).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }
  g.restore(); return pts[n - 1]; }

export function dot(x, y, r, col = HOT, k = 1) { if (k <= 0) return; g.save(); g.globalAlpha = k; const gr = g.createRadialGradient(x, y, 0, x, y, r * 4); gr.addColorStop(0, col); gr.addColorStop(.25, col); gr.addColorStop(1, "rgba(0,0,0,0)");
  g.globalCompositeOperation = "lighter"; g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 4, 0, TAU); g.fill(); g.globalCompositeOperation = "source-over"; g.fillStyle = "#fff6ea"; g.beginPath(); g.arc(x, y, r * .55, 0, TAU); g.fill(); g.restore(); }


// Europe as a lit map: dark land outlined in light over a sea ruled every five degrees, towns as warm points
const LAND = [
  [[-8.9,37],[-9.5,38.7],[-8.9,40],[-8.8,42],[-9.3,43],[-8,43.7],[-5.8,43.6],[-3.8,43.4],[-1.8,43.4],[-1.2,44.5],[-1.3,46],[-2.2,47.1],[-4.5,47.8],[-4.8,48.4],[-3,48.8],[-1.6,48.7],[-1.9,49.7],[-1.2,49.4],[.2,49.5],[1.4,50.1],[1.6,50.9],[2.5,51.1],[3.6,51.4],[4.2,52],[4.7,52.9],[5.5,53.4],[7,53.6],[8.5,53.9],[8.6,54.9],[8.1,55.5],[8.2,56.7],[10,57.6],[10.6,57.7],[10.3,56.6],[10.9,56.2],[10.2,55.2],[11,54.4],[12.5,54.4],[14,54],[16,54.3],[18.5,54.8],[19.8,54.4],[21.2,55.2],[21.1,56.5],[21.8,57.5],[23.5,57],[24,58.3],[28,59.5],[31,60],[31,41.2],[28.9,41.3],[26,40.8],[24,40.6],[22.6,40.5],[22.9,39.2],[23.2,38.2],[24,38],[23.1,37.9],[22.9,36.5],[22.4,36.4],[21.7,36.8],[21.1,37.8],[21.5,38.3],[20.7,38.9],[20,39.7],[19.4,40.4],[19.5,41.8],[18.5,42.4],[16,43.5],[15.2,44.3],[14,45.2],[13.6,45.7],[12.3,45.4],[12.4,44.2],[13.6,43.5],[14.7,42.1],[16.2,41.9],[17.5,40.8],[18.5,40.1],[17,40.5],[16.6,39.6],[17.1,39],[16.1,38],[15.6,38.3],[15.8,39.6],[14.8,40.6],[13.8,41.2],[12.2,41.8],[11.1,42.4],[10.5,43],[10.2,43.9],[8.8,44.4],[7.5,43.8],[6,43.1],[4.8,43.4],[3.1,43.1],[3.2,42],[2.1,41.3],[.9,41],[-.3,39.5],[.2,38.7],[-.7,37.6],[-2.1,36.7],[-4.4,36.7],[-5.6,36],[-6.3,36.8],[-7.4,37.2]],
  [[-5.7,50.1],[-4.2,50.4],[-3.4,50.6],[-1.6,50.7],[.3,50.8],[1.4,51.2],[.9,51.6],[1.7,52.7],[1,52.95],[.3,52.9],[.1,53.6],[-.4,54.5],[-1.2,54.7],[-1.6,55.6],[-2.1,56],[-2.6,56.3],[-2,57.2],[-1.8,57.6],[-3.2,58.6],[-5,58.6],[-5.4,57.9],[-5.7,56.6],[-5.4,55.7],[-4.9,55],[-3.4,54.9],[-3.3,54.2],[-3,53.4],[-4.6,53.3],[-4.1,52.3],[-5.2,51.7],[-3.3,51.4],[-4.5,51]],
  [[-6,52.2],[-6.1,53.4],[-5.6,54.6],[-6.3,55.2],[-7.4,55.3],[-8.4,54.6],[-10,54.2],[-9.9,53.4],[-9.4,52.6],[-10.4,51.9],[-9.5,51.5],[-8,51.8]],
  [[8.4,39],[9.6,39.1],[9.8,40.6],[9.2,41.2],[8.2,40.9]], [[8.6,41.4],[9.4,41.4],[9.5,42.8],[9.3,43],[8.6,42.3]],
  [[12.4,37.8],[13.4,38.2],[15.6,38.3],[15.1,37.3],[15.1,36.7],[14.3,36.8]], [[23.6,35.5],[26.3,35.3],[26,35.1],[24,35.1]],
  [[5.3,59],[6.5,58.1],[8.1,58.1],[10.6,59.4],[11.2,59],[11.9,57.7],[12.8,56.3],[14.3,55.5],[16.4,56.6],[16.6,57.9],[18.8,59.4],[17.3,60.7],[17.5,62.3],[19.3,63.5],[20.5,64.5],[14,64.5],[10.4,63.5],[8,63],[5.1,62],[5,60.5]]];
export const CITY = { London: [-.13, 51.5], Lisbon: [-9.14, 38.72], Madrid: [-3.7, 40.4], Barcelona: [2.17, 41.39], Berlin: [13.4, 52.5], Paris: [2.35, 48.86], Calais: [1.86, 50.95],
  Normandy: [-.6, 49.35], Huelva: [-6.95, 37.26], Sicily: [14, 37.5], Sardinia: [9, 40], Greece: [22, 39.3], Rome: [12.5, 41.9],
  Almhult: [14.13, 56.55], Stockholm: [18.07, 59.33], Gothenburg: [11.97, 57.7], Malmo: [13, 55.6], Warsaw: [21, 52.23], Poznan: [16.9, 52.4] };
export function europe(sc, { K = 10, lights = 7000 } = {}) {
  const C = Math.cos(48 * Math.PI / 180), P = (lon, lat, y = 0) => V((lon - 6) * K * C, y, -(lat - 47) * K), at = (name, y = 0) => P(...CITY[name], y);
  const inside = (lon, lat) => LAND.some((poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, yi] = poly[i], [xj, yj] = poly[j]; if ((yi > lat) !== (yj > lat) && lon < (xj - xi) * (lat - yi) / (yj - yi) + xi) c = !c; } return c; });
  sc.add(new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000).rotateX(-Math.PI / 2).translate(0, -.1, 0), new THREE.ShaderMaterial({ uniforms: { K: { value: K }, C: { value: C } },
    vertexShader: `varying vec3 vW; void main(){ vec4 p = modelMatrix * vec4(position, 1.0); vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`,
    fragmentShader: `uniform float K, C; varying vec3 vW; float L(float v){ float f = abs(fract(v - 0.5) - 0.5) / (fwidth(v) + 1e-4); return 1.0 - min(f, 1.0); }
      void main(){ float lon = vW.x / (K * C) + 6.0, lat = -vW.z / K + 47.0; float grid = max(L(lon / 5.0), L(lat / 5.0)) * 0.22 + max(L(lon), L(lat)) * 0.05;
        vec3 col = vec3(0.012, 0.025, 0.06) + vec3(0.35, 0.5, 0.9) * grid; float d = length(vW.xz - cameraPosition.xz); col *= exp(-d * 0.0012); gl_FragColor = vec4(col, 1.0); }` })));
  const fill = new THREE.MeshBasicMaterial({ color: 0x0b1630 }), edge = new THREE.LineBasicMaterial({ color: new THREE.Color(0xa9c2ff).multiplyScalar(1.35) }), halo = new THREE.LineBasicMaterial({ color: new THREE.Color(0x5f7fd0).multiplyScalar(.7) });
  for (const poly of LAND) { const pts = new THREE.CatmullRomCurve3(poly.map(([lon, lat]) => P(lon, lat)), true, "centripetal").getPoints(poly.length * 8), sh = new THREE.Shape(pts.map((p) => new THREE.Vector2(p.x, -p.z)));
    sc.add(new THREE.Mesh(new THREE.ShapeGeometry(sh).rotateX(-Math.PI / 2), fill)); const loop = (y, m) => sc.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts.map((p) => V(p.x, y, p.z))), m)); loop(.12, edge);
    const c = pts.reduce((a, p) => a.add(p), V(0, 0, 0)).multiplyScalar(1 / pts.length); for (const k of [.985, .97]) sc.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts.map((p) => p.clone().lerp(c, 1 - k).setY(.1))), halo)); }
  const towns = Object.values(CITY), spots = []; for (let i = 0; spots.length < lights && i < lights * 6; i++) { let lon, lat; if (hash(i, 31) < .45) { const [cx, cy] = towns[Math.floor(hash(i, 32) * towns.length)], r = Math.pow(hash(i, 33), 2) * 1.6, a = hash(i, 34) * TAU; lon = cx + Math.cos(a) * r / C; lat = cy + Math.sin(a) * r; } else { lon = -11 + hash(i, 35) * 42; lat = 35 + hash(i, 36) * 30; }
    if (inside(lon, lat)) spots.push([lon, lat, i]); }
  const pts = sprites(spots.length, .32, 0xffb36b, (i) => { const p = P(spots[i][0], spots[i][1], .3); return [p.x, p.y, p.z, hash(i, 37) * 10]; }); sc.add(pts);
  return { P, at, inside, lights: pts };
}

export function arc(a, b, h, n = 48) { const o = []; for (let i = 0; i <= n; i++) { const u = i / n, p = a.clone().lerp(b, u); p.y += Math.sin(u * Math.PI) * h; o.push(p); } return o; }

export function floor(sc, { step = 10, col = [.35, .5, .9], glow = .22, fog = .004, alpha = 1 } = {}) { // a dark endless floor ruled in faint light; under 1 alpha, a mirror shows through
  sc.add(new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2).translate(0, -.05, 0), new THREE.ShaderMaterial({ transparent: alpha < 1, depthWrite: alpha >= 1, uniforms: { S: { value: step }, C: { value: new THREE.Color(...col) }, G: { value: glow }, F: { value: fog }, A: { value: alpha } },
    vertexShader: `varying vec3 vW; void main(){ vec4 p = modelMatrix * vec4(position, 1.0); vW = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`,
    fragmentShader: `uniform float S, G, F, A; uniform vec3 C; varying vec3 vW; float L(float v){ float f = abs(fract(v - 0.5) - 0.5) / (fwidth(v) + 1e-4); return 1.0 - min(f, 1.0); }
      void main(){ float grid = max(L(vW.x / S), L(vW.z / S)) * G + max(L(vW.x / S * 5.0), L(vW.z / S * 5.0)) * G * 0.2; vec3 col = vec3(0.01, 0.02, 0.05) + C * grid;
        float far = exp(-length(vW.xz - cameraPosition.xz) * F); col *= far; gl_FragColor = vec4(col, clamp(mix(1.0, A, far) + grid, 0.0, 1.0)); }` })));
}

export function hull(geo, col = 0xa9c2ff, glow = 1.3, fill = 0x0b1630, alpha = 1) { // a solid traced by its glowing edges; .light(k) brightens the edges, .tint(c) recolours them
  const grp = new THREE.Group(), mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: fill, transparent: true })), lm = new THREE.LineBasicMaterial({ color: new THREE.Color(col).multiplyScalar(glow), transparent: true });
  grp.add(mesh, new THREE.LineSegments(new THREE.EdgesGeometry(geo, 20), lm)); const base = new THREE.Color(col);
  grp.light = (k, c = base) => { lm.color.copy(c).multiplyScalar(glow * k); lm.opacity = cl(k * 3); mesh.material.opacity = cl(k * 3) * alpha; grp.visible = k > .002; }; return grp;
}

export function big(s, x, y, px, col, k, wt = 900) { // large lit words over the frame
  if (k <= 0) return; g.save(); g.globalAlpha = cl(k * 1.5); g.textAlign = "center"; g.textBaseline = "alphabetic"; g.font = `${wt} ${px}px "Public Sans"`; g.shadowColor = col; g.shadowBlur = 24; g.fillStyle = col; g.fillText(s, x, y + (1 - out(cl(k))) * 24); g.restore();
}

export function band(y0, y1, k) { // a soft dark band behind words laid over a lit scene
  if (k <= 0) return; const b = g.createLinearGradient(0, y0, 0, y1); b.addColorStop(0, "rgba(0,0,0,0)"); b.addColorStop(.5, `rgba(0,0,0,${.72 * k})`); b.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = b; g.fillRect(0, y0, W, y1 - y0);
}

export function flows(sc, n, size, colour) { // glowing beads that run along arcs: add(a, b, h, count, on(t), rate) then run(t) each frame
  const pts = sprites(n, size, colour, (i) => [0, -999, 0, hash(i, 51) * 10]); sc.add(pts); const pos = pts.geometry.attributes.position, list = []; let used = 0;
  const add = (a, b, h, count, on, rate = .35) => { list.push({ a, b, h, i0: used, count, on, rate }); used += count; };
  const run = (t) => { pts.material.uniforms.time.value = t; for (const f of list) { const k = f.on(t); for (let j = 0; j < f.count; j++) { const i = f.i0 + j, u = (hash(i, 52) + t * f.rate) % 1, live = hash(i, 53) < k;
    if (!live) { pos.setXYZ(i, 0, -999, 0); continue; } const p = f.a.clone().lerp(f.b, u); p.y += Math.sin(u * Math.PI) * f.h; pos.setXYZ(i, p.x, p.y, p.z); } } pos.needsUpdate = true; };
  return { add, run, pts };
}

export function count(t, t0, t1, to, x, y, px, col, k = 1, pre = "$") { // a big number that runs up to its value
  if (k <= 0 || t < t0) return; big(pre + Math.round(to * out(seg(t, t0, t1))).toLocaleString("en-US"), x, y, px, col, k);
}

export function label(lines, { w = 2048, h = 1024, px = 300, font = '900 {px}px "Public Sans"', gap = .96, col = "#fff", foot = false } = {}) { // words drawn once onto a texture for planes in the world: centred, or standing on its foot
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); x.fillStyle = col; x.textAlign = "center"; x.textBaseline = "middle";
  const rows = lines.split("\n"); rows.forEach((r, i) => { let f = px; x.font = font.replace("{px}", f); while (x.measureText(r).width > w * .94) { f -= 8; x.font = font.replace("{px}", f); }
    x.fillText(r, w / 2, foot ? h - 4 - px * .36 - (rows.length - 1 - i) * px * gap : h / 2 + (i - (rows.length - 1) / 2) * px * gap); });
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; return tex;
}
