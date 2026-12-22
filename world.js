/* The Berkshire story as one small 3D town that grows as the voice speaks: it starts as an empty field with a dying mill, and every
business he buys rises out of the ground on its line (the insurer, See's, five more, the tank of float), until the camera pulls back
over a city that was not there at the start. Cars drive and stop for people, people walk, chimneys smoke, the train comes in, money
flies between places, and the $171 billion stands in the town as gold letters. People are real rigged models (CC0, looks/models).
A look changes only the dressing: palette, light, materials, outlines, weather, the camera's manner, or a room the town sits in. */
import { THREE, V, stage, meter, big, band, tag, label } from "./glk.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as SU from "three/addons/utils/SkeletonUtils.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const LABELS = ["BUY THE MILL", "TAKE THE CASH", "BUY INSURANCE", "SEE THE GAP", "INVEST THE FLOAT", "BUY CASH MACHINES", "REPEAT", "GROW THE FLOAT", "$171 BILLION", "A TRILLION"];
const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const smoothstep = (a, b, x) => { const u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u); };

export function world(ST) {
  const S = stage({ bg: ST.bg, fov: ST.fov ?? 40, exposure: ST.exposure, bloom: ST.bloom, fog: ST.fog, dof: ST.dof, ao: ST.ao, ink: ST.ink, sky: ST.sky2, warm: () => ST.warm }), { gl, sc, cam, proj, lens, occ } = S;
  gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; VIG = ST.vig;
  cam.near = ST.near ?? .1; cam.updateProjectionMatrix();
  const pm = new THREE.PMREMGenerator(gl); sc.environment = pm.fromScene(new RoomEnvironment(), .04).texture; sc.environmentIntensity = ST.env;
  const b0 = (id) => B(id).t0, b1 = (id) => B(id).t1, w = (id, n) => word(id, n);
  const SC = ST.scale ?? 1, root = new THREE.Group(); root.scale.setScalar(SC); if (ST.at) root.position.set(...ST.at); sc.add(root); root.updateMatrixWorld(true);
  const toW = (v) => root.localToWorld(v.clone());
  const P = ST.pal, mats = new Map(), NIGHT = ST.night ? 1 : 0;
  const TOON = ST.toon && (() => { const t = new THREE.DataTexture(new Uint8Array([70, 150, 255]), 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
  const M = (col, o = {}) => { const k = JSON.stringify([col, o]); if (!mats.has(k)) mats.set(k, TOON ? new THREE.MeshToonMaterial({ color: col, gradientMap: TOON, transparent: !!o.a, opacity: o.a ?? 1, depthWrite: !o.a })
    : new THREE.MeshStandardMaterial({ color: col, roughness: o.r ?? ST.rough, metalness: o.m ?? 0, flatShading: ST.flat, transparent: !!o.a, opacity: o.a ?? 1, depthWrite: !o.a })); return mats.get(k); };
  const mesh = (geo, mat, x = 0, y = 0, z = 0, parent = root) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, parent) => mesh(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, parent);
  const glowMat = (col) => new THREE.MeshStandardMaterial({ color: 0x111111, emissive: col, emissiveIntensity: 0, roughness: .6, flatShading: ST.flat });
  const signs = [], sign = (text, wd, ht, parent, x, y, z, { fg = P.signFg, bg = P.signBg, px = 160 } = {}) => {
    box(wd + .3, ht + .3, .2, M(bg), x, y - (ht + .3) / 2, z - .1, parent);
    const opt = { w: 1024, h: Math.round(1024 * ht / wd), px, col: fg }, tex = label(text, opt), mat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0, roughness: .7 });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(wd, ht), mat); m.position.set(x, y, z + .02); m.userData.noEdge = true; parent.add(m); signs.push([mat, text, opt]); return mat;
  };

  // the ground, its roads and lamps
  const [gw, gd, gx, gz] = ST.ground ?? [600, 600, 0, 0];
  const ground = mesh(new THREE.PlaneGeometry(gw, gd).rotateX(-Math.PI / 2), M(P.ground, { r: ST.groundRough ?? 1, m: ST.groundMetal ?? 0 }), gx, 0, gz); ground.castShadow = false; ground.userData.noEdge = true;
  const road = M(P.road, { r: ST.groundRough ?? .95 });
  for (const [x, z, wd, dp] of [[10, 15, 200, 7], [10, -24, 200, 7], [-31, -5, 6, 46], [21, -5, 6, 46]]) mesh(new THREE.BoxGeometry(wd, .04, dp), road, x, .02, z).castShadow = false;
  const bulbs = glowMat(P.lamp);
  for (let x = -68; x <= 98; x += 15) for (const z of [19, -28]) { if (z < 0 && x > -32 && x < -12 || z > 0 && [-38, 7, 37].includes(x)) continue; box(.12, 4.2, .12, M(P.metal, { m: .6, r: .4 }), x, 0, z); mesh(new THREE.SphereGeometry(.28, 12, 8), bulbs, x, 4.35, z).castShadow = false; }
  if (ST.trees) { const crown = M(P.leaf), trunk = M(P.wood); for (let i = 0; i < 160; i++) { const a = hash(i, 1) * TAU, r = 50 + hash(i, 2) * 110, x = Math.cos(a) * r * 1.4, z = Math.sin(a) * r - 10; if (x > -85 && x < 100 && z > -48 && z < 36) continue; if (Math.abs(x - gx) > gw / 2 - 3 || Math.abs(z - gz) > gd / 2 - 3) continue; const s = .8 + hash(i, 3) * .8; box(.3 * s, 1.6 * s, .3 * s, trunk, x, 0, z); mesh(ST.flat ? new THREE.IcosahedronGeometry(1.3 * s, 0) : new THREE.SphereGeometry(1.3 * s, 16, 12), crown, x, 2.4 * s, z); } }

  // windows that light as a building comes alive
  const windows = (parent, cols, rows, wd, x0, y0, dx, dy, z, ww = 1.1, wh = 1.7) => { const m = glowMat(P.window); for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) mesh(new THREE.BoxGeometry(ww, wh, .12), m, x0 + c * dx, y0 + r * dy + wh / 2, z, parent).castShadow = false; return m; };
  const place = (x, z, edge) => { const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.userData.edge = edge; root.add(grp); return grp; };
  const lights = [];
  const lamp = (parent, x, y, z, col, power, dist) => { const l = new THREE.PointLight(col, 0, dist * SC, 2); l.position.set(x, y, z); parent.add(l); lights.push(l); l.userData.power = power * SC * SC; return l; };
  const grows = [], grow = (grp, h, t0, d = 1.5) => grows.push([grp, h, t0, d]); // a business rises out of the ground on the line that buys it

  // the mill, 1965: long brick hall, saw-tooth roof, a stack, a sign, and a board of its falling profits
  const MILL = V(-42, 0, 0), mill = place(MILL.x, MILL.z, "red"), brick = M(P.brick);
  box(22, 7, 10, brick, 0, 0, 0, mill);
  for (let i = 0; i < 5; i++) { const sh = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(4.4, 0), new THREE.Vector2(4.4, 2.6)]); mesh(new THREE.ExtrudeGeometry(sh, { depth: 10, bevelEnabled: false }), M(P.roof), -11 + i * 4.4, 7, -5, mill); }
  mesh(new THREE.CylinderGeometry(.8, 1.1, 18, ST.flat ? 8 : 20), brick, 8, 9, -2.5, mill);
  const millWin = windows(mill, 8, 2, 22, -9.4, 1.1, 2.6, 2.8, 5.01);
  box(3.2, 4.2, .3, M(P.wood), 0, 0, 5.05, mill);
  const millSign = sign("BERKSHIRE\nHATHAWAY", 7, 1.9, mill, 0, 5.7, 5.1, { px: 190 });
  const board = place(-34.5, 9, "red"); board.rotation.y = -.35; box(.15, 2.2, .15, M(P.wood), -1.5, 0, 0, board); box(.15, 2.2, .15, M(P.wood), 1.5, 0, 0, board);
  const chartC = document.createElement("canvas"); chartC.width = 640; chartC.height = 420; const chart = new THREE.CanvasTexture(chartC); chart.colorSpace = THREE.SRGBColorSpace;
  const chartMat = new THREE.MeshStandardMaterial({ map: chart, emissive: 0xffffff, emissiveMap: chart, emissiveIntensity: NIGHT * .55, roughness: .8 });
  box(3.6, 2.4, .12, M(P.signBg), 0, 1.9, -.08, board); const chartM = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.23), chartMat); chartM.position.set(0, 3.1, 0); chartM.userData.noEdge = true; board.add(chartM);
  let chartK = -1; const drawChart = (k) => { k = Math.round(k * 60) / 60; if (k === chartK) return; chartK = k; const x = chartC.getContext("2d"); x.fillStyle = P.boardBg; x.fillRect(0, 0, 640, 420);
    x.fillStyle = P.boardInk; x.font = '900 54px "Public Sans"'; x.fillText("MILL PROFIT", 34, 72); x.strokeStyle = P.boardInk; x.globalAlpha = .4; x.lineWidth = 3; x.beginPath(); x.moveTo(40, 250); x.lineTo(610, 250); x.stroke(); x.globalAlpha = 1;
    x.font = '700 30px "Public Sans"'; x.fillText("0", 14, 260); const pts = [[50, 120], [140, 140], [230, 150], [320, 190], [410, 230], [500, 300], [600, 360]], n = Math.max(1, k * (pts.length - 1));
    x.strokeStyle = "#ff4b2b"; x.lineWidth = 12; x.lineJoin = x.lineCap = "round"; x.beginPath(); for (let i = 0; i <= n && i < pts.length; i++) i ? x.lineTo(...pts[i]) : x.moveTo(...pts[i]); const f = n % 1, i0 = Math.floor(n); if (f && i0 + 1 < pts.length) x.lineTo(lerp(pts[i0][0], pts[i0 + 1][0], f), lerp(pts[i0][1], pts[i0 + 1][1], f)); x.stroke(); chart.needsUpdate = true; };
  drawChart(0); lamp(mill, 0, 6, 9, P.warm, 60, 26);

  // the insurer, 1967: columns, a pediment, and a counter on the street where customers pay
  const INS = V(40, 0, 0), ins = place(INS.x, INS.z), stone = M(P.stone);
  box(15, .5, 11, stone, 0, 0, .6, ins); box(14, .5, 10, stone, 0, .5, .4, ins); box(13, 8, 8, stone, 0, 1, -.6, ins);
  for (let i = 0; i < 6; i++) mesh(new THREE.CylinderGeometry(.42, .48, 7, ST.flat ? 8 : 20), stone, -5.5 + i * 2.2, 4.5, 4.4, ins);
  box(14, .7, 2, stone, 0, 8, 4.2, ins);
  const ped = new THREE.Shape([new THREE.Vector2(-7.2, 0), new THREE.Vector2(7.2, 0), new THREE.Vector2(0, 2.4)]); mesh(new THREE.ExtrudeGeometry(ped, { depth: 9, bevelEnabled: false }), stone, 0, 8.7, -4.4, ins);
  const insWin = windows(ins, 4, 2, 13, -4.5, 2.2, 3, 2.9, 3.41, 1.3, 2);
  const insSign = sign("INSURANCE", 6.4, 1.1, ins, 0, 8.3, 5.25, { px: 170 });
  box(3.4, 1.1, 1, M(P.wood), 0, 0, 9, ins); box(3.6, .1, 1.2, M(P.stone), 0, 1.1, 9, ins);
  lamp(ins, 0, 7, 11, P.warm, 70, 28);

  // See's Candies, 1972: a sweet shop with a striped awning and a window of boxes
  const SEES = V(-22, 0, -34), sees = place(SEES.x, SEES.z);
  box(11, 6.5, 7, M(P.shop), 0, 0, 0, sees); box(11.6, .6, 7.6, M(P.trim), 0, 6.5, 0, sees);
  for (let i = 0; i < 9; i++) { const s = mesh(new THREE.BoxGeometry(1.22, .12, 2.2), M(i % 2 ? P.awningB : P.awningA), -4.9 + i * 1.22, 4.55, 4.4, sees); s.rotation.x = .38; }
  const seesWin = glowMat(P.window); box(7.2, 2.6, .1, seesWin, -1.2, 1.1, 3.52, sees).castShadow = false;
  const candy = new THREE.InstancedMesh(new THREE.BoxGeometry(.42, .16, .3), new THREE.MeshStandardMaterial({ roughness: .5, flatShading: ST.flat }), 48); candy.castShadow = true;
  { const m4 = new THREE.Matrix4(), c = new THREE.Color(); for (let i = 0; i < 48; i++) { const col = i % 12, row = Math.floor(i / 12); m4.makeTranslation(-4.2 + col * .58, 1.35 + row * .55, 3.8); candy.setMatrixAt(i, m4); candy.setColorAt(i, c.set(P.candy[(i * 7 + row) % P.candy.length])); } } sees.add(candy);
  for (let r = 0; r < 4; r++) box(7, .05, .5, M(P.trim), -1.2, 1.24 + r * .55, 3.75, sees);
  box(2, 3.4, .2, M(P.trim), 3.9, 0, 3.55, sees);
  const seesSign = sign("SEE'S CANDIES", 8.6, 1.3, sees, 0, 5.75, 3.62, { px: 150 });
  lamp(sees, 0, 5, 8, P.warm, 50, 22);

  // the next businesses, along the back street
  const BIZ = [0, 1, 2, 3, 4].map((i) => V(16 + i * 13, 0, -34)), biz = BIZ.map((p) => place(p.x, p.z)), bizWin = [], bizSign = [];
  const loco = new THREE.Group();
  { const [a, b, c, d, e] = biz;
    box(10, 4, 6, M(P.brick), 0, 0, 0, a); box(10.6, .5, 6.6, M(P.roof), 0, 4, 0, a); bizWin.push(windows(a, 4, 1, 10, -3.6, 1.3, 2.4, 0, 3.01)); bizSign.push(sign("RAILROAD", 6, 1, a, 0, 3.4, 3.1));
    for (const x of [-6, 6]) box(16, .12, .14, M(P.metal, { m: .7, r: .35 }), 0, 0, 6.2 + (x > 0 ? .9 : 0), a);
    loco.position.set(-1, .25, 6.6); a.add(loco); mesh(new THREE.CylinderGeometry(.75, .75, 4.6, ST.flat ? 10 : 20).rotateZ(Math.PI / 2), M(P.loco, { m: .3, r: .5 }), 0, 1.2, 0, loco); box(1.8, 2.4, 1.7, M(P.loco, { m: .3, r: .5 }), 2.6, .2, 0, loco); mesh(new THREE.CylinderGeometry(.25, .32, 1, 12), M(P.metal, { m: .6, r: .4 }), -1.6, 2.3, 0, loco);
    for (let i = 0; i < 4; i++) for (const s of [-.85, .85]) mesh(new THREE.CylinderGeometry(.45, .45, .14, 16).rotateX(Math.PI / 2), M(P.metal, { m: .6, r: .4 }), -1.6 + i * 1.3, .45, s, loco);
    box(8, 7, 7, M(P.stone), 0, 0, 0, b); for (const x of [-2.5, 0, 2.5]) mesh(new THREE.CylinderGeometry(.45, .6, 9, 14), M(P.brick), x, 11, -1.5, b); bizWin.push(windows(b, 3, 2, 8, -2.4, 1.2, 2.4, 2.8, 3.51)); bizSign.push(sign("POWER", 4.6, 1, b, 0, 6.4, 3.6));
    box(11, 5, 8, M(P.store), 0, 0, 0, c); bizWin.push(windows(c, 4, 1, 11, -4, 1, 2.7, 0, 4.01, 1.9, 2.6)); bizSign.push(sign("FURNITURE", 7.4, 1.2, c, 0, 4.3, 4.1));
    box(6, 6, 6, M(P.dark), 0, 0, 0, d); box(6.4, .4, 6.4, M(P.gold, { m: .9, r: .3 }), 0, 6, 0, d); bizWin.push(windows(d, 2, 1, 6, -1.4, 1.2, 2.8, 0, 3.01, 1.6, 2.6)); bizSign.push(sign("JEWELRY", 4.6, .9, d, 0, 4.9, 3.1, { fg: P.goldCss }));
    for (let f = 0; f < 6; f++) box(7.4 - f * .2, 2.8, 7.4 - f * .2, M(P.glassy, { m: .4, r: .25 }), 0, f * 2.9, 0, e); bizWin.push(windows(e, 3, 6, 7, -2.2, .8, 2.2, 2.9, 3.71, 1.4, 1.6)); bizSign.push(sign("CAR INSURANCE", 6.6, 1, e, 0, 18.4, 3.6, { px: 140 }));
    biz.forEach((p) => lamp(p, 0, 5, 8, P.warm, 40, 20)); }

  // more insurers, far left and far right
  const INS2 = [V(-66, 0, -30), V(84, 0, -28)], ins2 = INS2.map((p) => place(p.x, p.z)), ins2Win = [];
  ins2.forEach((g2) => { for (let f = 0; f < 7; f++) box(8, 2.8, 8, stone, 0, f * 2.9, 0, g2); ins2Win.push(windows(g2, 3, 7, 8, -2.5, .8, 2.5, 2.9, 4.01, 1.5, 1.6)); sign("INSURANCE", 6.4, 1.1, g2, 0, 21.4, 4.1); lamp(g2, 0, 6, 9, P.warm, 50, 24); });

  // his desk at the centre of town, the jar of float on it, and behind it the tank the float becomes
  const HOME = V(0, 0, 7), home = place(HOME.x, HOME.z, "gold"), wood = M(P.wood);
  box(2.4, .08, 1.1, wood, 0, .74, 0, home); for (const [x, z] of [[-1.1, -.45], [1.1, -.45], [-1.1, .45], [1.1, .45]]) box(.08, .74, .08, wood, x, 0, z, home);
  box(.6, .06, .55, wood, 0, .45, -.9, home); box(.6, .7, .06, wood, 0, .45, -1.17, home); for (const [x, z] of [[-.27, -.65], [.27, -.65], [-.27, -1.15], [.27, -1.15]]) box(.05, .45, .05, wood, x, 0, z, home);
  const deskLamp = lamp(home, -.8, 1.6, .3, P.warm, 14, 6); box(.08, .5, .08, M(P.metal, { m: .6, r: .4 }), -.9, .78, -.2, home); mesh(new THREE.ConeGeometry(.22, .24, 16, 1, true), M(P.metal, { m: .6, r: .4 }), -.9, 1.36, -.2, home);
  const glassM = new THREE.MeshStandardMaterial({ color: P.glass, roughness: .05, metalness: .1, transparent: true, opacity: .22, depthWrite: false, side: THREE.DoubleSide });
  const goldM = new THREE.MeshStandardMaterial({ color: P.gold, metalness: .85, roughness: .32, emissive: P.gold, emissiveIntensity: ST.goldGlow, flatShading: ST.flat });
  const jar = new THREE.Group(); jar.position.set(.55, .78, .05); home.add(jar);
  const jarGlass = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .62, 32, 1, true), glassM); jarGlass.position.y = .31; jar.add(jarGlass);
  mesh(new THREE.CylinderGeometry(.32, .32, .06, 32), M(P.metal, { m: .7, r: .3 }), 0, .62, 0, jar);
  const jarFill = mesh(new THREE.CylinderGeometry(.28, .28, 1, 32), goldM, 0, 0, 0, jar);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.42, .025, 8, 48).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xff4b2b).multiplyScalar(2.2) })); ring.position.y = .02; jar.add(ring);
  const pile = new THREE.InstancedMesh(new THREE.CylinderGeometry(.09, .09, .02, 20), goldM, 120); pile.castShadow = true; home.add(pile);
  const TANK = V(0, 0, -4), tank = place(TANK.x, TANK.z, "gold"), TR = 4.6, TH = 16;
  const tankGlass = new THREE.Mesh(new THREE.CylinderGeometry(TR, TR, TH, 64, 1, true), glassM); tankGlass.position.y = TH / 2; tankGlass.userData.noEdge = true; tank.add(tankGlass);
  for (let i = 0; i <= 4; i++) mesh(new THREE.TorusGeometry(TR + .06, .09, 8, 64).rotateX(Math.PI / 2), M(P.metal, { m: .8, r: .3 }), 0, i * TH / 4, 0, tank);
  for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; box(.18, TH, .18, M(P.metal, { m: .8, r: .3 }), Math.cos(a) * (TR + .05), 0, Math.sin(a) * (TR + .05), tank); }
  const tankFill = mesh(new THREE.CylinderGeometry(TR - .1, TR - .1, 1, 64), goldM, 0, 0, 0, tank);
  const tankLight = new THREE.PointLight(P.goldHex, 0, 40 * SC, 2); tankLight.position.set(0, 6, 7); tank.add(tankLight);
  const surf = new THREE.InstancedMesh(new THREE.CylinderGeometry(.22, .22, .05, 20), goldM, 160); tank.add(surf);
  { const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); for (let i = 0; i < 160; i++) { const a = hash(i, 9) * TAU, r = Math.sqrt(hash(i, 10)) * (TR - .4); e.set((hash(i, 11) - .5) * .9, 0, (hash(i, 12) - .5) * .9); m4.compose(V(Math.cos(a) * r, 0, Math.sin(a) * r), q.setFromEuler(e), V(1, 1, 1)); surf.setMatrixAt(i, m4); } }
  const tankSign = sign("FLOAT", 4.2, 1.2, tank, 0, TH + 1.6, 0, { px: 230, fg: "#ff4b2b" }); tankSign.side = THREE.DoubleSide;

  // the $171 billion as gold letters standing in front of the tank, counting up
  const numC = document.createElement("canvas"); numC.width = 2048; numC.height = 512; const numT = new THREE.CanvasTexture(numC); numT.colorSpace = THREE.SRGBColorSpace;
  let numV = -1; const drawNum = (v) => { if (v === numV) return; numV = v; const x = numC.getContext("2d"); x.clearRect(0, 0, 2048, 512); x.font = '900 330px "Public Sans"'; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = "#fff"; x.fillText(`$${v} BILLION`, 1024, 270); numT.needsUpdate = true; };
  const NUM = place(TANK.x - 1.6, 2.4, "gold"), numFront = new THREE.MeshStandardMaterial({ color: P.gold, map: numT, alphaTest: .5, metalness: .7, roughness: .3, emissive: P.gold, emissiveMap: numT, emissiveIntensity: ST.goldGlow * 1.4, side: THREE.DoubleSide });
  const numBack = new THREE.MeshStandardMaterial({ color: new THREE.Color(P.gold).multiplyScalar(.45), map: numT, alphaTest: .5, metalness: .6, roughness: .45, side: THREE.DoubleSide });
  for (let i = 0; i < 9; i++) { const m = mesh(new THREE.PlaneGeometry(8.8, 2.2), i ? numBack : numFront, 0, 1.1, -i * .04, NUM); m.userData.noEdge = true; }

  // money in the air: gold coins flying along arcs between places
  const COINS = 1600, coins = new THREE.InstancedMesh(new THREE.CylinderGeometry(.2, .2, .045, 20).rotateX(Math.PI / 2), goldM, COINS); coins.frustumCulled = false; root.add(coins);
  const streams = []; let used = 0;
  const stream = (a, b, h, n, on, rate = .45, size = 1) => { streams.push({ a, b, h, n, on, rate, size, i0: used }); used += n; };
  const runCoins = (t) => { const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(1, 1, 1), p = V(0, 0, 0); let k = 0;
    for (const f of streams) { const on = f.on(t), a = typeof f.a === "function" ? f.a(t) : f.a, b = typeof f.b === "function" ? f.b(t) : f.b;
      for (let j = 0; j < f.n; j++, k++) { const i = f.i0 + j; if (on <= 0 || hash(i, 53) > on) { m4.makeScale(0, 0, 0); coins.setMatrixAt(k, m4); continue; }
        const u = (hash(i, 52) + t * f.rate) % 1; p.lerpVectors(a, b, u); p.y += Math.sin(u * Math.PI) * f.h + (hash(i, 54) - .5) * .5 * f.size; p.x += (hash(i, 55) - .5) * .6 * f.size; p.z += (hash(i, 56) - .5) * .6 * f.size;
        e.set(t * 5 + i, t * 3 + i * .7, 0); s.setScalar(f.size); m4.compose(p, q.setFromEuler(e), s); coins.setMatrixAt(k, m4); } }
    for (; k < COINS; k++) { m4.makeScale(0, 0, 0); coins.setMatrixAt(k, m4); } coins.instanceMatrix.needsUpdate = true; };

  // smoke from chimneys: soft puffs that rise, drift and fade
  const PUFFS = 220, puffs = new THREE.InstancedMesh(new THREE.SphereGeometry(1, ST.flat ? 6 : 12, ST.flat ? 4 : 8), new THREE.MeshStandardMaterial({ color: ST.smoke ?? 0x8d8d8d, roughness: 1, transparent: true, opacity: ST.smokeA ?? .5, depthWrite: false, flatShading: ST.flat }), PUFFS);
  puffs.frustumCulled = false; puffs.userData.noEdge = true; root.add(puffs); const chimneys = []; let puffUsed = 0;
  const chimney = (at, rate, n = 40, size = 1) => { chimneys.push({ at, rate, n, size, i0: puffUsed }); puffUsed += n; };
  const runPuffs = (t) => { const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), p = V(0, 0, 0), s = V(1, 1, 1); let k = 0;
    for (const c of chimneys) { const at = c.at(t); for (let j = 0; j < c.n; j++, k++) { const i = c.i0 + j, life = 5, age = (t / life + hash(i, 71)) % 1, born = t - age * life;
      if (c.rate(born) <= hash(i, 72)) { m4.makeScale(0, 0, 0); puffs.setMatrixAt(k, m4); continue; }
      p.set(at.x + age * life * 1.1 + (hash(i, 73) - .5) * 1.2, at.y + age * life * 1.5, at.z + age * life * .35 + (hash(i, 74) - .5) * 1.2);
      s.setScalar(c.size * (.45 + age * 2.1) * (1 - smoothstep(.72, 1, age))); m4.compose(p, q, s); puffs.setMatrixAt(k, m4); } }
    for (; k < PUFFS; k++) { m4.makeScale(0, 0, 0); puffs.setMatrixAt(k, m4); } puffs.instanceMatrix.needsUpdate = true; };

  // traffic on the two long streets; cars stop for people crossing, and queue behind each other
  const LANES = [[13.6, 1], [16.4, -1], [-25.6, 1], [-22.4, -1]], PER = 4, NCAR = LANES.length * PER, X0 = -95, LEN = 210, FPS = 30; let NF = 0, carPath = null;
  const stops = []; // [street z, x from, x to, t from, t to]: a stretch of road cars must not enter while someone is on it
  const simCars = () => { NF = Math.ceil((B("z").t1 + 4) * FPS) + 2; carPath = new Float32Array(NCAR * NF); for (let L = 0; L < LANES.length; L++) { const [z, dir] = LANES[L], s = [], vmax = [];
    for (let j = 0; j < PER; j++) { s.push(j * LEN / PER + hash(L * 9 + j, 81) * 20); vmax.push(7 + hash(L * 9 + j, 82) * 4); }
    const v = vmax.slice(), X = (sv) => dir > 0 ? X0 + ((sv % LEN) + LEN) % LEN : X0 + LEN - ((sv % LEN) + LEN) % LEN;
    for (let f = 0; f < NF; f++) { const t = f / FPS;
      for (let j = 0; j < PER; j++) carPath[(L * PER + j) * NF + f] = X(s[j]);
      const order = [...s.keys()].sort((a, b) => s[a] - s[b]);
      for (let oi = 0; oi < PER; oi++) { const j = order[oi], lead = order[(oi + 1) % PER]; let room = (s[lead] - s[j] + (oi === PER - 1 ? LEN : 0)) - 5.5;
        for (const [zb, xa, xb, ta, tb] of stops) { if (Math.abs(z - zb) > 4 || t < ta - 1 || t > tb) continue; const front = X(s[j]) + dir * 2, edge = dir > 0 ? xa : xb, d = (edge - front) * dir; if (d > -1 && d < room) room = Math.max(0, d - 1); }
        const want = Math.min(vmax[j], Math.max(0, room) * 1.6); v[j] += cl(want - v[j], -14 / FPS, 6 / FPS); s[j] += Math.max(0, v[j]) / FPS; } } } };
  const carGeo = [[new THREE.BoxGeometry(3.8, .7, 1.7), 0, .62, 0], [new THREE.BoxGeometry(2.1, .62, 1.5), -.2, 1.28, 0]], wheelGeo = new THREE.CylinderGeometry(.36, .36, .26, ST.flat ? 8 : 16).rotateX(Math.PI / 2);
  const carBody = carGeo.map(([g2]) => { const m = new THREE.InstancedMesh(g2, M(0xffffff, { r: .45, m: .2 }), NCAR); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; root.add(m); return m; });
  const wheels = new THREE.InstancedMesh(wheelGeo, M(0x111214, { r: .8 }), NCAR * 4); wheels.frustumCulled = false; root.add(wheels);
  const headM = new THREE.MeshStandardMaterial({ color: 0x222222, emissive: 0xfff1d6, emissiveIntensity: NIGHT * 3 + .2 }), tailM = new THREE.MeshStandardMaterial({ color: 0x331010, emissive: 0xff2a1a, emissiveIntensity: NIGHT * 2.5 + .2 });
  const heads = new THREE.InstancedMesh(new THREE.BoxGeometry(.08, .2, .38), headM, NCAR * 2), tails = new THREE.InstancedMesh(new THREE.BoxGeometry(.08, .18, .34), tailM, NCAR * 2);
  for (const m of [heads, tails]) { m.frustumCulled = false; m.userData.noEdge = true; root.add(m); }
  { const c = new THREE.Color(), cols = P.cars ?? ["#c8321e", "#e9e2d4", "#2f3a44", "#8b877e", "#1e2a33", "#6f8fa8"]; for (let i = 0; i < NCAR; i++) { c.set(cols[(i * 5 + 2) % cols.length]); carBody[0].setColorAt(i, c); carBody[1].setColorAt(i, c.multiplyScalar(.75)); } }
  const runCars = (t) => { const f = cl(Math.round(t * FPS), 0, NF - 1), base = new THREE.Matrix4(), m4 = new THREE.Matrix4(), off = new THREE.Matrix4(), spin = new THREE.Matrix4();
    for (let i = 0; i < NCAR; i++) { const [z, dir] = LANES[Math.floor(i / PER)], x = carPath[i * NF + f], roll = (x * dir) / .36;
      base.makeRotationY(dir > 0 ? 0 : Math.PI).setPosition(x, 0, z);
      carGeo.forEach(([, ox, oy, oz], k) => carBody[k].setMatrixAt(i, m4.multiplyMatrices(base, off.makeTranslation(ox, oy, oz))));
      [[-1.25, -.82], [1.25, -.82], [-1.25, .82], [1.25, .82]].forEach(([wx, wz], k) => wheels.setMatrixAt(i * 4 + k, m4.multiplyMatrices(base, off.makeTranslation(wx, .36, wz).multiply(spin.makeRotationZ(-roll)))));
      [-.5, .5].forEach((hz, k) => { heads.setMatrixAt(i * 2 + k, m4.multiplyMatrices(base, off.makeTranslation(1.91, .7, hz))); tails.setMatrixAt(i * 2 + k, m4.multiplyMatrices(base, off.makeTranslation(-1.91, .72, hz))); }); }
    for (const m of [...carBody, wheels, heads, tails]) m.instanceMatrix.needsUpdate = true; };

  // people
  const people = [], loader = new GLTFLoader(), base = (u) => new Promise((ok, no) => loader.load(u, ok, undefined, no));
  const CLIPS = ST.people === "men" ? { walk: "Man_Walk", idle: "Man_Idle", talk: "Man_Idle", sit: "Man_Sitting", stand: "Man_Standing", reach: "Man_Clapping", act: "Man_Clapping" }
    : { walk: "Walk_Formal_Loop", idle: "Idle_Loop", talk: "Idle_Talking_Loop", sit: "Sitting_Talking_Loop", stand: "Sitting_Exit", reach: "PickUp_Table", act: "Interact" };
  const person = (src, hero, parent = root) => { const o = SU.clone(src.scene), mx = new THREE.AnimationMixer(o), acts = {}; for (const [k, n] of Object.entries(CLIPS)) acts[k] = mx.clipAction(src.animations.find((a) => a.name === n));
    o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.userData.noEdge = true; if (ST.dress) m.material = ST.dress(m, hero); } });
    if (src.scale) o.scale.setScalar(src.scale); parent.add(o); let cur = null;
    const p = { o, len: (name) => acts[name].getClip().duration,
      pose(name, t, x, z, ry, once = false) { if (cur !== name) { mx.stopAllAction(); acts[name].play(); cur = name; } const d = acts[name].getClip().duration; acts[name].time = once ? cl(t, 0, d - .001) : ((t % d) + d) % d; mx.update(0); o.position.set(x, o.position.y, z); o.rotation.y = ry; o.visible = true; },
      hide() { o.visible = false; } };
    people.push(p); return p; };
  let BUF, BUFS, CLERK, SHOPPER; const CUST = [], WALK = [], PAIRS = [];
  const api = { THREE, V, sc, root, cam, S, ST, toW, person, M, mesh, box, b0, b1, w, LABELS, hash };
  const ready = (async () => {
    await document.fonts.load('900 100px "Public Sans"'); for (const [mat, text, opt] of signs) { mat.map.dispose(); mat.map = mat.emissiveMap = label(text, opt); } chartK = -1; numV = -1;
    const files = ST.people === "men" ? ["man_suit", "man_shirt", "man_casual", "man_sleeve"] : ["figure"];
    const src = await Promise.all(files.map((f) => base(`models/${f}.glb`)));
    for (const s of src) { if (ST.people === "men") { const bb = new THREE.Box3().setFromObject(s.scene); s.scale = 1.8 / (bb.max.y - bb.min.y); } }
    const hero = src[0], other = (i) => src[(i % (src.length - 1 || 1)) + (src.length > 1 ? 1 : 0)];
    BUF = person(hero, true); BUFS = person(hero, true); CLERK = person(other(0), false); SHOPPER = person(other(1), false);
    for (let i = 0; i < 6; i++) CUST.push(person(other(i + 2), false));
    for (let i = 0; i < 6; i++) WALK.push(person(other(i + 3), false));
    for (let i = 0; i < 4; i++) PAIRS.push(person(other(i + 1), false));
    api.hero = hero; api.other = other; await ST.cast?.(api);
  })();
  ST.setup?.(api);

  // what each place is doing at time t
  const flashOn = (t) => seg(t, w("h", 7) - .1, w("h", 7) + .5) * (1 - seg(t, b1("h") - .05, b0("m1") + .25));
  let flash = 0; const on = (t, t0, d = .7) => Math.max(flash, seg(t, t0, t0 + d)), span = (t, a, z, d = .4) => Math.max(flash, seg(t, a, a + d) * (1 - seg(t, z, z + d)));
  const bizAt = (i) => i ? w("m7", 6) + (i - 1) * .35 : w("m7", 2);
  const BIZ_T = (i) => bizAt(i) - .9, INS2_T = (j) => w("m8", j * 2) - 1; let INS_T, SEES_T, WALK_X, planned = false;
  const plan = () => { // what needs the clip's timings, which arrive just before the first frame
    planned = true; INS_T = w("m3", 4) + .3; SEES_T = b0("m6") + .3;
    grow(ins, 13, INS_T, 1.6); grow(sees, 8, SEES_T, 1.4); biz.forEach((g2, i) => grow(g2, i === 4 ? 19 : 12, BIZ_T(i), 1.2)); ins2.forEach((g2, j) => grow(g2, 22, INS2_T(j), 1.3));
    stops.push([15, -45, -37.5, 0, b1("m1") + .3], [15, 29, 52, b0("m3") + 1, b1("m4") + 1.4], [-24, -25, -14, b0("m6") - .4, w("m6", 8) + 1.2]); simCars();
    WALK_X = WALK_Z.map((_, i) => { const dir = i % 2 ? -1 : 1; let x0 = -90 + hash(i, 91) * 200; // keep the walkers clear of the See's shopper crossing
      for (let tries = 0; tries < 6; tries++) { let bad = false; for (let s = b0("m6") - 1; s < w("m6", 8) + 1.5; s += .25) { const x = -90 + (((x0 + dir * 1.3 * s + 90) % 200) + 200) % 200; if (Math.abs(x + 19.5) < 4.5) bad = true; } if (!bad) break; x0 += 37; } return x0; }); };
  stream(HOME.clone().setY(1.2), MILL.clone().add(V(0, 4, 5)), 8, 70, (t) => span(t, b1("m1") - .8, w("m2", 3), .5) * (flash ? 0 : 1), .55);
  stream(MILL.clone().add(V(0, 4, 5)), HOME.clone().add(V(.2, 1, 0)), 8, 90, (t) => span(t, w("m2", 6), b0("m3") + 1.2) * (flash ? 0 : 1), .5);
  stream(HOME.clone().setY(1.2), INS.clone().add(V(0, 5, 6)), 9, 110, (t) => span(t, w("m3", 4) - .3, w("m3", 13)) * (flash ? 0 : 1), .5);
  for (let i = 0; i < 6; i++) stream(() => CUST[i].o.position.clone().setY(1.3), INS.clone().add(V(0, 1.3, 9)), 1.2, 6, (t) => on(t, b0("m4") + .6 + i * .45, .2) * (1 - seg(t, b1("m4") + .5, b1("m4") + 1)) * (flash ? 0 : 1), .9, .8);
  stream(INS.clone().add(V(0, 6, 6)), HOME.clone().add(V(.55, 1.5, 0)), 10, 140, (t) => on(t, w("m5", 3) - .3), .42);
  stream(HOME.clone().setY(1.2), SEES.clone().add(V(0, 4, 5)), 9, 90, (t) => span(t, w("m6", 2), w("m6", 6)), .5);
  stream(SEES.clone().add(V(0, 4, 5)), HOME.clone().add(V(.55, 1.5, 0)), 10, 110, (t) => on(t, w("m6", 13) - .2), .45);
  BIZ.forEach((p, i) => { stream(HOME.clone().setY(1.2), p.clone().add(V(0, 4, 5)), 10, 40, (t) => span(t, bizAt(i) - .3, bizAt(i) + .9), .7); stream(p.clone().add(V(0, 4, 5)), TANK.clone().setY(10), 12, 60, (t) => on(t, bizAt(i) + .9), .4); });
  INS2.forEach((p, j) => stream(p.clone().add(V(0, 10, 5)), TANK.clone().setY(12), 16, 110, (t) => on(t, w("m8", j * 2), .6), .4));
  chimney(() => MILL.clone().add(V(8, 18.3, -2.5)), (t) => flash ? .35 : (1 - seg(t, w("m2", 4), w("m2", 8))) * .9, 46, 1.2);
  for (const x of [-2.5, 0, 2.5]) chimney(() => BIZ[1].clone().add(V(x, 15.6, -1.5)), (t) => flash ? .6 : seg(t, BIZ_T(1) + 1.2, BIZ_T(1) + 2) * .7, 30, .8);
  chimney(() => BIZ[0].clone().add(V(loco.position.x - 1.6, 3.1, 6.6)), (t) => flash ? .5 : seg(t, BIZ_T(0) + 1.1, BIZ_T(0) + 1.5) * .8, 30, .55);
  const WALK_Z = [-19, -19.6, -18.6, -19.3, -18.9, -19.8];
  const walkX = (i, t) => { const dir = i % 2 ? -1 : 1; return [-90 + (((WALK_X[i] + dir * 1.3 * t + 90) % 200) + 200) % 200, dir]; };

  // the camera: a new picture for every line; each move glides, never cuts. Keys are in town coordinates unless marked room
  let KEYS = null; const K = (t, p, q, d = 1, room = false) => [t, p, q, d, room];
  const keys = () => KEYS || (KEYS = (ST.keys ?? ((k) => k))([
    K(0, V(-40.6, 1.9, 28), V(-42, 4.6, 4)), K(w("h", 7) - .15, V(150, 70, 14), V(5, 0, -12), 1.7), K(b0("m1") - .3, V(-36.5, 2.4, 24), V(-41.5, 3.4, 10), 1.5),
    K(w("m1", 7), V(-42, 10, 68), V(-42, 6, 5)), K(w("m1", 10), V(-39.5, 3.6, 22.8), V(-34.5, 3.4, 9)),
    K(b0("m2"), V(-30, 8, 34), V(-38, 4, 5)), K(w("m2", 6), V(-14, 9, 26), V(-20, 4, 5)), K(w("m2", 9), V(1.5, 2.4, 15.3), V(.1, 1.3, 7), 1.1),
    K(w("m3", 4), V(18, 8, 40), V(26, 5, 4), 1.2), K(w("m3", 7), V(40, 8, 53), V(40, 6, 4), 1.3),
    K(b0("m4"), V(52, 4, 30), V(40, 1.6, 13)), K(w("m4", 4), V(36, 3, 22), V(40, 2.6, 8)),
    K(w("m5", 3), V(2.2, 1.9, 11.5), V(.45, 1.15, 7), 1.1), K(w("m5", 8), V(1.3, 1.5, 9.4), V(.55, 1.15, 7.05), 1), K(w("m5", 12), V(-3.5, 2.6, 13), V(0, 1.2, 7)),
    K(b0("m6"), V(-16, 4, -2), V(-22, 3.5, -31)), K(w("m6", 4), V(-21.5, 2.2, -15.5), V(-23.2, 2.3, -30.5), 1.1), K(w("m6", 13), V(-4, 12, 18), V(-12, 3, -14), 1.3),
    K(b0("m7"), V(10, 4, -14), V(16, 3, -34)), K(w("m7", 6), V(33, 7, -8), V(44, 4, -34), 1), K(w("m7", 8), V(58, 6, -12), V(68, 8, -34), 1),
    K(b0("m8"), V(78, 8, 12), V(84, 10, -28)), K(w("m8", 2), V(10, 12, 34), V(0, 7, -4), 1.5), K(w("m8", 8), V(6, 5, 24), V(0, 7.5, -4)),
    K(b0("m9"), V(7, 1, 16), V(0, 7, -4), 1.4), K(w("m9", 7), V(10, 3, 26), V(0, 7.5, -4), 2),
    K(b0("m10"), V(150, 70, 20), V(5, 0, -12), 2.2),
    K(b0("z"), V(-120, 50, 60), V(5, 2, -12), 2.2), K(w("z", 7), V(10, 6, 28), V(0, 7, -3), 2.2)], { K, V, w, b0, b1 }));
  const kp = (k) => k[4] ? [k[1], k[2]] : [toW(k[1]), toW(k[2])];
  const rig = (t) => { const ks = keys(); let i = ks.findLastIndex((k) => t >= k[0]); if (i < 0) i = 0;
    const [t0, , , d] = ks[i], [p, q] = kp(ks[i]), [p0, q0] = kp(ks[Math.max(0, i - 1)]), u = i ? io(seg(t, t0, t0 + d)) : 1, far = p0.distanceTo(p);
    const at = new THREE.Vector3().lerpVectors(q0, q, u); let pos;
    if (ST.iso) { const dir = V(...ST.iso.dir).normalize(), D = (a, b) => cl(a.distanceTo(b) * ST.iso.k, ST.iso.min * SC, 320 * SC); pos = at.clone().addScaledVector(dir, lerp(D(p0, q0), D(p, q), u)); }
    else { pos = new THREE.Vector3().lerpVectors(p0, p, u); pos.y += Math.sin(u * Math.PI) * Math.min(18 * SC, far * .18); }
    pos.lerp(at, .1 * seg(t, t0 + d, t0 + d + 6)); cam.position.copy(pos); cam.lookAt(at); return { pos, at }; };

  const sun = new THREE.DirectionalLight(ST.sun[0], ST.sun[1]); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03 * SC; sc.add(sun, sun.target);
  sc.add(new THREE.HemisphereLight(ST.sky[0], ST.sky[1], ST.sky[2]));

  // lines that light up (the glowing-lines look): every edge of every building drawn as a line
  if (ST.edges) { const lm = { def: new THREE.LineBasicMaterial({ color: new THREE.Color(ST.edges.col).multiplyScalar(ST.edges.k) }), gold: new THREE.LineBasicMaterial({ color: new THREE.Color(P.gold).multiplyScalar(ST.edges.k * 1.2) }), red: new THREE.LineBasicMaterial({ color: new THREE.Color(0xff4b2b).multiplyScalar(ST.edges.k * 1.3) }) };
    const all = []; root.traverse((m) => { if (m.isMesh && !m.isInstancedMesh && !m.isSkinnedMesh && !m.userData.noEdge) all.push(m); });
    for (const m of all) { let g2 = m, e = null; while (g2 && !e) { e = g2.userData?.edge; g2 = g2.parent; } m.add(new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 25), lm[e ?? "def"])); } }

  scene = (t) => {
    if (!planned) plan();
    flash = flashOn(t);
    const { pos, at } = rig(t), dist = pos.distanceTo(at);
    sun.position.copy(at).add(V(...ST.sunDir).multiplyScalar(60 * SC)); sun.target.position.copy(at); const r = cl(dist * .75, 8 * SC, 80 * SC); Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: SC, far: 160 * SC }); sun.shadow.camera.updateProjectionMatrix();
    if (lens) { lens.uniforms.focus.value = dist; lens.uniforms.maxblur.value = ST.dof[1] * (1 - seg(t, b0("m10"), b0("m10") + 1) * (1 - seg(t, b0("z"), b0("z") + 1)) * (ST.wideBlur ?? .8)); }
    if (occ) occ.updateGtaoMaterial({ radius: cl(dist * .035, .25 * SC, 3.5 * SC) });

    // the town grows: each business rises out of the ground as he buys it
    for (const [grp, h, t0, d] of grows) { const k = flash ? 1 : seg(t, t0, t0 + d); grp.visible = k > 0; grp.position.y = -h * (1 - out(k)); }
    loco.position.x = flash ? -1 : lerp(-7.5, -1, out(seg(t, BIZ_T(0) + 1.3, BIZ_T(0) + 3.6)));

    // light levels
    const L = (k) => k * (NIGHT ? 1 : .55);
    const millK = flash ? .6 : (seg(t, b0("m1"), b0("m1") + .5) * .55 * (1 - seg(t, w("m2", 0), w("m2", 6))) + .6 * seg(t, b0("m10"), b0("m10") + 1)) + (t < b0("m1") ? .55 : 0);
    millWin.emissiveIntensity = L(millK * 1.1) * (1 - .35 * (Math.sin(t * 13) > .7 && t > b0("m1") && t < w("m2", 6) ? 1 : 0)); millSign.emissiveIntensity = L(.4 + .6 * millK);
    const insK = on(t, INS_T + 1.2, .9), seesK = on(t, SEES_T + 1, .8), bizK = BIZ.map((_, i) => on(t, bizAt(i), .5)), ins2K = INS2.map((_, j) => on(t, w("m8", j * 2), .6));
    insWin.emissiveIntensity = L(insK * 1.2); insSign.emissiveIntensity = L(insK); seesWin.emissiveIntensity = L(seesK * .8); seesSign.emissiveIntensity = L(seesK);
    bizWin.forEach((m, i) => { m.emissiveIntensity = L(bizK[i] * 1.2); bizSign[i].emissiveIntensity = L(bizK[i]); }); ins2Win.forEach((m, j) => { m.emissiveIntensity = L(ins2K[j] * 1.2); });
    bulbs.emissiveIntensity = NIGHT ? 2.2 : 0;
    const lv = [millK, insK, seesK, ...bizK, ...ins2K]; lights.forEach((l, i) => { l.intensity = l.userData.power * (i < lv.length ? lv[i] : 0) * (NIGHT ? 1 : .35); });
    deskLamp.intensity = deskLamp.userData.power * (NIGHT ? 1 : .4) * (flash ? 1 : on(t, w("m2", 8), .5));
    drawChart(seg(t, w("m1", 10), w("m1", 13) + .3)); chartMat.emissiveIntensity = NIGHT * .55;

    // the jar and the tank fill
    const jarK = flash ? 1 : .12 * seg(t, w("m2", 9), b1("m2") + .8) + .55 * seg(t, w("m5", 3), b1("m5") + .5) + .33 * seg(t, w("m6", 13), b1("m6") + .8);
    jarFill.scale.y = Math.max(.001, jarK * .56); jarFill.position.y = jarK * .28; ring.visible = !flash && t > w("m5", 8) - .1 && t < b1("m5") + .4; ring.scale.setScalar(1 + .06 * Math.sin(t * 6));
    const pileN = Math.round(120 * (flash ? 1 : seg(t, w("m2", 9), b1("m2") + 1) * (1 - .6 * seg(t, w("m3", 4), w("m3", 9))))); { const m4 = new THREE.Matrix4(); for (let i = 0; i < 120; i++) { const s = i < pileN ? 1 : 0, st = i % 6, h = Math.floor(i / 6); m4.compose(V(-.15 + (st % 3) * .2, .79 + h * .021, .1 + Math.floor(st / 3) * .2), new THREE.Quaternion(), V(s, s, s)); pile.setMatrixAt(i, m4); } pile.instanceMatrix.needsUpdate = true; }
    const rise = flash ? 1 : seg(t, w("m8", 1), w("m8", 4)), lvl = flash ? 1 : .18 * seg(t, w("m8", 2), b1("m8")) + .82 * seg(t, b0("m9") - .2, w("m9", 11)); tank.visible = rise > 0; tank.scale.set(1, Math.max(.001, rise), 1);
    tankFill.scale.y = Math.max(.001, lvl * (TH - .4)); tankFill.position.y = lvl * (TH - .4) / 2; surf.position.y = lvl * (TH - .4) + .02; surf.visible = lvl > .02; tankLight.intensity = 60 * SC * SC * lvl * (NIGHT ? 1 : .4);
    const nk = flash ? 0 : seg(t, w("m9", 4), w("m9", 4) + 1.1); NUM.visible = nk > 0; NUM.position.y = -2.4 * (1 - out(nk)); drawNum(Math.round(171 * out(seg(t, w("m9", 5), w("m9", 11)))));

    // people
    if (BUF) {
      const walk = cl(t / 7.5), ctl = w("m1", 2) - .2;
      if (t < b1("m1")) { if (t < 6.6) BUF.pose("walk", t, -41.4, lerp(23, 15, out(walk)), Math.PI); else if (t >= ctl && t < ctl + BUF.len("act")) BUF.pose("act", t - ctl, -41.4, 15, Math.PI + .25, true); else BUF.pose("talk", t, -41.4, 15, Math.PI + .25); } else BUF.hide();
      const up = w("m5", 3), reach = w("m5", 8) - .5, go = w("m8", 3), goD = 2.4, X1 = 3.8, Z1 = 4.4, behind = HOME.z - .95;
      if (flash || t >= w("m2", 8) - 1.4 && t < up) BUFS.pose("sit", t, HOME.x, HOME.z - .78, 0);
      else if (t >= up && t < up + BUFS.len("stand")) BUFS.pose("stand", t - up, HOME.x, HOME.z - .78, 0, true);
      else if (t >= reach && t < reach + BUFS.len("reach") && t < go) BUFS.pose("reach", t - reach, HOME.x + .25, behind, 0, true);
      else if (t >= up && t < go) BUFS.pose("talk", t, HOME.x + .25, behind, 0);
      else if (t >= go && t < go + goD) { const k = (t - go) / goD; BUFS.pose("walk", t, lerp(HOME.x + .25, X1, k), lerp(behind, Z1, k), Math.atan2(X1 - HOME.x, Z1 - behind)); }
      else if (t >= go + goD) BUFS.pose("idle", t, X1, Z1, Math.atan2(TANK.x - X1, TANK.z - Z1)); else BUFS.hide();
      CLERK.pose("talk", t + 3, INS.x, INS.z + 8.2, 0);
      const sk = seg(t, b0("m6"), w("m6", 8) + .6); SHOPPER.pose(t < b0("m6") || sk >= 1 ? "idle" : "walk", t, SEES.x + lerp(5.5, 2.4, sk), SEES.z + lerp(15, 6, sk), Math.atan2(-3.1, -9));
      CUST.forEach((c, i) => { const t0 = b0("m4") - 1.2 + i * .45, k = seg(t, t0, t0 + 2.4), x = INS.x + lerp(9 - i * .4, .6 + (i % 3 - 1) * .9, out(k)), z = INS.z + lerp(19 + i * 1.6, 10.2 + Math.floor(i / 3) * 1.1, out(k)); if (t > b0("m3") && t < b1("m4") + 1.5) c.pose(k < 1 ? "walk" : "idle", t + i, x, z, Math.PI - .45); else c.hide(); });
      WALK.forEach((p, i) => { const [x, dir] = walkX(i, t); p.pose("walk", t + i * .37, x, WALK_Z[i], dir > 0 ? Math.PI / 2 : -Math.PI / 2); });
      [[12, 21.6], [-62, 21.6]].forEach(([x, z], j) => { PAIRS[j * 2].pose("talk", t + j, x - .55, z, Math.PI / 2); PAIRS[j * 2 + 1].pose("idle", t + j * 2, x + .55, z, -Math.PI / 2); });
      ST.tick?.(t, api);
    }
    runCoins(t); runPuffs(t); runCars(t);
    S.draw(t);

    // words laid on the picture
    const yr = (s, a, z) => { const k = seg(t, a, a + .3) * (1 - seg(t, z, z + .3)); if (k > 0) { band(1440, 1700, k * .8); big(s, W / 2, 1610, 150, CREAM, k); } };
    yr("1965", b0("m1"), w("m1", 6)); yr("1967", b0("m3"), w("m3", 4)); yr("1972", b0("m6"), w("m6", 2)); yr("2024", b0("m9"), w("m9", 3));
    const money = (s, a, z, col = HOT) => { const k = seg(t, a, a + .3) * (1 - seg(t, z, z + .3)); if (k > 0) { band(1440, 1720, k * .8); big(s, W / 2, 1625, 140, col, k); } };
    money(`$${(8.6 * out(seg(t, w("m3", 10), w("m3", 13)))).toFixed(1)} MILLION`, w("m3", 10), b1("m3") + .1);
    money(`$${Math.round(25 * out(seg(t, w("m6", 3), w("m6", 6))))} MILLION`, w("m6", 3), w("m6", 9));
    money("$1 TRILLION", w("m10", 5), b1("m10") + .1); money("$1 TRILLION", w("h", 12), b1("h") - .1);
    if (t > b0("m4") && t < b1("m4") + .2) { const k = seg(t, w("m4", 5), w("m4", 5) + .3), y = 1967 + Math.floor(9 * seg(t, w("m4", 5), b1("m4"))); if (k > 0) { band(1440, 1700, k * .8); big(`CLAIMS: ${y}`, W / 2, 1610, 120, CREAM, k); } }
    const jp = proj(toW(HOME.clone().add(V(.55, 1.6, 0)))), fk = seg(t, w("m5", 8) - .1, w("m5", 8) + .3) * (1 - seg(t, b1("m5"), b1("m5") + .3)); if (jp[2] && fk > 0) tag(jp[0], jp[1] - 60, "FLOAT", fk, { col: HOT, px: 60 });
    if (ST.tags) for (const [pt, t0, text] of [[INS.clone().add(V(0, 4, 6)), INS_T + 1, "BOUGHT  $8.6M"], [SEES.clone().add(V(0, 3, 5)), SEES_T + 1, "BOUGHT  $25M"], ...BIZ.map((p, i) => [p.clone().add(V(0, 3, 5)), BIZ_T(i) + 1, "BOUGHT"]), ...INS2.map((p, j) => [p.clone().add(V(0, 6, 5)), INS2_T(j) + 1, "BOUGHT"])]) {
      const k = seg(t, t0, t0 + .35) * (1 - seg(t, t0 + 2.2, t0 + 2.6)); if (k <= 0 || flash) continue; const q = proj(toW(pt)); if (q[2]) tag(q[0], q[1] - 40 * out(seg(t, t0, t0 + .6)), text, k, { col: CREAM, plate: "rgba(200,50,30,.92)", px: 44 }); }
    meter(t, LABELS);
  };
  window.ready = ready;
}
