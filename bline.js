/* One glowing line, ten moves: Berkshire's float drawn by one unbroken line of light on a black floor. It never breaks: it becomes
the mill, the falling losses, the insurer, the gap between paying and claiming, the pool of float, the box of chocolates, the steps of
the next businesses, the curve to a trillion and the empire the money passes through. Money is gold beads riding along it. */
const LABELS = ["BUY THE MILL", "TAKE THE CASH", "BUY INSURANCE", "SEE THE GAP", "INVEST THE FLOAT", "BUY CASH MACHINES", "REPEAT", "GROW THE FLOAT", "$171 BILLION", "A TRILLION"];
const N = 1400, F = 1420, COOL = [255, 244, 226], GOLDC = [255, 196, 96], BADC = [255, 70, 40];
const c = (id, n) => B(id).cap[n][1], hh = (i, k) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
class Pen { // collects one unbroken line
  constructor(x, y) { this.p = [[x, y]]; }
  to(...q) { for (let i = 0; i < q.length; i += 2) this.p.push([q[i], q[i + 1]]); return this; }
  curve(x1, y1, x2, y2, x, y, n = 40) { const [x0, y0] = this.p.at(-1); for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; this.p.push([u * u * u * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x, u * u * u * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y]); } return this; }
}
function even(p) { // N points, equally far apart
  const d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
  const o = []; let j = 0; for (let i = 0; i < N; i++) { const s = d.at(-1) * i / (N - 1); while (j < d.length - 2 && d[j + 1] < s) j++; const k = (s - d[j]) / Math.max(1e-6, d[j + 1] - d[j]); o.push([lerp(p[j][0], p[j + 1][0], k), lerp(p[j][1], p[j + 1][1], k)]); } return o;
}
const bowl = (x0, x1, top, deep) => new Pen(-60, top).to(x0, top).curve(x0, top + deep * 1.25, x1, top + deep * 1.25, x1, top).to(W + 60, top);
const SH = {
  mill: () => { const p = new Pen(-60, F).to(160, F, 160, F - 300); for (let i = 0; i < 4; i++) p.to(160 + 150 * i, F - 470, 160 + 150 * (i + 1), F - 300); return p.to(800, F - 300, 800, F - 760, 870, F - 760, 870, F - 300, 920, F - 300, 920, F, W + 60, F).p; },
  fall: () => { const p = new Pen(-60, 760); for (let i = 1; i <= 8; i++) p.to(-60 + i * 140 - 70, 760 + (F - 820) * (i - .5) / 8 - 60, -60 + i * 140, 760 + (F - 820) * i / 8 + 30); return p.to(W + 60, F).p; },
  temple: () => new Pen(-60, F).to(120, F, 120, F - 560, 90, F - 560, 540, F - 800, 990, F - 560, 960, F - 560, 960, F, W + 60, F).p,
  posts: () => new Pen(-60, F).to(160, F, 160, F - 420, 200, F - 420, 200, F, 880, F, 880, F - 420, 920, F - 420, 920, F, W + 60, F).p,
  bowl: () => bowl(140, 940, F - 560, 520).p,
  box: () => new Pen(-60, F).to(220, F, 220, F - 430, 470, F - 430).curve(380, F - 600, 300, F - 470, 540, F - 430).curve(780, F - 470, 700, F - 600, 610, F - 430).to(860, F - 430, 860, F, W + 60, F).p,
  stairs: () => new Pen(-60, F).to(100, F, 100, F - 180, 330, F - 180, 330, F - 360, 560, F - 360, 560, F - 540, 790, F - 540, 790, F - 720, 980, F - 720, 980, F, W + 60, F).p,
  bowls: () => { const p = new Pen(-60, F - 300); for (let i = 0; i < 3; i++) { const x0 = 70 + i * 320; p.to(x0, F - 300).curve(x0, F + 60, x0 + 300, F + 60, x0 + 300, F - 300); } return p.to(W + 60, F - 300).p; },
  big: () => bowl(60, 1020, F - 690, 640).p,
  rise: () => { const p = new Pen(-60, F); for (let i = 0; i <= 60; i++) { const u = i / 60; p.to(lerp(40, 1000, u), F - 860 * (Math.pow(14, u) - 1) / 13); } return p.to(W + 60, F - 900).p; },
  city: () => { const p = new Pen(-60, F); [[60, 380], [200, 620], [330, 480], [460, 840], [600, 560], [730, 700], [860, 420]].forEach(([x, h], i, a) => { const x1 = i + 1 < a.length ? a[i + 1][0] - 20 : 1000; p.to(x, F, x, F - h, x1, F - h, x1, F); }); return p.to(W + 60, F).p; },
};
let K = null, P = {};
function setup() {
  for (const n in SH) P[n] = even(SH[n]());
  const b = (id) => B(id).t0 - .15;
  K = [[0, "mill", 0], [c("h", 13), "rise", .5], [b("m1"), "mill", .5], [c("m1", 11) - .1, "fall", .5], [b("m2"), "mill", .5], [b("m3"), "temple", .5], [b("m4"), "posts", .5], [b("m5"), "bowl", .5], [b("m6"), "box", .5], [b("m7"), "stairs", .5], [b("m8"), "bowls", .5], [b("m9"), "big", .5], [b("m10"), "rise", .5], [b("z"), "city", .5]];
}
function shape(t) { // the line at t, gliding from one shape to the next with a little give in the middle of the move
  const i = K.findLastIndex((k) => t >= k[0]), [a, name, dur] = K[i], to = P[name]; if (!i || t >= a + dur) return [to, 1, name];
  const from = P[K[i - 1][1]], k = io(seg(t, a, a + dur)), mid = Math.sin(Math.PI * k); return [to.map((p, j) => [lerp(from[j][0], p[0], k) + mid * 14 * Math.sin(j * .021 + t * 7), lerp(from[j][1], p[1], k) + mid * 14 * Math.cos(j * .017 + t * 6)]), k, name];
}
const css = (q, a = 1) => `rgba(${q},${a})`, tint = (a, b, k) => a.map((x, i) => Math.round(lerp(x, b[i], k)));
function trace(p, a = 0, b = p.length - 1) { g.beginPath(); g.moveTo(...p[a]); for (let i = a + 1; i <= b; i++) g.lineTo(...p[i]); }
function neon(draw, q, w = 13, power = 1) { // a hot core inside two soft glows
  if (power <= .01) return; g.save(); g.lineCap = g.lineJoin = "round"; g.globalCompositeOperation = "lighter";
  for (const [k, a, blur] of [[5.2, .10, 46], [2.4, .22, 20]]) { g.strokeStyle = css(q, a * power); g.lineWidth = w * k; g.shadowColor = css(q, .9 * power); g.shadowBlur = blur; draw(); g.stroke(); }
  g.shadowBlur = 0; g.globalCompositeOperation = "source-over"; g.strokeStyle = css(tint(q, [255, 255, 255], .45), power); g.lineWidth = w; draw(); g.stroke(); g.restore();
}
function bead(x, y, r, q, a = 1) { if (a <= .01) return; g.save(); g.globalAlpha = a; g.globalCompositeOperation = "lighter"; g.shadowColor = css(q); g.shadowBlur = 36; g.fillStyle = css(tint(q, [255, 255, 255], .4)); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.fill(); g.restore(); }
function sign(s, x, y, px, q, a = 1) { // words written in light
  if (a <= .01) return; g.save(); g.globalAlpha = cl(a); g.font = `900 ${px}px "Public Sans"`; g.letterSpacing = "2px"; g.textAlign = "center"; g.textBaseline = "middle"; g.globalCompositeOperation = "lighter";
  g.shadowColor = css(q, .8); g.shadowBlur = 34; g.fillStyle = css(q, .4); g.fillText(s, x, y); g.globalCompositeOperation = "source-over"; g.shadowBlur = 8; g.shadowColor = css(q, .7); g.fillStyle = css(tint(q, [255, 255, 255], .55)); g.fillText(s, x, y); g.restore();
}
function fly(t, a, b, x0, y0, x1, y1, n = 14, lift = 0, q = GOLDC) { // beads flying from one place to another, one after another
  for (let i = 0; i < n; i++) { const u = (t - a) / .9 - i * Math.max(.02, (b - a) / .9) / n; if (u <= 0 || u >= 1) continue; const j = (hh(i, 2) - .5) * 60;
    bead(lerp(x0, x1, u) + j * Math.sin(Math.PI * u), lerp(y0, y1, u) - lift * Math.sin(Math.PI * u), 12, q, Math.min(1, u * 8, (1 - u) * 8)); }
}
function fill(p, level, a, t) { // gold sitting in a bowl of the line, up to level
  if (a <= .01) return; g.save(); trace(p); g.lineTo(W + 60, -100); g.lineTo(-60, -100); g.closePath(); g.clip(); g.globalCompositeOperation = "lighter";
  const gr = g.createLinearGradient(0, level, 0, F + 80); gr.addColorStop(0, css(GOLDC, .55 * a)); gr.addColorStop(1, css(GOLDC, .12 * a)); g.fillStyle = gr; g.beginPath(); g.moveTo(-60, F + 200);
  for (let x = -60; x <= W + 60; x += 20) g.lineTo(x, level + 8 * Math.sin(x * .02 + t * 2.4)); g.lineTo(W + 60, F + 200); g.fill(); g.restore();
  for (let i = 0; i < 40; i++) { const x = hh(i, 5) * W, y = level + 30 + hh(i, 6) * 700; if (y < F + 80) { g.save(); trace(p); g.lineTo(W + 60, -100); g.lineTo(-60, -100); g.closePath(); g.clip(); bead(x, y + 10 * Math.sin(t * 2 + i), 8, GOLDC, .5 * a); g.restore(); } }
}
scene = (t) => {
  if (!K) setup(); g.fillStyle = "#060608"; g.fillRect(-200, -200, W + 400, H + 400);
  const fl = g.createLinearGradient(0, F, 0, H); fl.addColorStop(0, "rgba(255,236,210,.07)"); fl.addColorStop(1, "rgba(255,236,210,0)"); g.fillStyle = fl; g.fillRect(-200, F, W + 400, H);
  const [p, settle, name] = shape(t), drawn = t < .7 ? Math.floor((N - 1) * io(seg(t, 0, .65))) : N - 1, red = name === "fall" ? settle : 0;
  const lineCol = tint(COOL, BADC, red), b0 = (id) => B(id).t0;
  const draw = (mirror) => { // everything that lies on or stands on the floor; drawn twice, once upside down as its reflection
    g.save(); if (mirror) { g.translate(0, 2 * F); g.scale(1, -1); g.globalAlpha = .16; }
    // the money, per move
    if (name === "bowl" && settle > .9) fill(p, lerp(F + 80, F - 420, io(seg(t, c("m5", 1), c("m5", 6) + .4))), 1, t);
    if (name === "bowls") [0, 2, 4].forEach((n, i) => { if (t > c("m8", n) - .1) { g.save(); g.beginPath(); g.rect(70 + i * 320, 0, 300, H); g.clip(); fill(p, lerp(F + 80, F - 230, io(seg(t, c("m8", n) - .1, c("m8", n) + .7))), 1, t); g.restore(); } });
    if (name === "big") fill(p, lerp(F + 80, F - 600, io(seg(t, c("m9", 3), c("m9", 6) + .5))), settle, t);
    neon(() => trace(p, 0, drawn), lineCol, 13);
    if (name === "temple") for (let i = 0; i < 5; i++) { const x = 220 + i * 160, a = seg(t, b0("m3") + .3 + i * .08, b0("m3") + .6 + i * .08); neon(() => { g.beginPath(); g.moveTo(x, F); g.lineTo(x, lerp(F, F - 560, a)); }, COOL, 7, a * .8); }
    if (name === "stairs") [[c("m7", 4), 100, 330, 180], [c("m7", 8), 330, 560, 360], [c("m7", 8) + .25, 560, 790, 540], [c("m7", 8) + .45, 790, 980, 720]].forEach(([at, x0, x1, h]) => { const a = seg(t, at - .1, at + .2); if (a > 0) { g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = css(GOLDC, .22 * a); g.fillRect(x0, F - h, x1 - x0, h); g.restore(); } });
    g.restore();
  };
  draw(true); draw(false);
  bead(...p[t < .7 ? drawn : Math.floor(((t * .25) % 1) * (N - 1))], t < .7 ? 16 : 9, COOL, .85); // a spark runs along the line for ever
  // the moves
  if (t < b0("m1") - .2) { if (t > c("h", 13)) sign("$1,000,000,000,000", 540, 1620, 78, GOLDC, seg(t, c("h", 14) - .1, c("h", 14) + .2)); }
  else if (t < b0("m2") - .2) { sign("1965", 540, 1620, 150, COOL, seg(t, c("m1", 0) - .1, c("m1", 0) + .2) * (1 - seg(t, c("m1", 11) - .2, c("m1", 11)))); sign("LOSING MONEY", 540, 1620, 110, BADC, seg(t, c("m1", 11), c("m1", 11) + .3)); }
  else if (t < b0("m3") - .2) { const stop = c("m2", 6) + .1; fly(t, b0("m2"), stop, 835, 420, 835, F - 760, 14, 0); // money poured into the chimney, then stopped, then taken out
    if (t > stop) { const k = seg(t, stop, stop + .25); neon(() => { g.beginPath(); g.moveTo(760, F - 900); g.lineTo(lerp(760, 910, k), lerp(F - 900, F - 780, k)); g.moveTo(910, F - 900); g.lineTo(lerp(910, 760, k), lerp(F - 900, F - 780, k)); }, BADC, 16, 1 - seg(t, c("m2", 8) - .3, c("m2", 8))); }
    fly(t, c("m2", 8), c("m2", 11) + .4, 460, F - 360, 230, 560, 16, 260); sign("CASH", 540, 1620, 150, GOLDC, seg(t, c("m2", 10) - .1, c("m2", 10) + .2)); }
  else if (t < b0("m4") - .2) { sign("1967", 540, 1620, 150, COOL, seg(t, c("m3", 0) - .1, c("m3", 0) + .2) * (1 - seg(t, c("m3", 8) - .3, c("m3", 8) - .1))); fly(t, c("m3", 2), c("m3", 5), 80, 700, 540, F - 300, 16, 120);
    sign("INSURANCE", 540, F - 640, 64, COOL, seg(t, c("m3", 5), c("m3", 5) + .3)); sign("$8.6 MILLION", 540, 1620, 120, GOLDC, seg(t, c("m3", 8) - .1, c("m3", 8) + .2)); }
  else if (t < b0("m5") - .2) { sign("TODAY", 180, F - 500, 70, COOL, seg(t, c("m4", 3) - .1, c("m4", 3) + .2)); fly(t, c("m4", 2) - .3, c("m4", 3) + .3, 180, 560, 180, F - 430, 12, 0);
    sign("YEARS", 900, F - 560, 70, COOL, seg(t, c("m4", 7) - .1, c("m4", 7) + .2)); sign("LATER", 900, F - 480, 70, COOL, seg(t, c("m4", 8) - .1, c("m4", 8) + .2)); fly(t, c("m4", 8), B("m4").t1 + .3, 180, F - 40, 900, F - 40, 6, 40, BADC);
    sign("PAID", 180, 1620, 96, GOLDC, seg(t, c("m4", 2), c("m4", 2) + .2)); sign("CLAIMED", 900, 1620, 96, BADC, seg(t, c("m4", 5), c("m4", 5) + .2)); }
  else if (t < b0("m6") - .2) { sign("FLOAT", 540, 1620, 170, GOLDC, seg(t, c("m5", 9) - .1, c("m5", 9) + .2)); fly(t, c("m5", 14), B("m5").t1 + .3, 540, F - 300, 1000, 600, 14, 200); }
  else if (t < b0("m7") - .2) { sign("1972", 540, 1620, 150, COOL, seg(t, c("m6", 0) - .1, c("m6", 0) + .2) * (1 - seg(t, c("m6", 1) - .2, c("m6", 1)))); sign("SEE'S CANDIES", 540, 1620, 100, COOL, seg(t, c("m6", 1), c("m6", 1) + .3) * (1 - seg(t, c("m6", 4) - .2, c("m6", 4))));
    sign("$25 MILLION", 540, 1620, 120, GOLDC, seg(t, c("m6", 4), c("m6", 4) + .3)); bead(540, F - 200, 14, GOLDC, seg(t, c("m6", 7), c("m6", 7) + .3) * (1 - seg(t, c("m6", 13), c("m6", 14)))); fly(t, c("m6", 14), B("m6").t1 + .2, 540, F - 450, 120, 640, 16, 300); }
  else if (t < b0("m8") - .2) { sign("NEXT", 215, F - 260, 54, GOLDC, seg(t, c("m7", 4) - .1, c("m7", 4) + .2)); sign("NEXT", 445, F - 440, 54, GOLDC, seg(t, c("m7", 8) - .1, c("m7", 8) + .2)); sign("NEXT", 675, F - 620, 54, GOLDC, seg(t, c("m7", 8) + .15, c("m7", 8) + .4)); sign("NEXT", 885, F - 800, 54, GOLDC, seg(t, c("m7", 8) + .35, c("m7", 8) + .6)); }
  else if (t < b0("m9") - .2) { const k = seg(t, c("m8", 13) - .1, c("m8", 13) + .2); sign("BORROW", 540, 1620, 130, COOL, seg(t, c("m8", 9), c("m8", 9) + .3)); if (k > 0) neon(() => { g.beginPath(); g.moveTo(250, 1690); g.lineTo(lerp(250, 830, k), lerp(1690, 1550, k)); }, BADC, 16); }
  else if (t < b0("m10") - .2) { sign("2024", 540, 1600, 90, COOL, seg(t, c("m9", 1), c("m9", 1) + .2)); const v = 171 * out(seg(t, c("m9", 5) - .2, c("m9", 6) + .2)); sign(`$${Math.round(v)} BILLION`, 540, 1730, 120, GOLDC, seg(t, c("m9", 5) - .2, c("m9", 5))); }
  else if (t < b0("z") - .2) { const k = seg(t, b0("m10"), c("m10", 7) + .2); bead(...P.rise[Math.floor(k * (N - 1))], 22, GOLDC, k > 0 ? 1 : 0); sign("$1 TRILLION", 540, 1640, 150, GOLDC, seg(t, c("m10", 7) - .1, c("m10", 7) + .2)); }
  else { const a = c("z", 11) - .1; for (let i = 0; i < 26; i++) { const u = (t - a) * .5 - i * .045; if (u > 0 && u < 1) bead(lerp(-40, W + 40, u), F - 200 - 120 * hh(i, 7), 11, GOLDC, Math.min(1, u * 10, (1 - u) * 10)); }
    sign("THEIR OWN MONEY", 540, 1620, 96, COOL, seg(t, c("z", 3), c("z", 4) + .2) * (1 - seg(t, c("z", 6) - .2, c("z", 6)))); sign("EMPIRE", 540, 1640, 170, GOLDC, seg(t, c("z", 9) - .1, c("z", 9) + .2)); }
  if (t >= B("m1").t0 - .1) meter(t, LABELS);
};
lens = (t, c) => glare(t, c, .55);
