// The dive's words: the spoken words two or three at a time in TikTok Sans, heavy white with a dark edge, the word being said in red;
// the first line big at the top, each word as it is said; the end card: the A1 signature signed by its own pen in Paper on Midnight Ink.
const RED = "#ff3b2b", CY = 1130; VIG = .3;
const CARD = { ground: "#1C1B2D", mark: "#F8F0E4", line: "rgba(248,240,228,.62)" }; // Empyr A1: Paper on Midnight Ink
const TT = (px) => `900 ${px}px "TikTok Sans"`, SERIF = (px) => `400 ${px}px "Source Serif 4"`, SANS = (px, w = 600) => `${w} ${px}px "Onest"`;
const isLoud = (w) => R.loud.split(" ").includes(bare(w)) || /\d/.test(w);
function lay(ws, y, px, width, most, paint) { // [word, time] pairs in at most MOST centred lines on y, the type shrunk until they fit
  let lines;
  for (; px > 50; px -= 4) { g.font = TT(px); lines = [[]]; for (const v of ws) { const l = lines.at(-1); if (l.length && g.measureText([...l, v].map((x) => x[0]).join(" ")).width > width) lines.push([v]); else l.push(v); } if (lines.length <= most) break; }
  const lh = px * 1.08; let yy = y - (lines.length - 1) * lh / 2;
  for (const l of lines) { let x = (W - g.measureText(l.map((v) => v[0]).join(" ")).width) / 2;
    for (const [w, at] of l) { paint(w, at, x, yy, px); x += g.measureText(w + " ").width; } yy += lh; }
}
function edged(s, x, y, px, fill, a) { // white type with a dark edge and a soft shadow, readable on any frame
  g.globalAlpha = a; g.lineJoin = "round"; g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = px * .25; g.shadowOffsetY = px * .05;
  g.strokeStyle = "#0b0908"; g.lineWidth = px * .15; g.strokeText(s, x, y); g.shadowColor = "transparent"; g.fillStyle = fill; g.fillText(s, x, y); g.globalAlpha = 1;
}
function captions(t) {
  const b = R.beats.find((b) => t >= b.t0 - .08 && t < b.t1 + .25); if (!b) return;
  const all = chunks(b), ch = all[Math.max(0, all.findLastIndex((c) => t >= c[0][1] - .06))], k = out(seg(t, ch[0][1] - .06, ch[0][1] + .08)), s = lerp(.86, 1, k);
  g.save(); g.textBaseline = "middle"; g.textAlign = "left"; g.translate(W / 2, CY); g.scale(s, s); g.translate(-W / 2, -CY);
  lay(ch, CY, 104, 900, 2, (w, at, x, y, px) => { const nx = ch.find((v) => v[1] > at), now = t >= at - .04 && (!nx || t < nx[1] - .04); edged(w, x, y, px, now ? RED : "#fff", k); });
  g.restore();
}
function hook(t) { // the first line, big, a sentence at a time, each word appearing as it is said
  const a = R.beats[0], gone = seg(t, a.t1 + .05, a.t1 + .3); if (gone >= 1) return;
  const sents = [[]]; for (const w of a.cap) { sents.at(-1).push(w); if (/[.?!]$/.test(w[0]) && w !== a.cap.at(-1)) sents.push([]); }
  const said = sents[Math.max(0, sents.findLastIndex((s) => t >= s[0][1] - .06))];
  g.save(); const top = g.createLinearGradient(0, 0, 0, 1000); top.addColorStop(0, "rgba(10,8,7,.7)"); top.addColorStop(1, "rgba(10,8,7,0)"); g.globalAlpha = 1 - gone; g.fillStyle = top; g.fillRect(0, 0, W, 1000);
  g.textBaseline = "middle"; g.textAlign = "left";
  lay(said, 420, 124, 900, 3, (w, at, x, y, px) => edged(w, x, y, px, isLoud(w) ? RED : "#fff", (1 - gone) * (at < .5 ? 1 : out(seg(t, at - .06, at + .1)))));
  g.restore();
}
function inked(pts, f) { // a stroke of the A1 signature (sign.py) as far as the pen has gone, F of its time, round at both ends
  if (f <= 0) return null; const p = [];
  for (const [x, y, r, u] of pts) { if (u <= f) { p.push({ x, y, r, u }); continue; } const a = p.at(-1), b = { x, y, r }, k = (f - a.u) / (u - a.u); if (k > .01) p.push({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, r: a.r + (b.r - a.r) * k }); break; }
  if (p.length < 2) return null; const l = [], r = [];
  p.forEach((m, i) => { const a = p[i - 1] || m, b = p[i + 1] || m, h = i ? Math.atan2(m.y - a.y, m.x - a.x) : Math.atan2(b.y - m.y, b.x - m.x), h2 = i === p.length - 1 ? h : Math.atan2(b.y - m.y, b.x - m.x), turn = Math.atan2(Math.sin(h2 - h), Math.cos(h2 - h)), n = Math.ceil(Math.abs(turn) / .14);
    for (let j = 0; j <= n; j++) { const an = n < 2 ? h + turn * .5 : h + turn * j / n, x = -Math.sin(an) * m.r, y = Math.cos(an) * m.r; l.push(`${m.x + x} ${m.y + y}`); r.push(`${m.x - x} ${m.y - y}`); if (n < 2) break; } });
  const cap = (i) => ` A${p[i].r} ${p[i].r} 0 0 0 `;
  return new Path2D("M" + l.join("L") + cap(p.length - 1) + r.reverse().join("L") + cap(0) + l[0] + "Z");
}
function sign(t, x, y, size, fill) { // the signature at T, its 100-wide box at X, Y drawn SIZE wide
  g.save(); g.translate(x, y); g.scale(size / 100, size / 100); g.fillStyle = fill;
  for (const s of R.sign) { const f = (t - s.t0) / (s.t1 - s.t0), d = inked(s.pts, f >= 1 ? 2 : f); if (d) g.fill(d); }
  g.restore();
}
function card(t) { // the last three seconds: the ground comes in, the signature is signed, then the name and the line
  const d = t - R.card; if (d < 0) return;
  g.save(); g.globalAlpha = seg(d, 0, .25); g.fillStyle = CARD.ground; g.fillRect(0, 0, W, H); g.globalAlpha = 1;
  sign(t, W / 2 - 270, 420, 540, CARD.mark);
  const k = out(seg(t, R.sign[1].t1 - .1, R.sign[1].t1 + .35)); g.globalAlpha = k; g.textAlign = "center"; g.fillStyle = CARD.mark; g.font = SANS(128); g.letterSpacing = "-4px"; g.fillText("empyr", W / 2, 1150 + (1 - k) * 14);
  g.font = SERIF(58); g.letterSpacing = "0px"; g.fillStyle = CARD.line; g.fillText("Always ten steps ahead", W / 2, 1250 + (1 - k) * 14); g.restore();
}
