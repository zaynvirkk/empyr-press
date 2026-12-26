"""What Berkshire buys, as small objects on show: See's box of chocolates first, then a rail car, a house, a battery, a can of
paint, bricks, a jewellery box, an ice cream and a roll of carpet. Each is a list of (mesh, material, place), standing on z = 0."""
from stage import *


def note():
    """A banknote of no real country: a green frame, waves and 100 in two corners."""
    from PIL import Image, ImageDraw, ImageFont
    f = ROOT / "note.png"
    if not f.exists():
        w, h = 640, 280; im = Image.new("RGBA", (w, h), (214, 224, 196, 255)); d = ImageDraw.Draw(im); ink = (46, 92, 60, 255)
        d.rectangle((10, 10, w - 11, h - 11), outline=ink, width=8); d.rectangle((28, 28, w - 29, h - 29), outline=ink, width=3)
        for k in range(14):
            d.line([(40 + x * 4, 140 + 70 * math.sin(x / 9 + k * .45) * (.35 + k / 28)) for x in range(140)], fill=(80, 128, 92, 255), width=2)
        d.ellipse((w / 2 - 78, 50, w / 2 + 78, h - 50), outline=ink, width=6); fn = ImageFont.truetype(str(ROOT / "black.ttf"), 62)
        for x, y in ((42, 30), (w - 150, h - 100)):
            d.text((x, y), "100", font=fn, fill=ink)
        im.save(f)
    return printed("note.png", .6)


def shelf(steel):
    paint = lambda h: solid("p" + h, h, .35, coat=.4)
    candy = [(box(2.0, 1.4, .55, .05), paint("f4efe6"), (0, 0, 0)), (box(2.08, 1.48, .18, .05), paint("22201e"), (0, 0, .55)), (box(.14, 1.5, .02, 0), paint("c8102e"), (0, 0, .735)),
             (box(2.1, .14, .02, 0), paint("c8102e"), (0, 0, .735))]
    return [candy,
            [(box(2.2, .9, .9, .08), paint("8b2b1f"), (0, 0, .35)), (rod(.2, .25, .03), steel, (-.7, -.45, .1)), (rod(.2, .25, .03), steel, (.7, -.45, .1))],
            [(box(1.5, 1.2, .8, .03), paint("e8e1d2"), (0, 0, 0)), (box(1.7, 1.4, .7, .03, top=(1.7, .05)), paint("4a5560"), (0, 0, .8))],
            [(rod(.4, 1.4, .05), paint("1f1d1b"), (0, 0, 0)), (rod(.41, .4, .05), paint("b87333"), (0, 0, 1.0)), (rod(.12, .12, .02), steel, (0, 0, 1.4))],
            [(rod(.55, .9, .04), steel, (0, 0, 0)), (rod(.57, .06, .02), steel, (0, 0, .9)), (box(1.12, .1, .42, .02), paint("2d6cdf"), (0, -.52, .2))],
            [(box(1.8, .9, .35, .02), paint("a4472f"), (0, 0, z * .37)) for z in range(3)],
            [(box(1.3, 1.0, .55, .06), paint("1e3d34"), (0, 0, 0)), (box(1.34, 1.04, .2, .06), paint("d9c7a1"), (0, 0, .55))],
            [(lathe([(0, 0), (.45, .9)], 32), paint("d8a35d"), (0, 0, 0)), (ball(.5, u=24), paint("f6efe0"), (0, 0, 1.05))],
            [(rod(.6, 1.6, .05), paint("6b4f3a"), (0, 0, 0)), (rod(.25, 1.62, .02), paint("c8b89a"), (0, 0, 0))]]
