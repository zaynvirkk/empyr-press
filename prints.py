"""What is printed on the models, drawn in code the first time a look asks for it: faces, shirts, signs, a clock.

A face is face_<who>_<eyes>_<mouth>_<mood>.png, ink on clear film."""
import math

from PIL import Image, ImageDraw, ImageFont

INK, WHITE, RED, GOLD, NAVY = (26, 18, 16, 255), (255, 253, 246, 255), (190, 28, 20, 255), (236, 178, 54, 255), (20, 38, 74, 255)


def clear(w, h, fill=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w, h), fill); return im, ImageDraw.Draw(im)


def stroke(d, pts, w, c=INK):
    d.line(pts, fill=c, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c)


arc = lambda x, y, w, h, n=24: [(x + w * (2 * k / n - 1), y + h * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]


def face(who, eyes, mouth, mood):
    im, d = clear(1160, 1100); mid = 580; ex, ey = 232, 470
    if who == "thief":
        d.rounded_rectangle((90, 300, 1070, 620), 150, fill=INK)
    look = {"left": -34, "right": 34}.get(eyes, 0); big = {"wide": 1.32, "half": 1.0}.get(eyes, 1.0)
    for s in (-1, 1):
        x = mid + s * ex
        if who == "thief" or eyes == "wide":
            r = 104 * big; d.ellipse((x - r, ey - r, x + r, ey + r), fill=WHITE, outline=INK, width=12)
        if eyes == "shut":
            stroke(d, arc(x, ey - 6, 66, 30), 22, WHITE if who == "thief" else INK)
        else:
            r = 62 if eyes != "wide" else 48; d.ellipse((x + look - r, ey - r, x + look + r, ey + r), fill=INK); d.ellipse((x + look + 8, ey - 40, x + look + 36, ey - 12), fill=WHITE)
            if eyes == "half":
                d.rectangle((x - 80, ey - 80, x + 80, ey - 14), fill=(236, 172, 124, 255)); stroke(d, [(x - 78, ey - 12), (x + 78, ey - 12)], 20)
        if who == "op":
            for k in (0, 1, 2):
                stroke(d, [(x + s * (48 + 12 * k), ey - 44 + 26 * k), (x + s * (96 + 14 * k), ey - 76 + 34 * k)], 13)
        tilt = {"calm": 0, "worry": -34, "sly": 22 if s > 0 else -30, "bored": 0, "angry": 60}[mood]; by = ey - {"calm": 150, "worry": 170, "sly": 150, "bored": 140, "angry": 120}[mood] - (34 if eyes == "wide" else 0)
        c, w = {"man": (WHITE, 50), "cop": ((92, 50, 25, 255), 40), "op": ((92, 50, 25, 255), 22), "thief": (INK, 30)}[who]
        stroke(d, [(x - s * 92, by + tilt), (x, by - 20), (x + s * 92, by - tilt * .4)], w + (12 if who == "man" else 0), (120, 110, 100, 255) if who == "man" else c)
        if who == "man":
            stroke(d, [(x - s * 92, by + tilt), (x, by - 20), (x + s * 92, by - tilt * .4)], w, c); d.ellipse((x - 124, ey - 124, x + 124, ey + 124), outline=(70, 62, 58, 255), width=14); stroke(d, arc(x, ey + 150, 70, 18), 9, (190, 120, 88, 255))
    if who == "man":
        stroke(d, [(mid - 108, ey - 10), (mid, ey - 34), (mid + 108, ey - 10)], 14, (70, 62, 58, 255))
    my = 800; lip = (176, 34, 40, 255) if who == "op" else INK
    if mouth == "m0":
        stroke(d, arc(mid, my, 120, 16 if mood not in ("bored", "worry", "angry") else -20), 26 if who == "op" else 20, lip)
    elif mouth == "smile":
        stroke(d, [(mid - 170, my - 34), *arc(mid, my - 14, 150, 66)[1:-1], (mid + 178, my - 60)], 22); stroke(d, [(mid + 158, my - 92), (mid + 200, my - 40)], 14)
    elif mouth == "grit":
        d.rounded_rectangle((mid - 190, my - 62, mid + 190, my + 62), 40, fill=WHITE, outline=INK, width=18); d.line((mid - 180, my, mid + 180, my), fill=INK, width=10); [d.line((mid + x, my - 54, mid + x, my + 54), fill=INK, width=10) for x in (-114, -38, 38, 114)]
    else:
        w, h = {"m1": (106, 44), "m2": (132, 84), "m3": (150, 130)}[mouth]
        d.ellipse((mid - w, my - h, mid + w, my + h), fill=(70, 12, 14, 255), outline=lip, width=18); d.chord((mid - w * .74, my + h * .1, mid + w * .74, my + h * 1.3 - 14), 180, 360, fill=(206, 78, 70, 255))
        if mouth != "m1":
            d.rounded_rectangle((mid - w * .6, my - h + 14, mid + w * .6, my - h + 14 + h * .34), 12, fill=WHITE)
    if who == "cop":
        d.polygon([(mid - 210, my - 84), (mid - 120, my - 150), (mid, my - 118), (mid + 120, my - 150), (mid + 210, my - 84), (mid + 60, my - 76), (mid, my - 92), (mid - 60, my - 76)], fill=(92, 50, 25, 255))
    if who == "thief":
        for k in range(60):
            x, y = mid + 270 * math.sin(k * 2.4) * (.4 + .6 * (k % 7) / 7), 930 + 60 * math.cos(k * 1.7); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(60, 46, 40, 200))
    if mood == "angry":
        stroke(d, [(mid - 30, ey - 150), (mid - 14, ey - 90)], 12); stroke(d, [(mid + 30, ey - 150), (mid + 14, ey - 90)], 12)
    return im


def front(who):
    im, d = clear(1000, 1150); X = lambda y, s, e=0: 500 + s * (500 - (150 * (1 - y / 1150)) - e)  # the body narrows upwards
    if who == "stripes":
        for k in range(0, 1150, 190):
            d.rectangle((0, k + 60, 1000, k + 155), fill=INK)
    elif who == "cardigan":
        d.polygon([(330, 0), (670, 0), (500, 420)], fill=WHITE); d.polygon([(455, 70), (545, 70), (530, 170), (580, 400), (500, 470), (420, 400), (470, 170)], fill=RED); stroke(d, [(330, 0), (500, 440), (500, 1150)], 16); stroke(d, [(670, 0), (500, 440)], 16)
        for y in (560, 760, 960):
            d.ellipse((540, y, 600, y + 60), fill=(110, 66, 30, 255), outline=INK, width=8)
        for s in (-1, 1):
            d.rounded_rectangle((500 + s * 250 - 110, 820, 500 + s * 250 + 110, 1010), 24, outline=(60, 74, 42, 255), width=12)
    elif who == "op":
        d.polygon([(350, 0), (500, 210), (650, 0)], fill=(240, 184, 138, 255)); d.polygon([(330, 0), (500, 250), (440, 380), (260, 90)], fill=(228, 224, 214, 255), outline=INK, width=8); d.polygon([(670, 0), (500, 250), (560, 380), (740, 90)], fill=(228, 224, 214, 255), outline=INK, width=8)
        d.line((500, 260, 500, 1150), fill=(150, 146, 140, 255), width=8); d.rounded_rectangle((620, 520, 820, 800), 18, fill=NAVY); d.rounded_rectangle((650, 560, 790, 690), 10, fill=(240, 184, 138, 255)); d.line((650, 740, 790, 740), fill=WHITE, width=14)
    elif who == "cop":
        d.line((500, 0, 500, 1150), fill=(18, 40, 80, 255), width=8); d.polygon([(380, 0), (500, 170), (620, 0)], fill=(18, 40, 80, 255)); d.polygon([(462, 60), (538, 60), (528, 130), (566, 640), (500, 730), (434, 640), (472, 130)], fill=INK)
        pts = [(730 + (104 if k % 2 == 0 else 50) * math.sin(k * math.pi / 5), 420 - (104 if k % 2 == 0 else 50) * math.cos(k * math.pi / 5)) for k in range(10)]; d.polygon(pts, fill=GOLD, outline=INK, width=8); d.rounded_rectangle((180, 360, 360, 520), 14, outline=(18, 40, 80, 255), width=10)
        d.rectangle((0, 1000, 1000, 1110), fill=INK); d.rounded_rectangle((430, 980, 570, 1130), 16, fill=GOLD, outline=INK, width=8)
    return im


def draw(file, root):
    """The picture called FILE, written into ROOT."""
    F = lambda px: ImageFont.truetype(str(root / "black.ttf"), px); name = file[:-4]
    if name.startswith("face_"):
        im = face(*name.split("_")[1:])
    elif name.startswith("front_"):
        im = front(name[6:])
    elif name == "clock":
        im, d = clear(1000, 1000); d.ellipse((10, 10, 990, 990), fill=(250, 240, 216, 255), outline=INK, width=14)
        for k in range(60):
            a, r = math.tau * k / 60, 410 if k % 5 == 0 else 440; d.line((500 + r * math.sin(a), 500 - r * math.cos(a), 500 + 462 * math.sin(a), 500 - 462 * math.cos(a)), fill=INK, width=20 if k % 5 == 0 else 7)
        for k in range(1, 13):
            d.text((500 + 340 * math.sin(math.tau * k / 12), 500 - 340 * math.cos(math.tau * k / 12)), str(k), font=F(96), fill=INK, anchor="mm")
    elif name.startswith("paper_"):  # a word brushed on paper by an unsteady hand
        im, d = clear(1300, 860); text = name[6:]; c = (176, 22, 16, 255) if text == "DIE" else (24, 92, 60, 255); x = 650 - (len(text) - 1) * 135
        for i, ch in enumerate(text):
            t = Image.new("RGBA", (620, 620)); ImageDraw.Draw(t).text((310, 310), ch, font=F(470), fill=c, anchor="mm"); t = t.rotate((7, -5, 4, -8)[i], Image.BICUBIC); im.alpha_composite(t, (int(x + i * 270 - 310), 120 + (0, 26, -14, 12)[i]))
    else:
        w, h, text, px, c = {"sign_police": (1560, 380, "POLICE", 300, WHITE), "sign_car": (1440, 360, "POLICE", 300, WHITE), "dollar": (600, 600, "$", 560, (70, 48, 20, 255))}[name]
        im, d = clear(w, h); d.text((w / 2, h / 2), text, font=F(px), fill=c, anchor="mm")
    im.save(root / file)
