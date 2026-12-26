"""The dive's board at night: lamp-lit dark cork in a dark frame, red thread between red pins, and on it the paper a planner pins up
(blue-ruled index cards, sticky notes, graph paper, a pad sheet, kraft tags, newspaper cuttings), written by hand in blue ballpoint,
years and circles in red marker, figures in black marker, a pink highlighter across the key line. dress() puts these in place of the shared board's own paper and colours."""
import random

import board
from stage import *

TH = dict(ink=(28, 27, 45), pen=(28, 50, 132), fig=(26, 24, 28), muted=(96, 84, 72), hi=(255, 168, 176), hot=(196, 32, 26), rule=(176, 198, 222), top=(206, 72, 66),
          index=(248, 240, 228), note=(246, 238, 226), graph=(242, 234, 220), kraft=(190, 150, 104), news=(228, 218, 200),
          stickies=((255, 188, 140), (248, 240, 228)), cork=("3b2b20", "6a4e38"), frame="2a1f18",
          ground=[(0., "120f0d"), (.55, "2a1f18"), (1., "5a4331")], pin="d42a1f", string="c8241b", border="f6efe6")   # the night board: red thread and pins, red marker, black figures, blue pen
def dress(look, story):
    """Swaps the shared board's paper, cork, string and colours for these, in the board module and in LOOK, the dive's globals. STORY gives
    each move's PAPER, the YEAR written over a card and the cuttings' HEADS, as typed; its name keeps its pictures apart from another story's."""
    papers, year, heads, tag = story.PAPER, story.YEAR, story.HEADS, story.__name__
    th = TH
    from PIL import Image, ImageChops, ImageDraw
    F = lambda n, s: board.font(n, s)

    def fibres(im, rnd, n, depth=(5, 18)):
        d = ImageDraw.Draw(im)
        for _ in range(n):
            x, y = rnd.randrange(im.width), rnd.randrange(im.height); c = im.getpixel((x, y))
            if c[3]:
                k = rnd.randint(*depth); d.point((x, y), fill=tuple(max(0, v - k) for v in c[:3]) + (255,))

    def highlight(im, box, rnd):   # a highlighter pen run once across the line: uneven ends, a little wobble, the ink under it shows through
        x0, y0, x1, y1 = box; layer = Image.new("RGB", im.size, (255, 255, 255)); d = ImageDraw.Draw(layer); pts = []
        for k in range(21):
            x = x0 + (x1 - x0) * k / 20; pts.append((x, y0 + rnd.uniform(-4, 4) + 3 * math.sin(k)))
        for k in range(20, -1, -1):
            x = x0 + (x1 - x0) * k / 20 + rnd.uniform(-3, 3); pts.append((x, y1 + rnd.uniform(-4, 4)))
        d.polygon(pts, fill=th["hi"]); rgb_ = ImageChops.multiply(im.convert("RGB"), layer); im.paste(Image.merge("RGBA", (*rgb_.split(), im.split()[3])))

    def circle(d, box, rnd):   # a marker loop around the figure, drawn once and a bit round and not quite closed
        x0, y0, x1, y1 = box; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 52, (y1 - y0) / 2 + 40; pts = []
        for k in range(130):
            a = -2.2 + TAU * 1.12 * k / 129; r = 1 + .04 * math.sin(a * 3) + .02 * k / 129
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a) - 8 * k / 129))
        d.line(pts, fill=th["hot"], width=11, joint="curve")

    def card(key, kind_, lines_):
        f = f"paper_{tag}{key}.png"
        if (ROOT / f).exists():
            return printed(f, .8)
        kind, lines, hi, big = papers[key]; rnd = random.Random(key); ink = th["ink"]
        sticky = kind.startswith("sticky"); w, h = (900, 900) if kind == "float" else (1000, 700)
        bg = th["stickies"][int(kind[-1])] if sticky else th[{"float": "index"}.get(kind, kind)]
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if sticky:   # a square note in the middle of the sheet, its glued strip a shade darker
            s = 640; x0 = (w - s) // 2; d.rectangle((x0, 30, x0 + s, 30 + s), fill=bg + (255,)); d.rectangle((x0, 30, x0 + s, 92), fill=tuple(max(0, v - 10) for v in bg) + (255,))
        elif kind == "kraft":
            d.polygon([(130, 0), (w, 0), (w, h), (130, h), (0, h - 130), (0, 130)], fill=bg + (255,)); d.ellipse((60, h / 2 - 34, 128, h / 2 + 34), fill=(0, 0, 0, 0))
            d.ellipse((50, h / 2 - 44, 138, h / 2 + 44), outline=tuple(min(255, v + 30) for v in bg) + (255,), width=10)
        else:
            d.rectangle((0, 0, w - 1, h - 1), fill=bg + (255,))
            if kind == "index":
                d.line([(0, 140), (w, 140)], fill=th["top"], width=4)
                for y in range(228, h, 88):
                    d.line([(0, y), (w, y)], fill=th["rule"], width=3)
            elif kind == "graph":
                for x in range(0, w, 40):
                    d.line([(x, 0), (x, h)], fill=th["rule"], width=4 if x % 200 == 0 else 2)
                for y in range(0, h, 40):
                    d.line([(0, y), (w, y)], fill=th["rule"], width=4 if y % 200 == 0 else 2)
            elif kind == "note":
                for x in range(10, w, 28):   # torn off a pad along its perforation
                    d.ellipse((x - 9, -9, x + 9, 9), fill=(0, 0, 0, 0))
                for y in range(150, h, 84):
                    d.line([(60, y), (w - 60, y)], fill=th["rule"], width=2)
            elif kind == "float":
                d.rectangle((16, 16, w - 17, h - 17), outline=ink, width=5)
        fibres(im, rnd, 2500 if kind == "kraft" else 900); d = ImageDraw.Draw(im)
        pen, hand, marker = th["pen"], F("hand.ttf", 88), F("marker.ttf", 84)

        def write(x, by, s, font, fill, hi_=False, tilt=1.4):   # one line by hand: on its baseline at by, a little off level, highlighted first if asked
            nonlocal d
            tw = d.textlength(s, font=font); x += rnd.uniform(-6, 6); by += rnd.uniform(-4, 4); a = rnd.uniform(-tilt, tilt)
            if hi_:
                highlight(im, (x - 12, by - font.size * .62, x + tw + 14, by + font.size * .12), rnd)
            pad = font.size; lay = Image.new("RGBA", (int(tw + 2 * pad), int(font.size * 2.2)), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((pad, font.size * 1.5), s, font=font, fill=fill + (255,), anchor="ls")
            lay = lay.rotate(a, resample=Image.BICUBIC, center=(pad, font.size * 1.5)); im.alpha_composite(lay, (int(x - pad), int(by - font.size * 1.5))); d = ImageDraw.Draw(im)
            return tw
        if sticky:
            size = 110
            while max(d.textlength(s, font=F("hand.ttf", size)) for s in lines) > 540:
                size -= 4
            for i, s in enumerate(lines):
                write(250, 220 + i * size * 1.12, s, F("hand.ttf", size), pen, i == hi, 2.)
        elif kind == "float":
            write(w / 2 - d.textlength(big, font=F("marker.ttf", 230)) / 2, 400, big, F("marker.ttf", 230), th["fig"], tilt=2.5)
            d.line([(150, 470), (w - 150, 458)], fill=th["hot"], width=12); d.line([(190, 494), (w - 210, 486)], fill=th["hot"], width=8)
            write(w / 2 - d.textlength(lines[0], font=F("hand.ttf", 96)) / 2, 650, lines[0], F("hand.ttf", 96), pen)
        else:
            x = 190 if kind == "kraft" else 70
            if kind == "index":   # the year in marker above the red line, the lines in pen on the blue rules
                if key in year:
                    write(x, 118, year[key], marker, th["hot"], tilt=2.)
                for i, s in enumerate(lines):
                    write(x, (228 if key in year else 132) + 88 * i - 10, s, hand, pen, i == hi)
            else:
                y = 130
                for i, s in enumerate(lines):
                    if kind == "kraft" and i == 0:
                        write(x, y, s, marker, th["hot"], tilt=2.); y += 100; continue
                    write(x, y, s, F("hand.ttf", 96), pen, i == hi); y += 96
            if big and big != year.get(key):
                fb = F("marker.ttf", 150); bx = x + 50; by = h - 90; write(bx, by, big, fb, th["fig"], tilt=2.5)
                circle(d, d.textbbox((bx, by), big, font=fb, anchor="ls"), rnd)
        im.save(ROOT / f)
        return printed(f, .8)

    def cutting(i, year, head):   # torn from a newspaper: newsprint, a bold newspaper headline, the story as grey lines of small type
        f = f"paper_{tag}cut{i}.png"
        if not (ROOT / f).exists():
            rnd = random.Random(i); w, h = 760, 860; im = Image.new("RGBA", (w, h), th["news"] + (255,)); d = ImageDraw.Draw(im)
            d.text((40, 36), year, font=F("news.ttf", 34), fill=th["muted"]); d.line([(40, 86), (w - 40, 86)], fill=th["ink"], width=3)
            for k, s in enumerate(head):
                d.text((40, 104 + k * 96), heads.get(s, s), font=F("news.ttf", 86), fill=th["ink"])
            for col in range(2):
                for y in range(130 + len(head) * 96, h - 40, 30):
                    d.rectangle((40 + col * 350, y, 40 + col * 350 + rnd.randint(250, 320), y + 10), fill=tuple(round(a * .55 + b * .45) for a, b in zip(th["news"], th["ink"])))
            for side in range(4):
                for k in range(0, w if side < 2 else h, 6):
                    r = rnd.randint(2, 12); x, y = ((k, 0 if side == 0 else h) if side < 2 else (0 if side == 2 else w, k)); d.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 0))
            fibres(im, rnd, 1500); im.save(ROOT / f)
        return printed(f, .9)

    def cork(name_="cork"):   # the shared cork, darkened under the lamp
        m = board_cork(name_); rp = next(n for n in m.node_tree.nodes if n.type == "VALTORGB")
        rp.color_ramp.elements[0].color = rgb(th["cork"][0]); rp.color_ramp.elements[1].color = rgb(th["cork"][1])
        return m

    def ground(name_):   # the desk: a warm pool of lamplight above the middle of the board, falling off to near black
        m, nd, l = nodes(name_); p = nd["Principled BSDF"]; geo, ma, mc, rp = nd.new("ShaderNodeNewGeometry"), *(nd.new("ShaderNodeMath") for _ in range(2)), nd.new("ShaderNodeValToRGB")
        vec = nd.new("ShaderNodeVectorMath"); vec.operation = "DISTANCE"; l.new(geo.outputs["Position"], vec.inputs[0]); vec.inputs[1].default_value = (.2, .45, 0)
        ma.operation = "DIVIDE"; l.new(vec.outputs["Value"], ma.inputs[0]); ma.inputs[1].default_value = 1.7
        mc.operation = "SUBTRACT"; mc.use_clamp = True; mc.inputs[0].default_value = 1.; l.new(ma.outputs[0], mc.inputs[1])
        l.new(mc.outputs[0], rp.inputs["Fac"]); els = rp.color_ramp.elements
        els[0].position, els[0].color = th["ground"][0][0], rgb(th["ground"][0][1]); els[1].position, els[1].color = th["ground"][2][0], rgb(th["ground"][2][1])
        e = els.new(th["ground"][1][0]); e.color = rgb(th["ground"][1][1])
        l.new(rp.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .92
        return m

    plain, board_cork, string = solid, board.corkmat, board.drawn_string

    def dressed(name_, color=None, *a, **k):   # the desk, the frame, the pins and the photo borders in the night's tones
        if name_ == "desk":
            return ground(name_)
        if name_ == "oak":
            return plain(name_, th["frame"], .45, coat=.3, bump=(40, .1))
        if name_ in ("pinred", "pinred2"):
            return plain(name_, th["pin"], .3, coat=.6)
        if name_ == "border":
            return plain(name_, th["border"], .6)
        return plain(name_, color, *a, **k)
    board.card, board.cutting, board.corkmat, board.solid = card, cutting, cork, dressed
    board.drawn_string = lambda color=None, rough=.7: string(th["string"], rough)
    look["solid"], look["corkmat"] = dressed, cork
