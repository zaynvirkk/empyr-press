/* Cinema: depth, light and glass over a drawn look, shared by the films that use them.
table(): the look is drawn flat onto a big sheet, which lies on a table seen at an angle, so the map has a near and a far side.
stand(): things that should stand up on the table (people, buildings, labels) are drawn upright where they stand, after the table.
glare(): bright parts bleed light into the dark (bloom), and a hit splits the colours at the edges of the glass.
neonWall(): the look's own light falls on a brick wall behind it. */
const CM = 1000, SHEET = (() => { const c = document.createElement("canvas"); c.width = W + 2 * CM; c.height = H + 2 * CM; return c; })(), SX = SHEET.getContext("2d");
const canvasOf = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
let VIEW = null; const UP = [];
function stand(x, y, z, draw) { // draws upright at (x, y) on the table, z above it; flat in place when there is no table
  if (!VIEW) { g.save(); g.translate(x, y - z); draw(1); g.restore(); return; }
  const p = g.getTransform().transformPoint(new DOMPoint(x, y)); UP.push([p.x, p.y, z, draw]);
}
function onTable(fx, fy, z = 0) { // a point of the sheet, z above it, on the screen: [x, y, scale]
  const v = VIEW, du = fx - v.cu, dv = fy - v.cv, depth = v.D - dv * v.sn - z * v.cs, s = v.D / depth;
  return [540 + du * s, v.cy + (dv * v.cs - z * v.sn) * s, s];
}
function table(look, view, ground) { // view(t) gives {pitch, yaw, D}; ground is the colour the sheet is laid on
  return (t) => {
    const o = view(t), main = g; g = SX; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.fillStyle = ground; g.fillRect(0, 0, SHEET.width, SHEET.height);
    g.translate(CM + 540, CM + 1040); g.rotate(o.yaw || 0); g.translate(-540, -1040);
    VIEW = { cu: CM + 540, cv: CM + 1040, cy: 1040, D: o.D || 1900, sn: Math.sin(o.pitch), cs: Math.cos(o.pitch) }; UP.length = 0;
    look(t); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
    g = main; const v = VIEW; g.fillStyle = ground; g.fillRect(-200, -200, W + 400, H + 400);
    for (let y = -200; y < H + 200; y += 2) { // the sheet, row by row: far rows small and close together, near rows wide
      const row = (yy) => { const Y = (yy - v.cy) / v.D, den = v.cs + Y * v.sn; return den > .05 ? Y * v.D / den : null; }, a = row(y), b = row(y + 2); if (a === null || b === null) continue;
      const s = v.D / (v.D - a * v.sn), w = (W + 400) / s; g.drawImage(SHEET, v.cu - (540 + 200) / s, v.cv + a, w, Math.max(.5, b - a), -200, y, W + 400, 2.6);
    }
    // the far side of the table sinks into the dark
    const fog = g.createLinearGradient(0, -200, 0, 900); fog.addColorStop(0, ground); fog.addColorStop(.3, ground); fog.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = fog; g.fillRect(-200, -200, W + 400, 1100);
    const up = UP.map((u) => [onTable(u[0], u[1], u[2]), u[3], u[1]]).sort((p, q) => p[2] - q[2]); VIEW = null;
    up.forEach(([[x, y, s], draw]) => { g.save(); g.translate(x, y); g.scale(s, s); draw(s); g.restore(); });
  };
}
function beam(x, y, h, rgb, a = 1, w = 14) { // a shaft of light standing up out of the table
  if (a <= .01) return; if (!VIEW) return; const p = g.getTransform().transformPoint(new DOMPoint(x, y));
  UP.push([p.x, p.y, 0, (s) => { const top = -h, gr = g.createLinearGradient(0, 0, 0, top); gr.addColorStop(0, `rgba(${rgb},${.85 * a})`); gr.addColorStop(1, `rgba(${rgb},0)`); g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = gr; g.fillRect(-w * 2.4, top, w * 4.8, h); g.globalAlpha = .55; g.fillRect(-w / 2, top, w, h); g.restore(); }]);
}
const BL1 = canvasOf(W / 4, H / 4), BL2 = canvasOf(W / 16, H / 16), CA = [canvasOf(W, H), canvasOf(W, H)];
function glare(t, c, k = .8) { // bloom from the bright parts (k = 0: none)
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  if (k > 0) for (const [B2, f, a] of [[BL1, "brightness(.7) contrast(2.4) blur(5px)", .6], [BL2, "brightness(.7) contrast(2.6) blur(3px)", .8]]) { const x = B2.getContext("2d"); x.globalCompositeOperation = "copy"; x.filter = f; x.drawImage(cv, 0, 0, B2.width, B2.height); x.filter = "none"; g.globalCompositeOperation = "lighter"; g.globalAlpha = a * k; g.drawImage(B2, 0, 0, W, H); }
  g.restore();
}
function motes(t, c, rgb = "255,220,170", n = 46) { // dust in the air between the lens and the table, nearer motes bigger, softer and faster
  g.save(); g.globalCompositeOperation = "lighter";
  for (let i = 0; i < n; i++) { const h = (k) => { const s = Math.sin(i * 91.7 + k * 47.3) * 43758.5453; return s - Math.floor(s); }, d = .2 + h(1) * .8, x = (h(2) * W + t * (8 + 30 * d) * (h(3) - .5) + W * 4) % W, y = (h(4) * H - t * (6 + 20 * d) + H * 4) % H, r = 2 + 26 * d ** 3;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${rgb},${.35 - .2 * d})`); gr.addColorStop(1, `rgba(${rgb},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
  g.restore();
}
const BRICK = (() => { // a dark brick wall, drawn once
  const c = canvasOf(W + 200, H + 200), x = c.getContext("2d"); x.fillStyle = "#3a3633"; x.fillRect(0, 0, W + 200, H + 200); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let row = 0, y = 0; y < H + 200; row++, y += 64) for (let bx = row % 2 ? -66 : 0; bx < W + 200; bx += 132) { const v = 70 + 50 * r(); x.fillStyle = `rgb(${v + 22},${v * .78},${v * .66})`; x.fillRect(bx + 4, y + 4, 124, 56); for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(0,0,0,${.1 + .15 * r()})`; x.fillRect(bx + 4 + r() * 120, y + 4 + r() * 52, 3 + r() * 10, 2 + r() * 5); } }
  return c; })();
const LIT = canvasOf(W, H), LMAP = canvasOf(W / 8, H / 8), PIC = canvasOf(W, H);
function neonWall(look, gain = 2.6) { // the look draws into its own picture; its light, spread wide, lands on the bricks behind it
  return (t) => { const main = g, m = main.getTransform(); g = PIC.getContext("2d"); g.setTransform(m); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.clearRect(-W, -H, W * 3, H * 3); look(t); g = main;
    const lx = LMAP.getContext("2d"); lx.globalCompositeOperation = "source-over"; lx.fillStyle = "#101010"; lx.fillRect(0, 0, LMAP.width, LMAP.height); lx.globalCompositeOperation = "lighter"; for (const [r, k] of [[5, gain * .5], [22, gain]]) { lx.filter = `blur(${r}px) brightness(${k})`; lx.drawImage(PIC, 0, 0, LMAP.width, LMAP.height); } lx.filter = "none"; // dark where no tube is near, bright close to one
    const x = LIT.getContext("2d"); x.globalCompositeOperation = "copy"; x.setTransform(m); x.drawImage(BRICK, -100, -100); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = "multiply"; x.drawImage(LMAP, 0, 0, W, H); x.globalCompositeOperation = "source-over";
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(LIT, 0, 0); g.globalCompositeOperation = "lighter"; g.drawImage(PIC, 0, 0); g.restore(); };
}
function tear(t, k) { // the picture tears sideways while the story's clock runs back
  if (k <= .05) return; const f = Math.floor(t * 30), h = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); for (let i = 0; i < 9; i++) { const y = Math.floor(h(i, f) * H), hh = 30 + 90 * h(i + 9, f); g.drawImage(cv, 0, y, W, hh, (h(i, 77 + f) - .5) * 160 * k, y, W, hh); } g.restore();
}
