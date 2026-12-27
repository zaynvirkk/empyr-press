"""The place library's catalogue (places.py builds them): each kind, what it shows (the writer reads this to choose), its views (the
camera's way in, its two rests inside, its focus and aperture, the sounds heard there), the settings a film may give it, and its own
sun (direction, colour, power, spread in degrees) or None indoors. Plain data, read by the writer and by the film's sound as well."""

KINDS = {
    "valley": {"shows": "An East Asian river valley under green hills. fields: flooded rice paddies at sunset, a brick farmhouse, a roadside shrine, egrets and palms "
                        "(a country before its industry). factory: the first modern factory standing in those paddies at dusk, its lights coming on, its name lit on its roof (sign). "
                        "today: the same valley by night, now a park of giant chip factories, lit and steaming, roads full of cars (only as the opening photo).",
               "views": {"today": {"entry": ((-280, 450, 70), (60, 820, 18)), "focus": ((40, 760, 20), 11.), "beds": (("urban", .3), ("gust", .2))},
                         "fields": {"entry": ((-17, -60, 2.8), (-28, 60, 7)), "rest": (((-15.5, -53, 2.6), (-28, 60, 7), 26.), ((-14.5, -50, 2.5), (-28, 60, 7), 26.)), "focus": ((-30, 42, 4), 4.), "beds": (("gust", .3), ("river", .2))},
                         "factory": {"entry": ((57, 92, 3.2), (50, 200, 14)), "rest": (((57.3, 97, 3.1), (50, 200, 14), 26.), ((57.6, 102, 3.), (50, 200, 14), 26.)), "focus": ((45, 165, 12), 5.6), "beds": (("gust", .25), ("traffic", .12))}},
               "settings": {"sign": "the name lit on the first factory's roof, up to 6 letters"}, "sun": ((-.25, .95, .2), "ff9a55", 5.5, 2.)},
    "cleanroom": {"shows": "Inside a chip factory's cleanroom: a long white bay under glowing ceiling panels, machines either side of a glossy aisle, wafer pods riding rails overhead, the yellow light of the lithography bay at its far end.",
                  "views": {"bay": {"entry": ((-1.4, -6, 1.9), (0, 40, 1.3)), "rest": (((-1., 3, 1.85), (0, 40, 1.3), 24.), ((-.9, 5, 1.85), (0, 40, 1.3), 24.)), "focus": ((0, 14, 1.3), 1.8), "beds": (("hum", .4),)}},
                  "settings": {}, "sun": None},
}

