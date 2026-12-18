"""Cut-paper football artwork. Coordinates are in 720 x 1280 design units."""

from functools import lru_cache
from math import cos, pi, radians, sin
from random import Random

from PIL import Image, ImageDraw, ImageFont, ImageOps

from lyrics import TITLE

S = 1.5
W, H = 1080, 1920
INK = "#122138"
CREAM = "#fff9e6"
GOLD = "#ffcd38"
RED = "#ff4e3b"
BLUE = "#1687f1"
MINT = "#48c595"
GRASS = "#20a779"
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def px(n):
    return round(n * S)


def points(coords):
    return [(px(x), px(y)) for x, y in coords]


class Pen:
    def __init__(self, w, h, color=None):
        self.img = Image.new("RGBA", (px(w), px(h)), color)
        self.d = ImageDraw.Draw(self.img)

    def oval(self, x, y, rx, ry, color, outline=None, weight=4):
        self.d.ellipse(
            points([(x - rx, y - ry), (x + rx, y + ry)]), color, outline, px(weight)
        )

    def rect(self, x, y, width, height, color, r=0, outline=None, weight=4):
        self.d.rounded_rectangle(
            points([(x, y), (x + width, y + height)]), px(r), color, outline, px(weight)
        )

    def line(self, coords, color=INK, weight=4):
        self.d.line(points(coords), color, px(weight), joint="curve")

    def poly(self, coords, color, outline=None, weight=4):
        self.d.polygon(points(coords), color)
        if outline:
            self.line(coords + [coords[0]], outline, weight)

    def arc(self, x, y, rx, ry, start, end, color=INK, weight=4):
        self.d.arc(
            points([(x - rx, y - ry), (x + rx, y + ry)]), start, end, color, px(weight)
        )

    def star(self, x, y, size, color, n=4, inner=0.35, angle=0):
        self.poly(
            [
                (
                    x + cos(i * pi / n + angle) * size * r,
                    y + sin(i * pi / n + angle) * size * r,
                )
                for i in range(n * 2)
                for r in [inner if i % 2 else 1]
            ],
            color,
        )

    def paste(self, image, x, y):
        self.img.alpha_composite(
            image, (px(x) - image.width // 2, px(y) - image.height // 2)
        )


@lru_cache(None)
def lettering(text, size, width, color=CREAM, stroke=0, border=INK):
    # Shape Bengali conjuncts as one run, retaining the English prompt font.
    word, space, rest = text.partition(" ")
    english = word[0].isascii()
    runs = [(word, LATIN), (space + rest, FONT)] if english else [(text, FONT)]
    runs = [(s, face) for s, face in runs if s]
    while True:
        fonts = [(s, ImageFont.truetype(face, px(size))) for s, face in runs]
        length = sum(f.getlength(s) for s, f in fonts)
        if length <= px(width) or size <= 14:
            break
        size -= 2
    pad = px(size)
    image = Image.new("RGBA", (round(length) + 2 * pad, pad * 4))
    draw = ImageDraw.Draw(image)
    for weight, fill in [(stroke, border), (0, color)]:
        cursor = pad
        for string, font in fonts:
            draw.text(
                (cursor, pad * 2),
                string,
                font=font,
                anchor="ls",
                fill=fill,
                stroke_width=px(weight),
                stroke_fill=border,
            )
            cursor += font.getlength(string)
    return image.crop(image.getbbox())


def background():
    p = Pen(720, 1280, "#ffeaad")
    rng = Random(25)
    for i in range(32):
        p.poly(
            [(360, 757)]
            + [
                (360 + 1100 * cos(a), 757 + 1100 * sin(a))
                for a in [i * pi / 16, (i + 0.55) * pi / 16]
            ],
            "#ffe39a",
        )
    for x in range(0, 720, 12):
        for y in range(0, 820, 12):
            r = max(0, 0.008 * (abs(x - 360) - 160) + 0.003 * (y - 330))
            if r > 0.6:
                p.oval(x + (y % 24) // 2, y, r, r, "#f8cf79")
    for x, y, k in [(26, 240, 0.64), (706, 185, 0.7), (90, 641, 1), (580, 690, 1.2)]:
        for dx, r in [(-98, 28), (-45, 56), (20, 84), (95, 46), (140, 19)]:
            p.oval(x + dx * k, y, r * k, r * k, CREAM)
        p.rect(x - 126 * k, y, 285 * k, 22 * k, CREAM)
    # The neighbourhood behind the pitch.
    for x in range(-14, 721, 45):
        y = rng.randrange(665, 755)
        color = rng.choice(["#e7b364", "#f1bf6d", "#d99d5e"])
        p.rect(x, y, 45, 185, color)
        p.rect(x + 6, y - 13, 16, 14, color)
        p.rect(x - 2, y, 49, 5, "#cd9758")
        for j in range(3):
            for i in range(3):
                p.rect(x + 5 + i * 14, y + 11 + j * 20, 7, 11, "#ffdf90")
    for x in range(-20, 775, 30):
        p.oval(x, 784, 42, rng.randrange(35, 85), "#227c70")
    for x, sgn in [(0, 1), (720, -1)]:
        for i in range(12):
            x1, x2 = x + sgn * i * 30, x + sgn * (i + 1) * 30
            y1, y2 = 501 + 185 * sin(i * pi / 24), 501 + 185 * sin((i + 1) * pi / 24)
            p.line([(x1, y1), (x2, y2)], INK, 2)
            p.poly(
                [(x1, y1), (x2, y2), ((x1 + x2) / 2 - 6 * sgn, y2 + 33)],
                [RED, CREAM, BLUE, GOLD][i % 4],
                INK,
                1.7,
            )
    p.rect(0, 790, 720, 187, INK)
    for y in range(786, 926, 24):
        for x in range(0, 742, 22):
            p.oval(
                x + rng.randrange(-6, 6),
                y + rng.randrange(-6, 6),
                9,
                10,
                rng.choice(["#18505b", "#39867a", GOLD, RED, CREAM, "#79b9cb"]),
            )
    p.rect(0, 895, 720, 53, INK)
    p.rect(0, 900, 720, 7, GOLD)
    p.rect(0, 928, 720, 352, MINT)
    for i in range(-5, 6, 2):
        p.poly(
            [
                (360 + i * 68, 928),
                (360 + i * 174, 1280),
                (360 + (i + 1) * 174, 1280),
                (360 + (i + 1) * 68, 928),
            ],
            "#3aba8c",
        )
    p.line([(0, 945), (720, 945)], CREAM, 5)
    p.oval(360, 1137, 436, 120, None, CREAM, 7)
    p.line([(360, 928), (360, 1280)], CREAM, 6)
    for _ in range(93):
        x, y = rng.randrange(720), rng.randrange(954, 1280)
        p.line([(x - 5, y - 4), (x, y), (x + 4, y - 5)], GRASS, 2)
    # Masthead designed to stay clear of phone controls.
    p.poly([(104, 72), (616, 72), (590, 105), (616, 138), (104, 138), (130, 105)], INK)
    for x in [165, 555]:
        p.star(x, 105, 15, GOLD, 5, 0.48, -pi / 2)
    p.paste(lettering(TITLE, 43, 334), 360, 105)
    for x, y, r in [
        (64, 339, 18),
        (656, 323, 21),
        (118, 173, 10),
        (607, 210, 11),
        (260, 575, 16),
        (451, 601, 10),
        (66, 375, 6),
        (632, 287, 7),
    ]:
        p.star(x, y, r, INK if r > 15 else RED)
    return p.img


def goal():
    p = Pen(326, 206)
    p.rect(12, 14, 302, 183, "#123451dd")
    for x in range(20, 316, 18):
        p.line([(x, 16), (x - 8, 199)], "#90bbb5", 2)
    for y in range(26, 201, 17):
        p.line([(11, y), (315, y)], "#90bbb5", 2)
    for color, w in [(INK, 18), (CREAM, 11)]:
        p.line([(10, 203), (10, 11), (316, 11), (316, 203)], color, w)
    return p.img


def boot(p, x, y, color):
    p.rect(x - 18, y - 60, 37, 70, CREAM, 10, INK, 5)
    p.rect(x - 16, y - 47, 33, 8, color)
    p.rect(x - 16, y - 34, 33, 5, color)
    p.rect(x - 24, y - 7, 75, 36, INK, 14)
    p.rect(x - 19, y - 3, 64, 23, color, 10)
    p.rect(x - 17, y + 16, 60, 7, CREAM, 3)
    for dx in (4, 12, 20):
        p.line([(x + dx, y - 3), (x + dx - 4, y + 6)], CREAM, 3)


@lru_cache(None)
def player(side, mouth, blink, pose):
    p = Pen(324, 444)
    red = side == "red"
    shirt = RED if red else BLUE
    shade = "#cb2942" if red else "#2058ad"
    skin = "#ca7648" if red else "#f09c58"
    light = "#ef9b5f" if red else "#ffc378"
    hair = "#344361"
    # Arms and legs sit behind the jersey.
    for a, b, c in [
        ((121, 250), (74, 283), (42, 251)),
        ((205, 251), (244, 279), (281, 249)),
    ]:
        if pose == "up":
            b, c = ((66, 222), (48, 170)) if c[0] < 100 else ((256, 222), (289, 170))
        elif pose == "kick":
            b, c = ((72, 254), (38, 222)) if c[0] < 100 else ((251, 230), (269, 195))
        for fill, width in [(INK, 36), (skin, 25)]:
            p.line([a, b, c], fill, width)
            p.oval(*b, width / 2, width / 2, fill)
        p.oval(*c, 23, 23, light, INK, 5)
        p.oval(c[0] + 11, c[1] - 9, 10, 11, light, INK, 3)
        p.oval(c[0] + 7, c[1] - 5, 8, 9, light)
    for x, dx in [(136, -23), (183, 22)]:
        if pose == "kick" and dx > 0:
            p.line([(187, 322), (230, 345), (274, 307)], INK, 41)
            p.line([(187, 322), (230, 345), (274, 307)], CREAM, 30)
            p.line([(242, 318), (261, 339)], shirt, 9)
            p.rect(255, 259, 42, 64, INK, 13)
            p.rect(260, 264, 27, 54, shirt, 10)
            p.rect(284, 268, 7, 46, CREAM, 4)
        else:
            p.line([(x, 329), (x + dx, 386)], INK, 42)
            p.line([(x, 329), (x + dx, 386)], skin, 31)
            boot(p, x + dx, 403, shirt)
    p.poly(
        [
            (105, 295),
            (211, 295),
            (226, 349),
            (168, 355),
            (158, 334),
            (149, 355),
            (90, 348),
        ],
        INK,
    )
    p.line([(106, 314), (100, 341), (135, 345)], hair, 6)
    p.line([(185, 345), (215, 341), (206, 316)], hair, 6)
    p.poly(
        [
            (119, 206),
            (195, 206),
            (248, 242),
            (219, 281),
            (207, 272),
            (217, 309),
            (99, 309),
            (107, 267),
            (91, 278),
            (68, 237),
        ],
        shirt,
        INK,
        6,
    )
    p.poly([(104, 269), (122, 294), (209, 295), (214, 306), (103, 306)], shade)
    p.line([(78, 234), (101, 266)], CREAM, 8)
    p.line([(238, 238), (214, 269)], CREAM, 8)
    p.arc(162, 213, 32, 25, 0, 180, CREAM, 9)
    number = lettering("10" if red else "7", 42, 70)
    p.paste(number if red else ImageOps.mirror(number), 157, 268)
    # Ears, face, hair and inky cartoon features.
    p.oval(150, 116, 111, 100, INK)
    p.oval(167, 134, 99, 94, skin, INK, 7)
    p.oval(176, 137, 85, 79, light)
    p.oval(71, 160, 31, 31, skin, INK, 6)
    p.arc(71, 163, 14, 12, 170, 359, "#a6523d", 4)
    p.oval(232, 164, 17, 9, "#ed7552")
    p.oval(126, 164, 19, 10, "#ed7552")
    p.arc(193, 151, 8, 7, 265, 454, INK, 3)
    for x in [151, 223]:
        p.arc(x, 115, 18, 11, 196, 339, INK, 6)
        if blink:
            p.arc(x, 139, 14, 9, 185, 355, INK, 5)
        else:
            p.oval(x, 134, 18, 23, CREAM, INK, 4)
            p.oval(x + 6, 136, 10, 15, INK)
            p.oval(x + 3, 129, 3, 4, CREAM)
    if mouth == "sing":
        p.oval(185, 186, 24, 19, INK)
        p.oval(185, 195, 13, 6, RED)
        p.rect(171, 170, 27, 7, CREAM, 3)
    elif mouth == "oops":
        p.oval(184, 186, 11, 14, INK)
    elif mouth == "sad":
        p.arc(184, 198, 19, 15, 190, 341, INK, 5)
        p.oval(126, 178, 7, 11, "#78e5fa", INK, 2)
    else:
        p.arc(182, 163, 32, 28, 16, 166, INK, 6)
    if red:
        p.poly(
            [
                (58, 137),
                (27, 117),
                (50, 95),
                (17, 59),
                (65, 68),
                (51, 25),
                (109, 43),
                (139, 7),
                (203, 40),
                (252, 56),
                (265, 100),
                (224, 77),
                (154, 88),
                (104, 116),
                (112, 89),
                (82, 142),
            ],
            INK,
        )
        p.oval(163, 55, 97, 36, INK)
        p.arc(141, 72, 57, 30, 195, 302, hair, 11)
        p.arc(185, 77, 49, 36, 254, 322, hair, 7)
    else:
        for x, y, r in [
            (68, 94, 43),
            (82, 58, 43),
            (127, 48, 47),
            (178, 45, 37),
            (217, 56, 38),
            (250, 74, 24),
            (139, 75, 30),
        ]:
            p.oval(x, y, r, r, INK)
            p.arc(x, y, r - 10, r - 10, 208, 293, hair, 7)
    return p.img if red else ImageOps.mirror(p.img)


@lru_cache(None)
def football(angle):
    p = Pen(176, 176)
    p.oval(88, 88, 81, 81, "#bad4d8", INK, 6)
    p.oval(88, 80, 75, 68, CREAM)

    def radial(i, radius):
        a = radians(angle + 72 * i - 90)
        return (88 + cos(a) * radius, 88 + sin(a) * radius)

    p.poly([radial(i, 31) for i in range(5)], INK)
    for i in range(5):
        p.line([radial(i, 26), radial(i, 59)], INK, 3)
        p.poly(
            [
                radial(i, 53),
                radial(i + 0.23, 66),
                radial(i + 0.2, 78),
                radial(i, 78),
                radial(i - 0.2, 78),
                radial(i - 0.23, 66),
            ],
            INK,
        )
        p.line(
            [radial(i + 0.22, 66), radial(i + 0.5, 58), radial(i + 0.78, 66)], INK, 3
        )
        p.line([radial(i + 0.5, 58), radial(i + 0.5, 78)], INK, 3)
    return p.img
