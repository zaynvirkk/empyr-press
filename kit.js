/* Shared by every look: timing helpers, the words over the film and the closing card. Every frame is a function of t. */
const W = 1080, H = 1920, CREAM = "#fff9ee", HOT = "#ff4b2b", INK = "#14100e", TAU = 2 * Math.PI;
const cv = document.getElementById("c"); cv.width = W; cv.height = H;
let g = cv.getContext("2d"); // a look may point g at a canvas of its own for a while (cine.js does)
let R = null;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => cl((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k, out = (k) => 1 - Math.pow(1 - k, 3), io = (k) => k * k * k * (k * (k * 6 - 15) + 10), spring = (t, f = 2.4, d = 7) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * Math.cos(TAU * f * t);
const B = (id) => R.beats.find((b) => b.id === id), word = (id, n) => B(id).said[n], amp = (who, t) => R.amp[who][Math.floor(cl(t * R.fps, 0, R.amp[who].length - 1))];
const bare = (w) => w.toLowerCase().replace(/[^a-z0-9$,]|,$/g, "");
function chunks(b) { // up to three words at a time, never one left over from a sentence
  const all = []; let c = [];
  for (const w of b.cap) {
    c.push(w); if (!/[.,?!]$/.test(w[0]) && w !== b.cap.at(-1)) continue;
    const n = Math.ceil(c.length / 3); for (let i = 0, at = 0; i < n; i++) { const k = Math.ceil((c.length - at) / (n - i)); all.push(c.slice(at, at + k)); at += k; }
    c = [];
  }
  return all;
}
let CAPY = 330, CAPPX = 122, FACE = (px) => `900 ${px}px "Public Sans"`, CAPFILL = CREAM, CAPEDGE = INK, SHADE = "0,0,0", VIG = .55; // where the spoken words sit, how big, in what type and colours; a look may change them
function captions(t) {
  const b = R.beats.find((b) => t >= b.t0 - .08 && t < b.t1 + .25); if (!b) return;
  const all = chunks(b), ch = all[Math.max(0, all.findLastIndex((c) => t >= c[0][1] - .06))], loud = R.loud.split(" "), fit = (px) => { g.font = FACE(px); return g.measureText(ch.map((w) => w[0]).join(" ")).width; };
  g.save(); g.textBaseline = "middle"; g.textAlign = "left"; g.letterSpacing = "-2px"; g.lineJoin = "round"; const px = Math.min(CAPPX, CAPPX * 900 / fit(CAPPX)); let x = (W - fit(px)) / 2;
  for (const [w, at] of ch) {
    const k = at < .5 ? 1 : out(seg(t, at - .05, at + .09)), ww = g.measureText(w + " ").width; g.globalAlpha = k;
    g.save(); g.translate(x, CAPY + (1 - k) * 18); g.strokeStyle = CAPEDGE; g.lineWidth = 26; g.strokeText(w, 0, 0); g.restore(); x += ww;
  }
  x = (W - fit(px)) / 2;
  for (const [w, at] of ch) {
    const k = at < .5 ? 1 : out(seg(t, at - .05, at + .09)), ww = g.measureText(w + " ").width; g.globalAlpha = k; g.fillStyle = loud.includes(bare(w)) ? HOT : CAPFILL; g.fillText(w, x, CAPY + (1 - k) * 18); x += ww;
  }
  g.restore();
}
function card(t) { // the last second and a half: the icon and the name
  const d = t - R.card; if (d < 0) return;
  g.save(); g.globalAlpha = seg(d, 0, .16); g.fillStyle = "#050404"; g.fillRect(0, 0, W, H);
  const k = out(seg(d, .1, .45)), s = .94 + .06 * k; g.globalAlpha = k; g.translate(W / 2, 780); g.scale(s, s); g.save(); g.beginPath(); g.roundRect(-150, -150, 300, 300, 67); g.clip(); g.drawImage(document.getElementById("mark"), -150, -150, 300, 300); g.restore();
  g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = CREAM; g.font = `900 124px "Public Sans"`; g.fillText("Empyr", 0, 262); g.fillStyle = "#c9bfae"; g.font = `500 56px "Public Sans"`; g.fillText("Always ten steps ahead", 0, 374); g.restore();
}
function meter(t, labels, x0 = 64, y0 = 480) { // the move counter every ten-move film carries: MOVE 04 /10, what the move was, ten pips
  const at = (i) => B(`m${i}`).t0 - .1; let n = 0; for (let i = 1; i <= 10; i++) if (t >= at(i)) n = i; if (!n) return;
  const done = seg(t, B("z").t0, B("z").t0 + .6), punch = out(seg(t, at(n), at(n) + .3));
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
let scene = null, spoken = true, lens = null; // a drawn look sets scene(t), spoken = false when its own words are the film, and lens(t, c) for light and glass over the picture
let GRAIN = null;
function load(r) { R = r; const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"), d = x.createImageData(256, 256); let s = 9; for (let i = 0; i < d.data.length; i += 4) { s = (s * 16807) % 2147483647; d.data[i] = d.data[i + 1] = d.data[i + 2] = s % 256; d.data[i + 3] = 20; } x.putImageData(d, 0, 0); GRAIN = c; }
function camera(t) { // a slow push through every line, never a jolt
  const b = R.beats.findLast((b) => t >= b.t0 - .05), n = b && R.beats[R.beats.indexOf(b) + 1]; return { s: 1.035 + (b ? .03 * seg(t, b.t0, n ? n.t0 : b.t1 + 1) : 0) };
}
function film(c, t) { // the lens: dark corners, fine grain
  const v = g.createRadialGradient(W / 2, H / 2, H * .3, W / 2, H / 2, H * .72); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, `rgba(0,0,0,${VIG})`); g.fillStyle = v; g.fillRect(0, 0, W, H);
  const f = Math.floor(t * R.fps); g.save(); g.globalCompositeOperation = "overlay"; g.translate(-((f * 97) % 256), -((f * 61) % 256)); g.fillStyle = g.createPattern(GRAIN, "repeat"); g.fillRect(0, 0, W + 256, H + 256); g.restore();
}
function hook(t) { // the first spoken line, huge, a sentence at a time, each word as it is said
  const a = R.beats[0], loud = R.loud.split(" "), gone = seg(t, a.t1 + .05, a.t1 + .3); if (gone >= 1) return;
  const sents = [[]]; for (const w of a.cap) { sents.at(-1).push(w); if (/[.?!]$/.test(w[0]) && w !== a.cap.at(-1)) sents.push([]); }
  const said = sents[Math.max(0, sents.findLastIndex((s) => t >= s[0][1] - .06))], words = said.map((w) => w[0]);
  let px = 168, lines; g.save(); g.letterSpacing = "-4px";
  for (; px > 80; px -= 6) { g.font = FACE(px); lines = [[]]; for (const w of words) { const l = lines.at(-1); if (l.length && g.measureText([...l, w].join(" ")).width > 940) lines.push([w]); else l.push(w); } if (lines.length <= 3) break; }
  const top = g.createLinearGradient(0, 0, 0, 1000); top.addColorStop(0, `rgba(${SHADE},.75)`); top.addColorStop(1, `rgba(${SHADE},0)`); g.globalAlpha = 1 - gone; g.fillStyle = top; g.fillRect(0, 0, W, 1000);
  g.textBaseline = "middle"; g.lineJoin = "round"; let i = 0; const z = 1 + .08 * Math.exp(-5 * t); g.translate(W / 2, 300 + (lines.length - 1) * px / 2); g.scale(z, z); g.translate(-W / 2, -300 - (lines.length - 1) * px / 2);
  lines.forEach((l, r) => { let x = (W - g.measureText(l.join(" ")).width) / 2; const y = 300 + r * px * 1.02;
    for (const w of l) { const ww = g.measureText(w + " ").width, hot = loud.includes(bare(w)) || /\d/.test(w) || r === lines.length - 1 && lines.length > 1, at = said[i][1], k = at < .5 ? 1 : out(seg(t, at - .05, at + .09));
      g.save(); g.translate(x + ww / 2, y + (1 - k) * 18); g.globalAlpha = (1 - gone) * k; g.strokeStyle = CAPEDGE; g.lineWidth = 30; g.strokeText(w, -ww / 2, 0); g.fillStyle = hot ? HOT : CAPFILL; g.fillText(w, -ww / 2, 0); g.restore(); x += ww; i++; } });
  g.restore();
}
function paint(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H);
  if (scene) { const c = camera(t); g.save(); g.translate(W / 2, H / 2); g.scale(c.s, c.s); g.translate(-W / 2, -H / 2); scene(t); g.restore(); if (lens) lens(t, c); film(c, t); }
  if (spoken && t < R.card) t < R.beats[0].t1 + .3 ? hook(t) : captions(t); card(t); return cv;
}
