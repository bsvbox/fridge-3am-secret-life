#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A deterministic program that draws the inside of a fridge at 3 a.m.,
where the food is living its secret night life.

The joke, readable in two seconds at thumbnail size:
  - the leftovers are holding a meeting around a little table
    (one of them is presenting, pointing at a flip chart whose pie
    chart is missing a slice),
  - the milk carton stands guard with a flashlight,
  - the cake wears sunglasses and a fake moustache, pretending it
    was never touched, while the slice that is gone from it sits
    nowhere to be seen,
  - the pickles are playing poker in their jar,
  - the eggs and the butter are fast asleep in nightcaps.

No text anywhere: the story is told by the food itself.
No network, no randomness without a fixed seed. Running the program
twice writes byte-identical output.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
OUT = "/output/entry.png"

rng = random.Random(20261211)

# ---------------------------------------------------------------- palette
NAVY = (8, 14, 34)
NAVY2 = (14, 24, 52)
WALL_TOP = (224, 240, 250)
WALL_MID = (178, 211, 233)
WALL_BOT = (120, 165, 205)
SHELF = (235, 245, 252)
SHELF_EDGE = (255, 255, 255)
BULB = (255, 236, 170)
GLOW = (255, 214, 120)
INK = (24, 32, 48)
WHITE = (255, 255, 255)
MILK_WHITE = (250, 250, 246)
MILK_BLUE = (52, 120, 196)
EGG = (255, 246, 220)
BUTTER = (255, 214, 92)
JAM = (198, 52, 68)
CAKE_PINK = (248, 170, 196)
CAKE_CREAM = (255, 240, 214)
CHOC = (96, 58, 36)
PICKLE = (106, 168, 60)
PICKLE_DARK = (74, 128, 38)
CARROT = (242, 132, 48)
LEAF = (56, 148, 74)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rr(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def eyes(d, cx, cy, dx, dy, r=7, look=(0, 0), closed=False):
    """Two eyes. closed=True draws sleeping lashes instead."""
    for sx in (-1, 1):
        ex = cx + sx * dx + look[0]
        ey = cy + dy + look[1]
        if closed:
            d.arc([ex - r, ey - r, ex + r, ey + r], 200, 340, fill=INK, width=3)
        else:
            ellipse(d, ex, ey, r, r + 1, fill=INK)
            ellipse(d, ex + 2, ey - 2, 2, 2, fill=WHITE)


def mouth(d, cx, cy, w, kind="smile"):
    if kind == "smile":
        d.arc([cx - w, cy - w // 2, cx + w, cy + w], 15, 165, fill=INK, width=3)
    elif kind == "flat":
        d.line([cx - w, cy, cx + w, cy], fill=INK, width=3)
    elif kind == "ooh":
        ellipse(d, cx, cy, w // 2, w // 2 + 2, fill=INK)
    elif kind == "worried":
        d.arc([cx - w, cy, cx + w, cy + w], 195, 345, fill=INK, width=3)
    elif kind == "grin":
        d.arc([cx - w, cy - w, cx + w, cy + w // 2], 15, 165, fill=INK, width=3)
        d.line([cx - w + 2, cy - 2, cx + w - 2, cy - 2], fill=INK, width=3)


def brows(d, cx, cy, dx, dy, tilt):
    for sx in (-1, 1):
        x0 = cx + sx * dx - 10
        x1 = cx + sx * dx + 10
        y0 = cy + dy - sx * tilt
        y1 = cy + dy + sx * tilt
        d.line([x0, y0, x1, y1], fill=INK, width=4)


def nightcap(d, cx, cy, color):
    """A little floppy nightcap over a round head."""
    d.polygon([(cx - 16, cy), (cx + 16, cy), (cx + 26, cy - 26),
               (cx + 10, cy - 34), (cx - 6, cy - 22)], fill=color)
    ellipse(d, cx + 26, cy - 28, 7, 7, fill=WHITE)


# ---------------------------------------------------------------- scene
def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img, "RGBA")

    # --- fridge interior back wall: vertical cold gradient
    for y in range(60, 965):
        t = (y - 60) / 905
        if t < 0.5:
            c = lerp(WALL_TOP, WALL_MID, t * 2)
        else:
            c = lerp(WALL_MID, WALL_BOT, (t - 0.5) * 2)
        d.line([(70, y), (954, y)], fill=c)

    # --- fridge cabinet: dark frame around the interior
    d.rounded_rectangle([60, 50, 964, 974], radius=26, outline=(38, 52, 84), width=10)
    d.rounded_rectangle([70, 60, 954, 964], radius=18, outline=(70, 92, 128), width=3)

    # --- condensation droplets on the back wall (seeded, deterministic)
    for _ in range(90):
        x = rng.randint(95, 930)
        y = rng.randint(90, 940)
        r = rng.randint(2, 5)
        ellipse(d, x, y, r, r, fill=(255, 255, 255, 26))

    # --- glow layer: bulb light, drawn on its own layer and blurred
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for i, (r, a) in enumerate([(260, 26), (190, 40), (120, 60), (70, 90)]):
        ellipse(g, 512, 128, r, r, fill=(255, 226, 140, a))
    # light cone down from the bulb
    g.polygon([(470, 120), (554, 120), (700, 700), (324, 700)],
              fill=(255, 228, 150, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- bulb fixture + bulb
    rr(d, [472, 84, 552, 108], 8, fill=(200, 212, 224))
    ellipse(d, 512, 128, 30, 34, fill=BULB, outline=(240, 200, 110), width=3)
    ellipse(d, 504, 118, 8, 10, fill=WHITE)
    d.line([(512, 96), (512, 84)], fill=(200, 212, 224), width=6)

    # --- little analog clock on the wall: hands at 3:00, no numbers
    ellipse(d, 872, 132, 34, 34, fill=WHITE, outline=INK, width=4)
    d.line([(872, 132), (872, 110)], fill=INK, width=4)
    d.line([(872, 132), (894, 132)], fill=INK, width=4)
    ellipse(d, 872, 132, 4, 4, fill=INK)

    # --- shelves (glass, with a bright top edge)
    for y in (330, 560, 790):
        rr(d, [104, y, 920, y + 12], 6, fill=(255, 255, 255, 150))
        d.line([(104, y), (920, y)], fill=SHELF_EDGE, width=3)

    # ================================================= TOP SHELF: the guard
    # --- milk carton standing guard (left), flashlight beam to the right
    # beam (bright, so the guard's job reads at thumbnail size)
    d.polygon([(322, 210), (322, 246), (480, 262), (480, 194)],
              fill=(255, 240, 170, 150))
    # carton body
    d.polygon([(196, 330), (196, 190), (226, 150), (286, 150),
               (316, 190), (316, 330)], fill=MILK_WHITE,
              outline=(180, 190, 205))
    d.polygon([(226, 150), (286, 150), (300, 128), (212, 128)],
              fill=MILK_BLUE)
    rr(d, [238, 118, 274, 130], 4, fill=(30, 80, 150))
    # blue stripe + cow spots (no text)
    rr(d, [196, 268, 316, 292], 2, fill=MILK_BLUE)
    ellipse(d, 232, 250, 12, 9, fill=INK)
    ellipse(d, 282, 252, 8, 6, fill=INK)
    # guard face: determined eyes, flat mouth, angled brows
    eyes(d, 256, 214, 24, 0, r=8, look=(6, 0))
    brows(d, 256, 196, 24, 0, tilt=6)
    mouth(d, 256, 238, 12, "flat")
    # bottle-cap helmet
    d.arc([222, 128, 290, 168], 180, 360, fill=(30, 80, 150), width=8)
    # arm holding the flashlight
    d.line([(316, 226), (348, 226)], fill=MILK_WHITE, width=10)
    rr(d, [344, 214, 372, 240], 5, fill=(60, 70, 90))
    ellipse(d, 372, 227, 6, 9, fill=(255, 244, 190))

    # --- eggs asleep in their carton (middle)
    rr(d, [392, 296, 588, 330], 8, fill=(226, 214, 188))
    for i, x in enumerate((420, 466, 512, 558)):
        ellipse(d, x, 288, 20, 26, fill=EGG, outline=(214, 196, 168), width=2)
        eyes(d, x, 286, 8, 0, r=4, closed=True)
        nightcap(d, x, 266, (70, 110, 190) if i % 2 == 0 else (190, 90, 120))

    # --- butter asleep on its dish (right of eggs)
    ellipse(d, 668, 316, 62, 14, fill=WHITE, outline=(190, 200, 210), width=2)
    rr(d, [622, 272, 714, 316], 8, fill=BUTTER, outline=(230, 180, 60), width=2)
    eyes(d, 668, 292, 18, 0, r=5, closed=True)
    mouth(d, 668, 306, 7, "flat")
    nightcap(d, 668, 274, (70, 110, 190))

    # --- jam jar awake, watching the guard
    rr(d, [752, 236, 836, 330], 14, fill=(222, 226, 232))
    rr(d, [758, 252, 830, 330], 10, fill=JAM)
    rr(d, [756, 224, 832, 240], 6, fill=(240, 210, 90))
    eyes(d, 794, 282, 16, 0, r=6, look=(-4, 0))
    mouth(d, 794, 300, 9, "ooh")

    # ================================================= MIDDLE SHELF: the meeting
    # --- flip chart at the right: a pie chart missing a slice
    d.line([(742, 560), (742, 430)], fill=(120, 110, 100), width=6)
    d.line([(716, 560), (768, 560)], fill=(120, 110, 100), width=6)
    rr(d, [700, 380, 812, 470], 6, fill=WHITE, outline=(120, 110, 100), width=3)
    # pie: three quarters present, the fourth quarter GONE (white gap)
    d.pieslice([722, 391, 790, 459], 0, 90, fill=BUTTER)
    d.pieslice([722, 391, 790, 459], 90, 180, fill=PICKLE)
    d.pieslice([722, 391, 790, 459], 180, 270, fill=CAKE_PINK)
    d.line([(756, 425), (756, 391)], fill=INK, width=2)
    d.line([(756, 425), (790, 425)], fill=INK, width=2)
    d.line([(756, 425), (722, 425)], fill=INK, width=2)
    d.line([(756, 425), (756, 459)], fill=INK, width=2)

    # --- presenter: a leftover tub standing on a stack of books
    rr(d, [180, 520, 268, 560], 4, fill=(150, 90, 60))
    rr(d, [186, 492, 262, 520], 4, fill=(70, 110, 190))
    # tub body
    rr(d, [196, 420, 276, 492], 10, fill=(245, 240, 225),
       outline=(200, 190, 170), width=2)
    rr(d, [190, 408, 282, 424], 6, fill=(70, 150, 200))
    eyes(d, 236, 448, 16, 0, r=6, look=(8, 0))
    mouth(d, 236, 466, 10, "smile")
    # pointer stick toward the flip chart
    d.line([(276, 440), (700, 420)], fill=(150, 110, 60), width=5)
    ellipse(d, 700, 420, 5, 5, fill=(150, 110, 60))

    # --- round meeting table
    ellipse(d, 470, 500, 110, 26, fill=(170, 120, 70))
    d.line([(470, 500), (470, 560)], fill=(140, 95, 55), width=10)

    # --- four leftover containers seated around the table
    def tub(cx, base_y, w, h, body, lid, face):
        rr(d, [cx - w // 2, base_y - h, cx + w // 2, base_y], 10,
           fill=body, outline=(180, 170, 150), width=2)
        rr(d, [cx - w // 2 - 4, base_y - h - 12, cx + w // 2 + 4, base_y - h + 2],
           6, fill=lid)
        ex, ey, m = face
        eyes(d, cx, base_y - h + 30, 16, 0, r=6, look=(ex, ey))
        mouth(d, cx, base_y - h + 48, 9, m)

    tub(360, 500, 74, 62, (255, 214, 150), (230, 140, 60), (0, 0, "smile"))
    tub(470, 512, 80, 66, (240, 240, 235), (200, 60, 70), (0, 0, "ooh"))
    tub(580, 500, 74, 62, (190, 225, 150), (60, 140, 70), (0, 0, "grin"))
    tub(648, 528, 64, 54, (255, 240, 200), (190, 90, 120), (-4, 0, "worried"))
    # tiny notepad in front of the rice tub
    d.polygon([(440, 512), (500, 512), (492, 540), (448, 540)], fill=WHITE,
              outline=(150, 150, 150))
    d.line([(452, 520), (488, 520)], fill=(120, 120, 120), width=2)
    d.line([(454, 528), (486, 528)], fill=(120, 120, 120), width=2)

    # ================================================= BOTTOM SHELF: cake + poker
    # --- the cake, disguised, pretending it was never touched
    ellipse(d, 268, 776, 118, 20, fill=(240, 240, 245),
            outline=(190, 200, 210), width=2)
    # cake body with a wedge REALLY missing on its right side:
    # the gap shows the shelf behind it, with two cut faces
    d.pieslice([168, 640, 368, 780], 35, 325, fill=CAKE_CREAM)
    # cut faces of the missing wedge
    cx0, cy0 = 268, 710
    ex1 = cx0 + 100 * math.cos(math.radians(325))
    ey1 = cy0 + 70 * math.sin(math.radians(325))
    ex2 = cx0 + 100 * math.cos(math.radians(35))
    ey2 = cy0 + 70 * math.sin(math.radians(35))
    d.line([(cx0, cy0), (ex1, ey1)], fill=(150, 100, 60), width=5)
    d.line([(cx0, cy0), (ex2, ey2)], fill=(150, 100, 60), width=5)
    # pink frosting top, same wedge missing
    d.pieslice([168, 640, 368, 724], 35, 325, fill=CAKE_PINK)
    d.line([(cx0, 682), (cx0 + 100 * math.cos(math.radians(325)),
             682 + 42 * math.sin(math.radians(325)))],
           fill=(200, 120, 150), width=4)
    d.line([(cx0, 682), (cx0 + 100 * math.cos(math.radians(35)),
             682 + 42 * math.sin(math.radians(35)))],
           fill=(200, 120, 150), width=4)
    # frosting drips
    for x, ln in ((190, 22), (222, 30), (258, 18), (296, 28)):
        rr(d, [x - 8, 690, x + 8, 690 + ln], 7, fill=CAKE_PINK)
    # cherry on top
    ellipse(d, 268, 648, 12, 12, fill=(200, 30, 50))
    d.line([(268, 636), (282, 622)], fill=LEAF, width=3)
    # sunglasses
    rr(d, [216, 700, 252, 722], 6, fill=(20, 20, 26))
    rr(d, [284, 700, 320, 722], 6, fill=(20, 20, 26))
    d.line([(252, 710), (284, 710)], fill=(20, 20, 26), width=4)
    d.line([(216, 708), (196, 700)], fill=(20, 20, 26), width=3)
    # fake moustache
    d.polygon([(236, 736), (268, 728), (300, 736), (288, 748),
               (268, 744), (248, 748)], fill=(40, 26, 18))
    # the missing slice: crumbs and an empty plate beside the cake
    ellipse(d, 420, 778, 44, 10, fill=(240, 240, 245),
            outline=(190, 200, 210), width=2)
    for (x, y) in ((408, 772), (424, 776), (436, 770), (416, 780)):
        ellipse(d, x, y, 4, 3, fill=CAKE_CREAM)
    # fork lying down, "asleep"
    d.line([(452, 782), (520, 782)], fill=(200, 208, 216), width=5)
    for i in range(3):
        d.line([(520 + i * 6, 774), (520 + i * 6, 790)], fill=(200, 208, 216),
               width=3)

    # --- pickle jar: poker night
    rr(d, [640, 660, 780, 790], 16, fill=(210, 226, 232))
    rr(d, [648, 676, 772, 790], 12, fill=(190, 214, 190))
    rr(d, [644, 648, 776, 668], 8, fill=(240, 210, 90))
    # three pickles with faces, upright in the jar
    for cx, tilt in ((676, -8), (710, 0), (744, 8)):
        d.polygon([(cx - 16, 790), (cx + 16, 790), (cx + 12 + tilt, 690),
                   (cx - 12 + tilt, 690)], fill=PICKLE)
        ellipse(d, cx + tilt, 690, 13, 12, fill=PICKLE)
        for dy in (716, 742, 768):
            ellipse(d, cx - 6, dy, 3, 3, fill=PICKLE_DARK)
            ellipse(d, cx + 7, dy + 8, 3, 3, fill=PICKLE_DARK)
        eyes(d, cx + tilt, 706, 7, 0, r=4)
        mouth(d, cx + tilt, 722, 6, "grin")
    # cards fanned on the shelf + poker chips
    for i, (x, ang) in enumerate(((800, -18), (826, 0), (852, 18))):
        rr(d, [x - 16, 748, x + 16, 786], 4, fill=WHITE,
           outline=(150, 150, 150), width=2)
        ellipse(d, x, 768, 6, 8, fill=(200, 40, 50) if i % 2 == 0 else INK)
    # chip stacks
    for (x, col, n) in ((880, (200, 40, 50), 3), (906, (40, 90, 200), 2)):
        for j in range(n):
            ellipse(d, x, 782 - j * 8, 16, 6, fill=col, outline=WHITE, width=2)

    # ================================================= CRISPER DRAWER
    rr(d, [104, 830, 920, 954], 10, fill=(150, 185, 215),
       outline=(90, 125, 165), width=3)
    rr(d, [430, 876, 594, 900], 8, fill=(110, 150, 190))
    # carrots peeking out, one asleep in a nightcap
    for (x, ln, cap) in ((180, 46, True), (240, 58, False), (300, 40, False),
                          (700, 52, False), (760, 44, True)):
        d.polygon([(x - 14, 830), (x + 14, 830), (x, 830 - ln)], fill=CARROT)
        for gx in (-6, 0, 6):
            d.line([(x + gx, 830 - ln - 2), (x + gx - 4, 830 - ln - 16)],
                   fill=LEAF, width=4)
        if cap:
            nightcap(d, x, 830 - ln + 6, (70, 110, 190))
        eyes(d, x, 830 - ln + 18, 6, 0, r=3, closed=cap)

    # --- vignette: darken the corners so the bulb glow reads
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -220, W + 220, H + 220], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGB", (W, H), (6, 10, 26))
    img = Image.composite(img, dark, vig)
    d = ImageDraw.Draw(img, "RGBA")

    # --- thin warm rim around the whole interior from the bulb
    d.rounded_rectangle([70, 60, 954, 964], radius=18,
                        outline=(255, 226, 150, 60), width=4)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)


if __name__ == "__main__":
    main()
